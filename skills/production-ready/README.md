# Production Ready

Use Production Ready to clean up a repository before handoff. It edits tracked source and documentation, preserves behavior and leaves the changes **uncommitted** for inspection. Use [Senior Review](../senior-review/README.md) for a release verdict.

> `$production-ready clean up the inventory package and its docs. Preserve the reason zero is valid, and rerun the existing checks.`

In Claude Code, use `/production-ready`. [Install](https://github.com/hussamkurd/hussam-skills#install) · [Read the instructions](SKILL.md)

## What stays, moves or goes?

![Keep an important constraint, remove stale status or debug noise, move lasting decisions into records and ask about consequential changes.](sort.svg?v=151af7dc)

The skill reads every in-scope source file. It distinguishes a comment that explains a constraint from one that repeats the next line. It also looks for unused imports, variables and functions, commented-out code and debugging leftovers. It keeps operational logging and current, actionable TODOs.

### Example cleanup

```diff
- // Phase 2 complete
- // Check whether count is null
  // Zero means sold out. A missing count leaves stock unchanged.
  if (count == null) return
- console.debug("temporary inventory trace", count)
  await save(count)
  logger.info("Inventory updated")
```

The inventory rule and the order of operations stay intact. A debug trace can go once its purpose is clear. If removing a function might affect an external caller, the skill raises that uncertainty before deleting it.

## Where explanations belong

| What the reader needs | Where it goes |
|---|---|
| A local constraint, such as why zero matters | One or two lines next to the relevant code |
| A lasting design choice and its trade-offs | A numbered record in `docs/decisions/` or the existing decision folder |
| Setup, deployment, environment variables and architecture | The README or project docs, checked against current code |
| A list of field names already maintained in a schema | A link to the authoritative schema where practical |

For example, a record about storing absolute counts would explain the original problem, the chosen representation and its consequences. The skill only records decisions still supported by the project. It avoids inventing a rationale from old progress notes.

**When you decide.** It can correct a stale command in `AGENTS.md` or `CLAUDE.md` directly. It asks before removing a rule, moving a section or changing its meaning, including in nested instruction files.

## How the cleanup is verified

![Record baseline checks, edit in scope and rerun the same checks. A new failure sends the responsible edit back for correction or reversal.](checks.svg?v=aed24a6a)

1. Identify tracked files and the project’s test, lint and type-check commands. Skip generated files, vendored code, lockfiles and migration history.
2. Record existing failures before editing. After cleanup, run the same commands and investigate any new failure.
3. Fix or undo the responsible cleanup edit. Report changed files, removals, decision records, documentation changes and anything skipped.

A matching baseline can include a pre-existing failure. Read the check results before deciding whether to ship.
