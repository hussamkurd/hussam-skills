---
name: lean-code
description: Simplifies code with before-and-after evidence and keeps new implementations small and readable. Use for requests to simplify a diff, reduce nesting, remove overengineering, or implement a feature or fix with minimal changes. Supports review-only requests.
metadata:
  version: "1.1.0"
---

# Lean Code

Meet the requested behavior first. Prefer the version a maintainer can understand and debug in one pass. Among equally clear solutions, choose the smallest complete diff.

## Set the boundary

- Use the requested scope. For “simplify this” without a named target, start with the current changes. Leave unrelated work alone. For review-only requests, report concrete improvements without editing.
- Read local conventions, relevant tests and callers. Identify observable outputs, errors, side effects and their order. Preserve them during cleanup. For a feature or fix, isolate the intended behavior change and update affected callers, fixtures and contracts together.
- If cleanup exposes a separate bug, flag it separately. If the code is already clear, leave it alone.

## Establish a baseline

For a nontrivial refactor, capture the current code before editing, including the user’s uncommitted work. Run focused checks and record existing failures. Choose a measure that reflects the problem, such as maximum nesting in a handler or the number of places a rule must change. Use existing tools or a direct count. Skip numbers for changes like renaming a misleading variable.

## Make one focused pass

- Ask what can be omitted. Remove redundant steps and speculative options. Prefer an existing project pattern, then a standard library facility, then an installed dependency. Justify any new dependency by the complexity it actually removes.
- Fix bugs at their shared cause. Before merging similar paths, identify the rule that requires them to change together. Compare defaults, failure behavior and side effects. Keep independent policies separate even if their code matches today.
- Before deleting code, check callers, exports, tests, configuration and dynamic registration. A search with no matches cannot rule out external consumers. Keep a public entry point if its use is uncertain and explain what evidence is missing.
- Name values for their role. Flatten nesting with guard clauses where cleanup and side effects remain intact. Replace nested ternaries and dense expressions with explicit branches when that makes the cases easier to follow.
- Keep helpers that explain a domain decision or isolate effects. Inline pass-through wrappers only after checking their callers and public contract. Avoid style churn. Comment on hidden constraints.
- Preserve validation, authorization, accessibility, error handling and resource cleanup. Check shortcuts against real input semantics. For example, a truthiness filter can silently discard valid zero and false values.

## Verify the result

- For cleanup, repeat the same checks on the same inputs. Include a normal case, a relevant boundary and a failure path where applicable. Compare return values, errors, writes and their order. Use isolated fixtures or fakes for external effects. If coverage is thin, capture current behavior with a small test before editing.
- For a fix, reproduce the failure and verify the intended difference. Cover new nontrivial logic with a focused test or executable assertion. Distinguish expected behavior changes from regressions.
- Compare the same measure over the same scope, including extracted helpers. Never claim savings against an imagined alternative. A lower count alone cannot justify a change.
- Review the final diff from the caller’s perspective. Can a maintainer trace the main path or change a rule more easily? Drop your own edits if they hide effects, move complexity elsewhere or add indirection without a concrete benefit. Preserve the user’s edits.

## Report briefly

Explain what became easier and give the measured change when available. Mention any tempting simplification you deliberately skipped and why. State which checks ran, what passed or failed and what remains uncertain. Limit claims to the cases observed. For review-only work, cite the relevant code and label proposed improvements as predictions. Skip empty sections and routine scorecards.
