---
name: lean-code
description: Implements features, fixes bugs and simplifies code with behavioral checks. Use for focused readability, maintainability and engineering principle reviews or explanations. Use Senior Review for a full PR or release assessment.
metadata:
  version: "1.3.1"
---

# Lean Code

Meet the requested behavior first. Prefer the version a maintainer can understand and debug in one pass. Among equally clear solutions, choose the smallest complete diff.

## Choose the work the user requested

Start with the named scope or the current diff. Read local conventions, relevant callers and tests. Identify the observable outcome, including errors and the order of side effects. Protect unrelated work and the user’s uncommitted edits.

- **Explain** without editing. Walk one input through the code to its outcome. Explain the constraint behind a surprising choice. Distinguish documented reasons from your interpretation.
- **Review code quality** without editing. Follow the main path from the caller. Check whether names reveal intent, responsibilities belong together, state and branches are easy to follow, and abstractions remove real duplication. Apply local conventions and relevant principles such as KISS, DRY, YAGNI, cohesion and low coupling. Ask what a maintainer must understand or change twice. For each material issue, cite the location, explain the cost and suggest a simpler equivalent with a behavior check. Skip cosmetic preferences. Say when no change would help.
  - Stop there for a quality review. Mention a concrete bug you encounter separately. Leave full requirements, cross-system risk, adversarial checks and shipping decisions to Senior Review. If explicitly asked for both, use one Senior Review with these quality checks in Design.
- **Build** from an observable acceptance case. For complex branching, list valid states and transitions first. If flags can contradict each other, consider one explicit state with the data each case needs. Keep a simple representation when it already works. Apply the same check when refactoring stateful code.
- **Fix** by tracing a failing input to the first point where actual behavior diverges from the requirement. Follow the regression steps below.
- **Refactor** against current behavior. Capture a baseline before changing structure. Report unrelated bugs separately. Leave clear code alone.

For mixed requests, separate intentional behavior changes from cleanup. Check each independently. Update affected callers, contracts and fixtures together.

## Establish evidence before editing

For a bug with a practical test path, write or reuse a focused regression test first. Assert the expected result through the interface the caller uses. Run it and confirm it fails for the reported reason. A setup error or an unexpected pass means the reproduction needs work. If a permanent test requires disproportionate infrastructure, use a repeatable command or small isolated example. Disclose any missing reproduction.

Trace the cause with observed values. After two unsuccessful fixes based on the same assumption, stop patching. State the assumption and run a check that could disprove it. Remove your own unsupported changes before trying another approach.

For a nontrivial refactor, run focused checks against the current working tree before editing. Record existing failures and capture uncovered behavior with a small check. Choose a measure tied to the problem, such as nesting depth, how many helpers a reader follows, mutable values tracked at once or places a rule must change. Use a direct count or existing tools. Skip metrics for trivial edits.

## Make one focused pass

- Ask what can be omitted. Remove redundant steps and speculative options. Prefer an existing project pattern, then a standard library facility, then an installed dependency. Justify any new dependency by the complexity it actually removes.
- Fix bugs at their shared cause. Before merging similar paths, identify the rule that requires them to change together. Compare defaults, failure behavior and side effects. Keep independent policies separate even if their code matches today.
- Before deleting code, check callers, exports, tests, configuration and dynamic registration. A search with no matches cannot rule out external consumers. Keep a public entry point if its use is uncertain and explain what evidence is missing.
- Name values for their role. Flatten nesting with guard clauses where cleanup and side effects remain intact. Replace nested ternaries and dense expressions with explicit branches when that makes the cases easier to follow.
- Keep helpers that explain a domain decision or isolate effects. Inline pass-through wrappers only after checking their callers and public contract. Avoid style churn. Comment on hidden constraints.
- Preserve validation, authorization, accessibility, error handling and resource cleanup. Check shortcuts against real input semantics. For example, a truthiness filter can silently discard valid zero and false values.

## Verify the result

- Cover new nontrivial logic with a focused test or executable assertion. Check a known requirement independently of the old code. Two versions can agree on the same mistake. For example, assert that saving zero actually writes zero.
- For a fix, rerun the original failing check unchanged and verify nearby behavior. Keep existing assertions unless the requirement changed. For a feature, exercise the acceptance case through the interface people use.
- For cleanup, replay the same inputs before and after. Include a normal case, a boundary and a failure where applicable. Compare results, errors, writes and their order. Isolate external effects.
- Compare the same measure over the same scope, including extracted helpers. Never claim savings against an imagined alternative. A lower count alone cannot justify a change.
- Review the final diff from the caller’s perspective. Can a maintainer trace the main path or change a rule more easily? Drop your own edits if they hide effects, move complexity elsewhere or add indirection without a concrete benefit. Preserve the user’s edits.

## Report briefly

Explain the problem, the decision and its effect in plain language. For a fix, name the cause and show what failed before and passed afterward. For cleanup, give any relevant measurement and explain any deliberate exception. Name checks run, remaining failures and limits of the evidence. Omit empty sections.
