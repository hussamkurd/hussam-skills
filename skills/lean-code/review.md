# Review quality and find debt

Read only. Change nothing.

## Review quality

Follow the main path from the caller. Look for:

- unclear names, mixed responsibilities, deep nesting and state that is hard to follow
- one rule that must be changed in several places
- overengineering: unused options, wrappers that only forward, layers that expose the same complexity to their callers, code the project or standard library already has
- tests that protect no behavior, and risky logic with no test

Walk through one likely change and compare the places a maintainer must understand or edit before and after the proposed fix. Preserve boundaries that hide complexity or isolate effects, even for one caller. Keep independent policies separate. Check that the simpler version preserves contracts, failure behavior and required performance.

Apply the project's own conventions. Skip taste. Say when no change would help. Report any concrete bug you see, but leave requirements, cross-system risk and shipping decisions to Senior Review. If the user wants both, run one Senior Review.

## Find debt

Use the named scope, else the files that change most often in recent git history. Collect `shortcut:` comments, duplicated rules, code that is hard to trace and risky logic without tests. Rank by how often the code changes, the harm it can cause and the effort to fix it. Report at most ten items. Flag shortcuts with no upgrade point, and say what you did not read.

## Format

Use plain words, so a reader new to the code can follow. List bugs first under `Bugs`, then quality findings, most costly first. Number them in one sequence, so the user can say "fix 2 and 5". Give each one:

- **Title and location**: the change to make, with `file:line`.
- **Problem**: a concrete case. No case, no finding.
- **Simpler version**: the smallest equivalent, as a short diff when it fits.
- **Check**: how to confirm that behavior stays the same.
- **If skipped**: what it costs to leave it, in one sentence.

A `shortcut:` comment that names its limit is a decision. In a quality review, report it only when the limit is already reached.

End with `Verdict: clear`, or `Verdict: fix 1 and 3 first`, counting bugs too. Add the number of lines the findings would remove, if any, and one line on what you did not check. This verdict covers code quality, not readiness to ship.
