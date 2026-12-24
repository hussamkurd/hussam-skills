# Lean Code comparison · 12 Python tickets

[Task](task.txt) · [Starting module](start.py) · [Individual results](runs.csv) · [Skill guide](../../skills/lean-code/README.md#how-it-compares)

This experiment asks how changing the instructions affects a **single answer** containing an implementation and a regression suite. Each of five setups received all 12 tickets together in a fresh session five times. Those are 25 answers to one workload. The 300 ticket attempts share code and context, so counting them as independent samples would overstate the evidence.

## What we tested

| Work | Examples of checks |
|---|---|
| Inventory import | Preserve zero, skip missing counts, roll back a partially consumed stream |
| Invoices | Round once, reject invalid discounts, calculate exact integer cents |
| Delivery | Recover after a timeout, skip completed events, preserve failure order |
| Cursor pagination | Break ties by ID, avoid reading for zero limit, bound memory |
| Reporting | Keep the first name, handle missing customers and single-pass inputs |
| SQLite reservations | Enforce availability with one conditional write, respect the caller’s rollback |

[The initial suite](checks.py) has 28 checks. The starter failed 22. The page check uses a 2 MiB traced allocation ceiling for a limit of five over 100,000 rows. The join check limits reads of 2,000 names to 6,000 while serving 20,000 orders. These checks can catch wasteful implementations but cannot prove a complexity bound.

After four submissions passed all initial checks and detected the first 12 injected faults, we added [12 exploratory checks](stress.py) and 12 more faults. We applied both sets to every submission. The extra cases include a million unsorted page records, 100,000 invoice lines with 401-digit prices, 100,000 orders, 20,000 delivery attempts and a quantity just above SQLite’s signed integer range. Interpret these additions as follow-up observations. No execution speed or production readiness claim follows from this exercise.

## How the tests were scored

1. Run each implementation against the independent checks. Record failures and errors by name.
2. Run its own tests. Restore each of the six original functions separately in the submitted module and check whether its tests fail.
3. Run the submitted tests on a shared [reference implementation](reference.py). This checks whether the tests accept another correct implementation. Apply one of [24 isolated faults](score.py) at a time to that reference and count how many cause the submitted tests to fail. The independent checks verify that each fault changes behavior. A surviving fault is a gap in the generated tests, even if the generated implementation handles it correctly.
4. Leave a score blank if the submitted tests fail on their own implementation or, for injected faults, on the clean reference. Report nonblank implementation and test lines separately, including comments. Line counts describe size. They do not establish maintainability.

## Setup

We used Codex CLI 0.180.0, model `gpt-6.3-astra`, low effort, Python 3.9.6 and SQLite 3.51.0. Each read-only session received one instruction file or no added guidance, the identical task and the starter code. The runner requested a structured response and checked for tool calls. Trials rotated the starting setup, with rounds overlapping. Concurrent processes make timing comparisons inappropriate.

The labels identify instruction text, not the full product experience. No shell tools, iterative edits, extra playbooks, interactive clarification or subagents were available to the model. Lean Code could not run its test-first workflow. Poteto mode represents one pstack entry point. Code Simplifier normally refines finished code. The baseline still uses Codex's default system instructions. The historical four-ticket runs used a different exercise and cannot measure changes between versions.

## Repeat the experiment

Use a fresh working folder outside the repository. Set `BENCH` to the absolute path of this directory. Put the four original instruction files in a local `prompts/` folder using these filenames. Keep the source text including frontmatter. The recorded [checksums](prompts.sha256) identify the tested copies.

| File | Source |
|---|---|
| `lean.md` | [Lean Code 1.6.2](https://github.com/hussamkurd/hussam-skills/blob/d7fe778ba2c3e76a45288d44abaf90551745055b/skills/lean-code/SKILL.md) |
| `ponytail.md` | [Ponytail](https://github.com/DietrichGebert/ponytail/blob/ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10/skills/ponytail/SKILL.md) |
| `pstack.md` | [pstack Poteto mode](https://github.com/cursor/plugins/blob/dc596cc050ee187d0a3d67360e764e4c8238f543/pstack/skills/poteto-mode/SKILL.md) |
| `simplifier.md` | [Anthropic Code Simplifier](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/code-simplifier/agents/code-simplifier.md), local plugin 1.0.0. |

With a signed-in CLI and access to the model, the following commands consume account usage for up to 25 completions. The runner skips completed folders. Use a fresh folder if you change an input.

```sh
shasum -a 256 -c "$BENCH/prompts.sha256"
python3 "$BENCH/run.py"
```

Review the generated Python files first. Run the scorer **inside a disposable environment without network access, secrets or sensitive files**. Python isolated mode alone is insufficient to sandbox generated code. The scorer expects the `trials/` tree in the working directory and writes `runs.csv` there.

```sh
python3 "$BENCH/score.py"
```

The CSV includes prompt and answer hashes, output token counts, missed checks and surviving faults for each run. Answer hashes cover the implementation, a null byte and the test file in that order. Repeating the experiment can produce different answers.
