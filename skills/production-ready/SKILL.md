---
name: production-ready
description: Clean a codebase for production. Strip status and noise comments, move decisions into docs/decisions, keep docs and AGENTS.md/CLAUDE.md lean, and ask the user only about important calls.
disable-model-invocation: true
license: MIT
metadata:
  version: 1.0.1
---

Make the repo production-ready. The **code is the source of truth**: a reader learns how the system works by reading the code. Docs are support: they hold what the code cannot say (the why, the decisions, the setup). Status, history, and progress notes go away.

Behaviour stays the same. This is a cleanup, not a refactor of logic.

## 1. Baseline

- Run the repo's test, lint, and type-check commands (find them in `package.json`, `Makefile`, CI config). Record the result.
- List the files in scope with `git ls-files`. Skip generated, vendored, lock, and migration-history files.

Done when you have a baseline result and a file list.

## 2. Comments sweep

Read every source file in scope. For each comment, pick one action:

| Comment                                                                                                   | Action                                                                                    |
| --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Explains **why**: a constraint, a gotcha, a non-obvious reason, an external rule                          | Keep. Shorten to one or two lines.                                                        |
| **Status** or history: "done", "fixed", "phase 2", "new version", "changed from X", "Claude added", dates | Delete.                                                                                   |
| Restates **what** the code does                                                                           | Delete. If the code is unclear without it, rename or extract so the code says it instead. |
| Commented-out code                                                                                        | Delete (git keeps it).                                                                    |
| TODO / FIXME                                                                                              | Keep only if still true and actionable, as one line. Delete if done or vague.             |
| Long block that records a **decision** (we chose X over Y because Z)                                      | Move it to a decision record (step 3). Leave at most a one-line why in the code.          |

Also remove debug leftovers: stray `console.log` / `print`, unused imports, unused variables, dead functions with no callers. Keep real logging.

Done when every file in scope was read and every comment got one action.

## 3. Decision records

Put decisions in `docs/decisions/` (reuse an existing ADR folder such as `docs/adr/` if the repo has one). One file per decision, `NNNN-short-title.md`:

```md
# NNNN: <decision in a few words>

## Context

<the problem and constraints, short>

## Decision

<what we chose>

## Consequences

<what follows, trade-offs, what to watch>
```

Record a decision only when it is real and still holds: a reader of the code would ask "why is it like this?" and the code cannot answer. Write it from the current code, never from old status text.

Done when every decision found in step 2 and step 4 has a record or was judged not a real decision.

## 4. Docs sweep

Go through `README.md`, `docs/`, and other markdown, except `AGENTS.md` / `CLAUDE.md` (step 5).

- Delete status: progress logs, "what's done", phase lists, changelogs written as prose, "currently working on".
- Delete text that only restates the code (endpoint lists, function lists, schema copies, config values). Point to the file instead. Keep it only if finding it in code is really hard.
- Keep and tighten: purpose, setup, run, deploy, env vars needed, architecture overview, the why.
- Fix anything that is now wrong compared to the code.

Done when every doc line is current, true against the code, and not a copy of it.

## 5. AGENTS.md and CLAUDE.md

These are loaded into every agent session, so every line must earn its place. Read both (and any nested ones).

- **Small changes**, do them directly: fix a wrong path or command, delete clear status lines, tighten wording.
- **Major changes**, ask first: removing a rule or section, moving content to another doc, or rewriting a section's meaning. Batch them into one `AskUserQuestion` call (up to 4 questions per call, more calls if needed). For each item:
  - Quote the item briefly in the question.
  - Options: **Keep in AGENTS.md**, **Remove**, **Move to `<target doc>`**. Put your suggestion first with "(Recommended)" and one line of reason.
- Apply the answers.

Done when both files hold only live, agent-relevant rules, and every major change has the user's answer.

## 6. Ask only what matters

Outside step 5, decide yourself. Raise a question to the user only for an **important** call: something that changes behaviour, deletes something that might be used, or picks between real design options. Give your suggestion first, with the reason. Everything else, apply and list in the report.

## 7. Verify and report

- Run the same commands as step 1. Results must match the baseline (or be better). If something broke, fix it or revert that change.
- Do not commit. Report to the user in short points:
  - files changed, comments removed, dead code removed
  - decision records created (paths)
  - docs and AGENTS.md / CLAUDE.md changes
  - anything you skipped and why
