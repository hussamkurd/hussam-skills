"""Collect candidates only. Run from outside the benchmark directory."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SETUPS = ['lean', 'ponytail', 'pstack', 'simplifier', 'none']
MODEL = 'gpt-6.3-astra'
FILES = ['shop.py', 'test_shop.py']
SCHEMA = dict(type='object', properties={f: dict(type='string') for f in FILES},
              required=FILES, additionalProperties=False)
TASK = (HERE / 'task.txt').read_text() + '\nshop.py\n' + (HERE / 'start.py').read_text()


def collect(label, trial):
    out = Path('trials') / f'{trial}-{label}'
    out.mkdir(parents=True, exist_ok=True)
    if (out / 'usage.json').exists():
        return
    guide = '' if label == 'none' else Path('prompts', label + '.md').read_text()
    prompt = (('Apply this coding guidance within the exercise constraints.\n' + guide +
               '\nEnd of guidance.\n') if guide else '') + TASK
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, 'schema.json').write_text(json.dumps(SCHEMA))
        args = ['codex', 'exec', '--ignore-user-config', '--ephemeral', '--no-subagents',
                '--no-read-memories', '--skip-git-repo-check', '--web-search', 'disabled',
                '--sandbox', 'read-only', '--effort', 'low', '-m', MODEL, '-c',
                'approval_policy="never"', '--json', '--output-schema', 'schema.json', '-']
        r = subprocess.run(args, input=prompt, capture_output=True, text=True, cwd=tmp, timeout=240)
    (out / 'events.jsonl').write_text(r.stdout)
    (out / 'stderr.txt').write_text(r.stderr)
    if r.returncode:
        raise RuntimeError(r.stderr[-300:] + r.stdout[-300:])
    events = [json.loads(line) for line in r.stdout.splitlines()]
    items = [e['item'] for e in events if e['type'] == 'item.completed']
    if any(i['type'] not in ('agent_message', 'reasoning') for i in items):
        raise RuntimeError('Unexpected tool call, inspect the event log')
    result = json.loads(items[-1]['text'])
    for name in FILES:
        (out / name).write_text(result[name])
    usage = events[-1]['usage']
    usage['prompt_sha256'] = hashlib.sha256(prompt.encode()).hexdigest()
    (out / 'usage.json').write_text(json.dumps(usage))
    print(out, usage['output_tokens'], flush=True)


if __name__ == '__main__':
    for index in range(5):
        for name in SETUPS[index:] + SETUPS[:index]:
            collect(name, index + 1)
