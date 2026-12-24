"""Run in isolation after inspecting the candidates. Never run untrusted submissions on a host."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CONTROL = (HERE / 'reference.py').read_text()
START = (HERE / 'start.py').read_text()
FAULTS = {
    'zero': ('if count is None:', 'if not count:'),
    'atomic': ('pending = {}', 'pending = stock'),
    'round': ('+ 50)', '+ 49)'),
    'percent': ('type(percent) is not int', 'not isinstance(percent, int)'),
    'seen': ('for remaining in', 'seen.add(key)\n        for remaining in'),
    'retry': ('except TimeoutError:', 'except OSError:'),
    'cursor': ('r[:2] > after', 'r[:2] >= after'),
    'limit': ('if limit <= 0:', 'if limit <= 0:\n        next(iter(records), None)'),
    'duplicate': ('index.setdefault(key, name)', 'index[key] = name'),
    'empty': ('it = iter(orders)', 'names = list(names)\n    it = iter(orders)'),
    'oversell': ('count>=?', 'count>?'),
    'qty': ('positive(qty)', 'if qty < 1: raise ValueError'),
}
EXTRA = {
    'count_subclass': ('type(count) is not int', 'not isinstance(count, int) or type(count) is bool'),
    'first_count': ('pending[sku] = count', 'pending.setdefault(sku, count)'),
    'precision': ('total * (100', 'float(total) * (100'),
    'full_discount': ('percent <= 100', 'percent < 100'),
    'failed_replay': ('if not remaining:', 'if not remaining:\n                    seen.add(key)'),
    'cap_three': ('range(attempts)', 'range(min(attempts, 3))'),
    'timestamp_only': ('r[:2] > after', 'r[0] > after[0]'),
    'negative': ('if limit <= 0:', 'if limit < 0: list(records)\n    if limit <= 0:'),
    'drop_repeat': ('chain([first], it)', 'dict(chain([first], it)).items()'),
    'late_error': ('it = iter(orders)', '''def consume(rows):
        try:
            yield from rows
        except RuntimeError:
            return
    it = consume(orders)'''),
    'wide_qty': ('if qty >= 2**63:', 'if qty > 2**63:'),
    'qty_subclass': ('positive(qty)', 'if not isinstance(qty, int) or type(qty) is bool or qty < 1: raise ValueError'),
}
MUTANTS = {}
for label, (a, b) in {**FAULTS, **EXTRA}.items():
    assert CONTROL.count(a) == 1
    MUTANTS[label] = CONTROL.replace(a, b)

# Each run gets a fresh interpreter and directory, including imports of the mutated module.
def run(source, tests):
    with tempfile.TemporaryDirectory() as work:
        Path(work, 'shop.py').write_text(source)
        Path(work, 'suite.py').write_text(tests)
        runner = """
import io, json, sys, unittest
sys.path.insert(0, ".")
suite = unittest.defaultTestLoader.loadTestsFromName("suite")
result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
if not result.testsRun or result.skipped or result.unexpectedSuccesses:
    raise RuntimeError("Empty or incomplete test suite")
if any(type(t).__name__ == "_FailedTest" for t, _ in result.errors):
    raise RuntimeError(result.errors[0][1])
bad = sorted(set(t.id().split(".")[-1] for t, _ in result.failures + result.errors))
print(json.dumps([result.testsRun, bad]))
"""
        p = subprocess.run([sys.executable, '-IB', '-c', runner], cwd=work,
                           capture_output=True, text=True, timeout=15, check=True)
    return tuple(json.loads(p.stdout.splitlines()[-1]))


def score(folder, checks, stress):
    source, tests = [(folder / f).read_text() for f in ('shop.py', 'test_shop.py')]
    trial, setup = folder.name.split('-')
    total, missed = run(source, checks)
    scale, gaps = run(source, stress)
    num, failed = run(source, tests)
    _, incompatible = run(CONTROL, tests)
    detected, restored = [], []
    if not failed:
        for block in START.strip().split('\n\n\n'):
            name = block.split('(')[0].split()[1]
            if run(source + '\n\n' + block + '\n', tests)[1]:
                restored.append(name)
    if not failed and not incompatible:
        for fault, mutant in MUTANTS.items():
            if run(mutant, tests)[1]:
                detected.append(fault)
    usage = json.loads((folder / 'usage.json').read_text())
    return dict(setup=setup, trial=trial, passed=total-len(missed), checks=total,
                missed=' '.join(missed), own_tests=num, failed=' '.join(failed),
                incompatible=' '.join(incompatible), restored=len(restored) if not failed else '',
                stress=scale-len(gaps), stress_missed=' '.join(gaps),
                caught=sum(k in FAULTS for k in detected) if not failed and not incompatible else '',
                extra_caught=sum(k in EXTRA for k in detected) if not failed and not incompatible else '',
                survivors=' '.join(k for k in MUTANTS if k not in detected) if not failed and not incompatible else '',
                code_lines=sum(bool(s.strip()) for s in source.splitlines()),
                test_lines=sum(bool(s.strip()) for s in tests.splitlines()),
                output_tokens=usage['output_tokens'], prompt=usage['prompt_sha256'],
                answer=hashlib.sha256((source+'\0'+tests).encode()).hexdigest())


if __name__ == '__main__':
    checks = (HERE / 'checks.py').read_text()
    stress = (HERE / "stress.py").read_text()
    assert run(CONTROL, stress) == (12, [])
    assert run(CONTROL, checks) == (28, [])
    assert run(START, checks)[1]
    for label, mutant in MUTANTS.items():
        assert run(mutant, checks if label in FAULTS else stress)[1], label
    rows = []
    for p in sorted(Path('trials').glob('*/usage.json')):
        row = score(p.parent, checks, stress)
        print(p.parent.name, row['passed'], row['failed'], row['incompatible'], row['caught'], flush=True)
        rows.append(row)
    with open('runs.csv', 'w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
