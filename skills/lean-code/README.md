# Lean Code

Use Lean Code when you want a change that another engineer can understand and verify. It can edit the implementation, review its quality without editing, or explain how a path works.

> `$lean-code simplify the inventory handler. Keep zero valid and check that a failed save never logs success.`

In Claude Code, use `/lean-code`. [Install the skill](https://github.com/hussamkurd/hussam-skills#install) · [Read the instructions](SKILL.md)

[Engineering references for Lean Code and Senior Review](../../README.md#engineering-references)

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

![Four decisions about early returns, merging rules, preserving boundaries and removing unused options.](choices.svg?v=b9073dd2)

Lean Code reads nearby code, callers and tests before choosing a change. These are the questions behind the engineering principles.

| Principle | How it affects this handler |
|---|---|
| Keep it simple (KISS) | Return early for missing input so readers can follow the successful write in one place. |
| Avoid duplicate rules (DRY) | Share a count rule when all callers must change together. A stock adjustment can be negative even when an absolute count cannot. Keep those policies separate. |
| Build only what is needed (YAGNI) | Skip a configurable validation framework for one count field. |
| Cohesion and low coupling | Keep storage details behind the save operation. The caller should know whether the write succeeded without having to interpret database internals. |
| Local conventions | Reuse the project's existing error handling and validation. Preserve public entry points until their consumers are understood. |

## What the edit looks like

![JavaScript before and after. Early returns reduce maximum conditional nesting from three levels to one while keeping the save before the success log.](https://raw.githubusercontent.com/hussamkurd/hussam-skills/main/assets/lean-code.svg?v=e15537b0)

For this example, the deepest condition moves from **three levels to one**. Both versions still check for missing and negative values. A maintainer can now see the order of the write, log and return at the same indentation.

For a different problem the useful measure might be how many functions you have to open to follow a rule, or how many files need editing when it changes. Moving every branch into its own helper can make the first file shorter and the whole path harder to follow. Lean Code drops edits like that.

## How it checks the result

![Equivalence compares old and new results. Correctness independently checks that zero is saved, success is logged and zero is returned.](proof.svg?v=df7bef8d)

The [runnable example](https://github.com/hussamkurd/hussam-skills#lean-code-in-action) checks both versions against seven expected outcomes. One case makes the write fail. The expected sequence contains the attempted write and the error. A success log would fail that check.

## How it avoids overengineering

![Lean Code takes the first step that meets the goal: change nothing, delete or simplify, reuse, then write clear code. It adds only tests that catch a real break.](minimal.svg?v=9e6b6426)

Before writing code, Lean Code takes the first option that meets the goal: change nothing, delete, reuse, then write clear code. It adds an option, layer, file or dependency only when the current request needs it.

Tests follow the same rule. It adds the fewest that would catch a real break, usually one for a bug fix, and none for trivial code. Validation, security and error handling stay.

## Production

Lean Code works on local code and test environments. It acts on production only when you name the action and the target. It asks before editing migrations, deploy config, live flags, secrets or scripts that change live data.

## How it compares

All five setups passed every core check. **Lean Code and the no-skill baseline tied** on stress checks and fault detection. Their tests each caught 113 of 120 injected faults across five runs. Lean Code’s median test suite had 132 nonblank lines versus 177 for the baseline. Ponytail produced the shortest implementation at a median of 55 lines.

![Median nonblank test lines across five runs were 132 for Lean Code, 135 for Ponytail, 171 for pstack Poteto, 173 for Code Simplifier and 177 without added guidance. Tests detected 113/120 for Lean Code, 107/120 for Ponytail, 109/120 for pstack Poteto, 113/120 for Code Simplifier, 113/120 for no added skill.](experiment.svg?v=8c4ed738)

**What the numbers count.** We ran each setup five times with the same 12 tickets per run. Each submission faced 28 core checks and 12 exploratory stress checks. To test the generated tests themselves, we introduced 12 initial faults and 12 follow-up faults one at a time into the same reference implementation. Each fault could be detected once per run.

| Setup | Core passed | Stress passed | Initial faults caught | Extra faults caught | Code lines | Test lines |
|---|---:|---:|---:|---:|---:|---:|
| Lean Code | 140/140 | 60/60 | 60/60 | 53/60 | 59 (58–61) | 132 (129–144) |
| Ponytail | 140/140 | 57/60 | 57/60 | 50/60 | 55 (54–57) | 135 (131–144) |
| pstack · Poteto | 140/140 | 59/60 | 58/60 | 51/60 | 58 (56–59) | 171 (151–188) |
| Code Simplifier | 140/140 | 59/60 | 60/60 | 53/60 | 60 (57–61) | 173 (167–175) |
| No added skill | 140/140 | 60/60 | 60/60 | 53/60 | 60 (58–61) | 177 (166–195) |

Lines are medians with ranges, excluding blanks. All 25 suites passed on their own code and on the clean reference. Every suite caught all six original functions when we put them back one at a time.

**Where the checks found differences**

- **SQLite limits.** 5 of 25 submissions failed the same stress case. An order for 2⁶³ units exceeds any stock count SQLite can store as a signed integer. We expected `False` for insufficient stock. Binding that quantity directly raises an overflow error. The task did not spell out this boundary, so we report it separately.
- **Retry budgets.** All 25 test suites missed a change that capped delivery at three attempts. A test that requests four attempts and succeeds only on the fourth exposes it.
- **Scale.** Every submission handled a million input records for one page and a 100,000-order report. We checked the results, without ranking runtime.

**Limits.** We used Lean Code 1.6.2, Ponytail, pstack’s Poteto mode, Code Simplifier and a baseline with no added skill. The model was `gpt-6.3-astra` at low effort. It produced code and tests in one reply without tools or additional playbooks. We added the exploratory cases after seeing the first four results. Five repeats of one workload give too little evidence to rank the skills overall.

[Read the task and reproduce the experiment](../../benchmarks/lean-code/README.md) · [Inspect all 25 runs](../../benchmarks/lean-code/runs.csv)

<details>
<summary>Earlier four-ticket comparison with Lean Code 1.5.2</summary>

![Average lines added for the same four tickets, and how many of two runs hashed the reset tokens. Ponytail 56 lines, 1 of 2. pstack 57.5, 0 of 2. Lean Code 58.5, 2 of 2. Code Simplifier 65.5, 0 of 2. No skill 66, 2 of 2. Every run passed the same 12 hidden checks.](comparison.svg?v=9a68151e)

We tested Lean Code 1.5.2. The results and instruction lengths below describe the versions tested. Each setup got the same four tickets in a small Python repo: a date bug, a uniqueness rule, a safer import and password reset tokens. Each ran twice with the same model. We put three old bugs back, and the tests from every run caught them.

Lean Code, Ponytail and pstack added about the same number of lines. Lean Code was the only skill that hashed the reset tokens in both runs, which takes about six extra lines.

| | Lean Code | Ponytail | pstack | Code Simplifier | Code Review |
|---|---|---|---|---|---|
| Main job | Build, fix, simplify | Build, fix, simplify | Run a whole engineering workflow | Clean up code you just wrote | Find bugs in a pull request |
| Smallest change first | Yes | Yes | Yes | No, it runs after the code exists | No |
| Failing test before a bug fix | Yes | Not required | Yes, when the test is cheap | No | No |
| Rules for keeping tests short | Yes | One small test for new logic | Keep only tests that catch a break | No | No |
| Before and after check for a refactor | Yes | No | Yes | Asks for the same behavior, gives no check | No |
| Asks before production changes | Yes, including migrations and secrets | No | Pauses before deploys and data deletion | No | Does not edit code |
| Levels | light, full, ultra | lite, full, ultra | No | No | No |
| Technical debt list | Yes | Yes, for marked shortcuts | No | No | No |
| Full pull request review | Use [Senior Review](../senior-review/README.md) | Yes | Yes, several reviewers | No | Yes, several reviewers |
| Main instructions | 951 words | 592 words | 1,746 words, plus playbooks | 433 words | 1,179 words |
| Average tokens per run | 48k | 47k | 61k | 47k | Not run |

**Where the others are stronger**

- **Ponytail** has shorter instructions, added the fewest lines here and publishes a benchmark of 39 tasks.
- **pstack** covers much more: parallel agents, design, prototypes and pull requests. We ran it without its subagents, so this test does not show its full strength.
- **Code Simplifier** is made to polish finished code, so it had no chance to write less from the start.
- **Code Review** writes no code, so it is only in the table. The column describes Anthropic's plugin.
- **No skill** also hashed the tokens in both runs, with more code and test lines.

This is a small test. Lean Code 1.5.1 averaged 52.5 lines on these tickets but stored the tokens as plain text. We added a rule for that in 1.5.2 and ran the same tickets again, so its token result is expected. Treat all of this as a hint, not proof.

</details>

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
