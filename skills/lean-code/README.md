# Lean Code

Use Lean Code when you want a change that another engineer can understand and verify. It can edit the implementation, review its quality without editing, or explain how a path works.

> `$lean-code simplify the inventory handler. Keep zero valid and check that a failed save never logs success.`

In Claude Code, use `/lean-code`. [Install the skill](https://github.com/hussamkurd/hussam-skills#install) · [Read the instructions](SKILL.md)

## Choose a level

Lean Code stays on for the whole session once you call it. Switch at any time, or stop it with `/lean-code off`.

| Level | What it does | Use it when |
|---|---|---|
| `/lean-code light` | Builds what you asked and names a smaller option in one line | You already decided on the design |
| `/lean-code` (full) | Finds the smallest complete change and proves it works | Everyday work |
| `/lean-code ultra` | Also questions each part of the request before building | The request feels too big |

Safety, production and proof rules apply at every level.

## What counts as simpler?

Suppose a stock update arrives with `count: 0`. A missing count means “leave it alone.” Zero means “sold out.” A shorter check like `if (!count)` would silently discard a real update.

![Four decisions about early returns, merging rules, preserving boundaries and removing unused options.](choices.svg)

Lean Code reads nearby code, callers and tests before choosing a change. These are the questions behind the engineering principles.

| Principle | How it affects this handler |
|---|---|
| Keep it simple (KISS) | Return early for missing input so readers can follow the successful write in one place. |
| Avoid duplicate rules (DRY) | Share a count rule when all callers must change together. A stock adjustment can be negative even when an absolute count cannot. Keep those policies separate. |
| Build only what is needed (YAGNI) | Skip a configurable validation framework for one count field. |
| Cohesion and low coupling | Keep storage details behind the save operation. The caller should know whether the write succeeded without having to interpret database internals. |
| Local conventions | Reuse the project's existing error handling and validation. Preserve public entry points until their consumers are understood. |

## What the edit looks like

![JavaScript before and after. Early returns reduce maximum conditional nesting from three levels to one while keeping the save before the success log.](https://raw.githubusercontent.com/hussamkurd/hussam-skills/main/assets/lean-code.svg)

For this example, the deepest condition moves from **three levels to one**. Both versions still check for missing and negative values. A maintainer can now see the order of the write, log and return at the same indentation.

For a different problem the useful measure might be how many functions you have to open to follow a rule, or how many files need editing when it changes. Moving every branch into its own helper can make the first file shorter and the whole path harder to follow. Lean Code drops edits like that.

## How it checks the result

![Equivalence compares old and new results. Correctness independently checks that zero is saved, success is logged and zero is returned.](proof.svg)

The [runnable example](https://github.com/hussamkurd/hussam-skills#lean-code-in-action) checks both versions against seven expected outcomes. One case makes the write fail. The expected sequence contains the attempted write and the error. A success log would fail that check.

## How it avoids overengineering

![Lean Code takes the first step that meets the goal: change nothing, delete or simplify, reuse, then write the shortest clear code. It adds only tests that catch a real break.](minimal.svg)

Before writing code, Lean Code takes the first option that meets the goal: change nothing, delete, reuse, then write the shortest clear code. It adds an option, layer, file or dependency only when the current request needs it.

Tests follow the same rule. It adds the fewest that would catch a real break, usually one for a bug fix, and none for trivial code. Validation, security and error handling stay.

## Production

Lean Code works on local code and test environments. It acts on production only when you name the action and the target. It asks before editing migrations, deploy config, live flags, secrets or scripts that change live data.

## What changes with your request?

| Ask Lean Code to… | What it does |
|---|---|
| **Build** | Starts with an observable outcome. For complex state, identifies valid combinations before adding branches. |
| **Fix** | When practical, runs a regression check before editing, confirms the failure, traces the cause and reruns the same check. After two failed fixes based on one assumption, it tests that assumption directly. |
| **Simplify** | Records a baseline, makes a focused edit and compares results, errors and side effects. Flags unrelated bugs separately. |
| **Review quality** | Leaves files alone. Numbers each finding with a location, concrete case, simpler version, check and cost of skipping it, then gives a quality verdict. Can recommend leaving clear code as it is. |
| **Find debt** | Leaves files alone. Starts with the code that changes most often, collects `shortcut:` comments and ranks up to ten items by change frequency, harm and effort. |
| **Explain** | Walks one input through the code and distinguishes documented decisions from interpretation. Leaves files alone. |

The result should explain what became easier, what was verified and where uncertainty remains. For a shipping decision covering the whole change, use [Senior Review](../senior-review/README.md).
