# Senior Review

Use Senior Review to answer **“What must change before this ships?”** It reads the change, checks evidence in isolation and produces one report. You decide which fixes belong in a follow-up spec. The review leaves your working files untouched and never posts PR comments or deploys.

> `$senior-review review PR 412, report only. Check whether setting inventory to zero survives a reload.`

In Claude Code, use `/senior-review`. For a local clarity or simplification question, use [Lean Code](../lean-code/README.md).

[Engineering references for Lean Code and Senior Review](../../README.md#engineering-references)

![Risk asks whether the change could break production, Design whether it follows the principles, Scope whether it is what was asked for, and Verify whether it works. Together they produce one report.](lanes.svg?v=162f7694)

## 1. Establish what changed

For a PR, the reviewer identifies its base and head, reads the description, linked requirements and relevant discussion, and records the comparison. For a branch, it compares committed changes from the merge base by default. It lists local work it excluded. Ask explicitly for staged changes, working-tree changes or new source files to include those in a local snapshot.

Each changed file is mapped to one or more areas such as database, infrastructure, I/O, API, security, core logic or documentation. Reviewers use the same isolated snapshot. They work in parallel when available and sequentially otherwise.

The size and risk of the change set the depth. You can also choose it yourself.

| Depth | When | What runs |
|---|---|---|
| **Light** | About 150 changed lines or fewer, core logic only | One reviewer covers all four views |
| **Full** | Everything else | Four reviewers, then an attempt to disprove each critical finding |
| **Focus** | You name a topic, such as tests or errors | Only that topic, without a ship verdict |

If an earlier review left a spec, its tasks are checked first. When half or more are still open, the reviewer asks whether to implement them before reviewing again.

## 2. Look at the change four ways

Imagine a PR that promises to save an inventory count of zero. The examples below illustrate what each reviewer would investigate.

### [Risk](lanes/risk.md) · Could it break production?

![Senior Review checks the database, infrastructure, I/O, API contract, security and core logic a change touches. It then answers four safety questions: rollback, feature gate, what must not change and blast radius. Production is never touched by default.](infrastructure.svg?v=83dda150)

Trace the input from the request through the database, cache and other consumers. Look for swallowed errors, partial writes, retries, unauthorized access, stale data and costs that grow with real traffic. A correct database value can still appear wrong if the cache treats zero as missing.

The report names the one fact that makes the change safe, says how far it was proved, and answers four safety questions.

| Question | Evidence to look for in this example |
|---|---|
| Can we roll back? | Would reverting the code restore lost counts, or would records also need repair? |
| Is there a feature gate? | If the new path is switched off, which writer handles updates? |
| What must stay true? | Missing counts leave stock alone. Explicit zero must persist. Older clients must still read it. |
| How far can a failure spread? | Does the bad value affect one item, shared inventory, or every consumer of a stock event? |

### [Design](lanes/design.md) · Does it follow the principles?

![Eight principles with an example of what each flags: SOLID, KISS, YAGNI, DRY, existing patterns, fail fast, low coupling and behaviour tests.](principles.svg?v=bccf50a0)

It first learns which principles your project uses. One the project does not use is never a finding.

Read the standards that apply to each file and compare them with neighboring code. Check ownership, branching, type constraints, duplicate policies and wrappers. A module growing past 1,000 lines prompts inspection. The reviewer must still show how its responsibilities became harder to follow.

For example, if three handlers now interpret missing counts differently, show the conflicting branches, where the shared rule belongs and which cases a simpler design would preserve.

### [Scope](lanes/scope.md) · Is it what was asked for?

Map each requirement to implementation and test evidence. Check configuration, comments, docs and unrelated edits. If the ticket promises both single-item and bulk updates, a working single-item handler covers only part of the requirement. The report distinguishes a proven omission from a path the reviewer could not check.

### [Verify](lanes/verify.md) · Does it really work?

Run relevant project checks, then challenge the highest-impact assumptions with isolated examples. Check observable results against the requirement. Where possible, replay the same case on the base and the proposed version to identify a regression. An unavailable service or broken test setup leaves a gap in the evidence.

For the inventory case, start at eight, save zero, then read the item again. A successful HTTP response alone cannot establish what was stored.

The review never connects to production unless you name the check and the target. The report lists the production elements a change touches and any question you need to answer.

## 3. Decide what the evidence supports

![A critical defect or unresolved release-critical check leads to Do not ship. Required fixes lead to Ship after changes. No required fixes leads to Ship.](verdict.svg?v=96e7bc4a)

The lead reviewer checks proposed findings against the baseline, looks for evidence that disproves them and combines duplicates by cause. Confirmed findings are grouped as **critical**, **code** or **trivial**. Unproven risks go into verification with the missing check. Confidence is reported separately from the verdict.

> **Illustrative finding · Preserve zero in the inventory writer**<br>
> **Where** — `inventory/update.ts:42`<br>
> **Observed** — Starting at 8, saving 0 returns success but the next read returns 8.<br>
> **Cause** — The writer skips every falsy count.<br>
> **Proposed change** — Skip only absent counts.<br>
> **Done when** — A read after saving 0 returns 0, and an omitted count leaves 8 unchanged.

## 4. Turn review decisions into work

A report-only request stops after the Markdown and HTML reports. In a full review, you can take all recommendations, handle only the critical findings, or decide item by item. You can also amend a proposed fix.

![Accepted findings become tasks with checks. Rejected findings are recorded with reasons. Deferred work goes to follow-ups.](decisions.svg?v=e7b379c3)

The reviewer records whether to ship after fixes or hold, and whether to request an additional Codex gate after implementation. The reports live under `~/.agents/reviews/<repo>/<pr-or-branch>/`.

- **`review.html`** shows the verdict, confidence, component risks, checks and filterable findings.
- **`review.md`** keeps the evidence and decisions. You can regenerate the HTML from it.
- **`spec.md`** gives the implementer the agreed tasks and checks after your decisions. A re-review compares those checks with the new head.

## Install

```sh
npx skills add hussamkurd/hussam-skills -g -s senior-review
```

## Use

Call `$senior-review` in Codex or `/senior-review` in Claude Code. Examples for Claude Code follow.

```
/senior-review            # current branch
/senior-review 412        # GitHub PR #412
/senior-review base=main  # force a base branch
/senior-review light      # one quick pass, no subagents
/senior-review full       # all four lanes, even for a small change
/senior-review focus on tests and errors
/senior-review staged changes, report only
/senior-review review my working-tree changes, including new source files
/senior-review html       # rebuild review.html from the last review.md, no new review
```

You can also render the page yourself from any finished review:

```sh
python3 scripts/render_html.py ~/.agents/reviews/billing-api/pr-412
```

After decisions, hand the spec to an implementation pass, for example: "implement `~/.agents/reviews/billing-api/pr-412/spec.md`".

## Files

- `SKILL.md`: the steps.
- `finding.md`: the finding shape, severities and evidence rule.
- `lanes/`: the brief for each parallel reviewer.
- `templates/`: the shape of `review.md` and `spec.md`.
- `scripts/render_html.py`: turns `review.md` into `review.html` (Python 3.8+, standard library only).

## Requirements

- `git` (required)
- `python3` (for `review.html`)
- `gh` (optional, for GitHub PRs)
- `docker` (optional, for throwaway databases)
- An issue-tracker tool (optional, to fetch the linked ticket)
- Subagent support (optional; without it the lanes run one after another)
