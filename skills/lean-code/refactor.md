# Refactor

Behavior must stay the same. Leave clear code alone and report unrelated bugs separately.

1. **Baseline.** Run the existing checks and record failures. Capture uncovered behavior with a small temporary check: a normal case, a boundary and a failure. Include results, errors, writes and their order.
2. **Simplify.** Remove dead code first. Then ask which reframing would make a whole branch, flag or layer disappear. Propose it first if it goes beyond the requested scope. Work in small steps and keep the checks passing.
3. **Compare.** Replay the same inputs. Also check one known requirement on its own, because both versions can share a mistake. Keep a temporary check only if it is worth a permanent test.
4. **Judge.** Can a maintainer follow the main path or change a rule more easily? Drop edits that hide effects or only move complexity. A lower line count alone does not justify a change.

Take care when you:

- **Merge similar code**: name the rule that makes both change together. Compare defaults, failures and side effects. Keep independent rules apart even if they look alike.
- **Delete code**: check callers, exports, tests, config and dynamic use. No search match does not rule out external users, so keep a public entry point when unsure.
- **Replace an internal API**: move all its callers and delete the old one in the same change.
- **Remove a check**: trace every path to it first. Validate where data enters and trust it inside.
- **Inline a wrapper**: keep helpers that explain a domain decision or isolate effects.
- **Touch state**: if flags can contradict each other, consider one explicit state. Keep a simple form that already works.
