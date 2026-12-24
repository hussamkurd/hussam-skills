# Changelog

Repo version, as in `.claude-plugin/plugin.json`. Each skill also keeps its own `CHANGELOG.md`.

## 2.12.5

- Refine the diagrams and plot the five-run benchmark ranges. Updated black-box-testing 1.2.4, explain-change 1.0.3, lean-code 1.6.4, production-ready 1.0.4, senior-review 2.6.3.

## 2.12.4

- Add a reproducible 12-ticket comparison and results from 25 runs to the README and Lean Code 1.6.3 guide.

## 2.12.3

- Show the visual guide in the skills directory and refresh diagram links for black-box-testing 1.2.3, explain-change 1.0.2, lean-code 1.6.2, production-ready 1.0.3, senior-review 2.6.2.

## 2.12.2

- Refresh all 17 README diagrams with dimensional icons and consistent skill colors across lean-code 1.6.1, senior-review 2.6.1, black-box-testing 1.2.2, production-ready 1.0.2, explain-change 1.0.1.

## 2.12.1

- Add a contribution guide and link it from the README so people can report issues, test changes and submit pull requests.

## 2.12.0

- Add 20 book references and practical questions to the README, linked from both skill guides.
- Lean Code 1.6.0 and Senior Review 2.6.0 now use the same criteria for simplicity, safe changes and evidence of quality.

## 2.11.0

- New skill: explain-change 1.0.0. It explains a commit, branch or PR with one line, a before/after picture, the exact code and one next step.
- Show how the skills work together in the README, and add Explain Change to the skill chooser.

## 2.10.2

- Update lean-code to 1.5.2 with a rule for storing secrets safely, and correct the skill comparison with new runs.

## 2.10.1

- Update lean-code to 1.5.1 with shorter tests that still catch a real break, and a measured comparison with similar skills.

## 2.10.0

- Update lean-code to 1.5.0: shorter instructions, a session mode with light, full and ultra levels, and the strongest missing rules from Ponytail.

## 2.9.0

- Update senior-review to 2.5.0 with light, full and focus reviews, a check of the previous spec, critical-only decisions and an attempt to disprove each critical finding.
- Update lean-code to 1.4.0 with explicit limits on overengineering and unneeded tests, a numbered review format, a technical debt request, shortcut comments and small-step refactoring.
- Both skills stay away from production unless the user explicitly asks, and raise a question when the work touches it.
- Add visuals for the Senior Review principles and infrastructure checks, and for how Lean Code avoids overengineering.
- Credit Matt Pocock's skills for the code smell prompts and the use of change history.

## 2.8.1

- Add a visual guide to choosing a skill and illustrated walkthroughs for lean-code 1.3.1, senior-review 2.4.1, black-box-testing 1.2.1 and production-ready 1.0.1. Skill behavior is unchanged.

## 2.8.0

- Expand senior-review to 2.4.0 with structural, adversarial and downstream checks in one report.
- Focus lean-code 1.3.0 on code quality, readability, simplification and engineering principles during review.

## 2.7.0

- Update lean-code to 1.2.0 with task-specific workflows, regression checks and guidance on modeling state. The README now tests both versions against explicit expectations.

## 2.6.1

- Show a Lean Code refactor side by side with seven runnable behavior checks. Skill versions are unchanged.

## 2.6.0

- Update lean-code to 1.1.0 with before-and-after measures, behavior checks and evidence for deletion and consolidation.

## 2.5.2

- Credit Ponytail and Code Simplifier as inspirations for Lean Code. Skill versions are unchanged.

## 2.5.1

- Clarify how to install and run Lean Code in Codex and Claude Code. Skill versions are unchanged.

## 2.5.0

- Add lean-code 1.0.0 to simplify code, preserve behavior and verify changes with focused tests.

## 2.4.0

- Update black-box-testing to 1.2.0: short lists, prettified JSON, a match verdict per check, and an overall Pass or Fail.

## 2.3.0

- Update black-box-testing to 1.1.0 with manual fallback, browser closeout, and a summary of the run.

## 2.2.0

- Add black-box-testing 1.0.0 for browser verification with linked screenshot evidence.

## 2.1.0

- New skill production-ready 1.0.0: cleans a repo for production, keeps the code as the source of truth, moves decisions to `docs/decisions/`, and asks before major `AGENTS.md` / `CLAUDE.md` changes.

## 2.0.0

- senior-review 1.1.1 → 2.3.0: four parallel review lanes, one question per finding with a recommendation, and a `spec.md` hand-off. 2.1.0 fixes the gaps a review of 2.0.0 found.
- senior-review 2.2.0 asks whether to run the Codex gate; 2.3.0 writes a visual `review.html` on every review with `scripts/render_html.py`, and `/senior-review html` rebuilds it from `review.md` without a new review.
- senior-review 2.0.0 was pushed without this entry; this release covers both.

## 1.1.1

- Add the MIT license.
- Add `AGENTS.md` with the rule: every push bumps a version and its changelog.
- senior-review 1.1.0 → 1.1.1.

## 1.1.0

- senior-review 1.0.0 → 1.1.0: four new principles (existing patterns, fail fast, low coupling, behaviour-first tests).

## 1.0.0

- First release with senior-review 1.0.0.
