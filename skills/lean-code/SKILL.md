---
name: lean-code
description: Simplifies code and keeps new implementations small and readable. Use for requests to simplify a diff, reduce nesting, remove overengineering, or implement a feature or fix with minimal changes. Supports review-only requests.
metadata:
  version: "1.0.0"
---

# Lean Code

Meet the requested behavior first. Prefer the version a maintainer can understand and debug in one pass. Among equally clear solutions, choose the smallest complete diff.

## Set the boundary

- Use the requested scope. For “simplify this” without a named target, start with the current changes. Leave unrelated work alone. For review-only requests, report concrete improvements without editing.
- Read local conventions, relevant tests and callers. Identify observable outputs, errors, side effects and their order. Preserve them during cleanup. For a feature or fix, isolate the intended behavior change and update affected callers, fixtures and contracts together.
- If cleanup exposes a separate bug, flag it separately. If the code is already clear, leave it alone.

## Make one focused pass

- Ask what can be omitted. Remove redundant steps and speculative options. Prefer an existing project pattern, then a standard library facility, then an installed dependency. Justify any new dependency by the complexity it actually removes.
- Fix bugs at their shared cause. Consolidate duplicate logic when it represents the same rule. Keep similar code separate when its rules can change independently.
- Name values for their role. Flatten nesting with guard clauses where cleanup and side effects remain intact. Replace nested ternaries and dense expressions with explicit branches when that makes the cases easier to follow.
- Keep helpers that explain a domain decision or isolate effects. Inline pass-through wrappers only after checking their callers and public contract. Avoid style churn. Comment on hidden constraints.
- Preserve validation, authorization, accessibility, error handling and resource cleanup. Check shortcuts against real input semantics. For example, a truthiness filter can silently discard valid zero and false values.

## Verify and stop

Run focused checks before and after a refactor when feasible. For a fix, reproduce the failure and verify the correction. Cover new nontrivial logic with a focused test or executable assertion. Exercise the boundary most likely to change, including failure paths.

Read the final diff once. Drop changes that save lines at the cost of understanding. Report what changed, what passed and any unverified behavior or remaining risk.
