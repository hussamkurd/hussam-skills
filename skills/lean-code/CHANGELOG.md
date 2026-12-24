# Changelog

## 1.6.4

- Update the guide diagrams with consistent line icons and clearer labels.

## 1.6.3

- Compare the 1.6.2 instructions across larger workloads and regression tests. Keep the earlier four-ticket comparison separate.

## 1.6.2

- Refresh diagram links so readers see the redesigned visuals.

## 1.6.1

- Refresh the guide diagrams with a distinct skill icon, shaded panels and brighter colors.

## 1.6.0

- Link the guide to the shared engineering references.
- Choose the design that makes the next change easier. Protect contracts, isolate effects and measure performance claims.
- Trace failures to their cause and check risky boundaries, including retries and concurrent updates.

## 1.5.2

- Store passwords and login or reset tokens as a hash, and other secrets encrypted.
- Update the comparison with new runs. It now shows token safety next to the line counts.

## 1.5.1

- Write fewer test lines: group related inputs, test a shared fix once, skip exhaustive combinations and existing helpers, and delete assertions that protect nothing.
- Add a measured comparison with Ponytail, pstack, Code Simplifier and Code Review to the README.
- Leave unrelated existing behavior alone when checking inputs near a bug.

## 1.5.0

- Shorten the main instructions to about 800 words. Refactor and review details move to `refactor.md` and `review.md`, which load only when needed.
- Stay active for the whole session, until `/lean-code off`.
- Add three levels: light builds and names a smaller option, full is the default, and ultra questions the request before building.
- Take the strongest missing rules from Ponytail: list every place a change must reach, never add a dependency for a few lines, keep values in the form received, prefer the option that is correct on edge cases, and split by job instead of line count.
- After a bug fix, check nearby inputs for new harm. Small code must still work in real use, for example retries with a pause.
- Build the smallest version of a vague request and name what was left out.
- Quality findings say what happens if they are skipped, and the verdict counts removable lines.

## 1.4.0

- Keep production separate. Act on it only on the user's explicit instruction, and ask before editing production elements such as migrations, deploy config or secrets.
- Add a check against overengineering before writing code: change nothing, delete, reuse, then write the shortest clear code.
- Limit tests to the fewest that would catch a real break. Quality reviews also flag overengineering and tests that protect no behavior.
- Add a visual of how it keeps changes and tests small.
- Add a review format with numbered findings, a concrete case, a simpler version, a check and a quality verdict. Bugs found on the way share the numbering and count in the verdict.
- Add a read-only request to find and rank technical debt, starting with the code that changes most often.
- Mark deliberate shortcuts with their limit and upgrade point.
- Refactor in small checked steps. Move all callers of a replaced internal API and delete it in the same change.
- Look for a reframing that removes whole branches or layers. Propose it first when it goes beyond the requested scope.
- Validate data where it enters. Describe what makes a test useful.
- Restore trigger words for nesting, duplication and overengineering.

## 1.3.1

- Add a visual README. Explain simplification decisions, behavior checks and the five request types.

## 1.3.0

- Focus read-only review on clarity, simpler alternatives and applicable engineering principles. Reserve release assessment for Senior Review.

## 1.2.0

- Choose a workflow for building, fixing, simplifying, reviewing or explaining code.
- Reproduce bugs with a focused failing check when practical, trace their cause and test repeated assumptions.
- Check expected outcomes independently, model valid states and assess how much a reader must track.
- Explain why decisions matter and distinguish evidence from interpretation.

## 1.1.0

- Measure relevant complexity before and after a refactor and compare results, errors and side effects.
- Check consumers before deleting code and confirm shared rules before merging similar paths.
- Discard edits that make maintenance harder. Report the improvement, deliberate exceptions and verification limits.

## 1.0.0

- Add Lean Code for focused implementation, behavior-preserving refactoring and read-only review.
