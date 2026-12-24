# Black Box Testing

Use Black Box Testing to find out whether a feature actually works for someone using it. Give it a local or staging URL, access to a test account and a concrete outcome. It **performs the actions** in a real browser, so use a record you can safely change.

> `$black-box-testing On http://localhost:3000/inventory/demo, change the count from 8 to 0. Check the success banner and reload to confirm zero persists. Include snapshots.`

In Claude Code, use `/black-box-testing`. Replace the example URL with your test page. [Install](https://github.com/hussamkurd/hussam-skills#install) · [Browser setup](setup.md) · [Instructions](SKILL.md)

## Follow one change from action to evidence

![Illustrated browser example. The original count is 8. The tester enters 0 and saves. After reload the page shows 8, so persistence fails.](browser.svg?v=d62d321e)

A success banner and a saved value are two separate promises. In this illustrated failure, checking the banner alone would miss the problem.

1. **Confirm access.** If the target, environment or access is unclear, the tester asks before proceeding.
2. **Write down each acceptance point.** Record the initial value before taking an action that changes it.
3. **Exercise the feature.** Use the page, network panel or endpoint response. Format JSON for readability when the browser supports it. Disclose any authorized API, CLI or manual step outside the browser.
4. **Capture evidence while it is visible.** If you requested snapshots, the tester captures the banner before reloading. It crops each image, outlines the relevant detail in red and excludes private information.
5. **Check the final state.** Read the value again after reload and compare it with the requirement. The result establishes what a user can observe. It does not identify which internal component caused a failure.

## How to read the report

![Pass means the expected behavior was observed. Fail means a mismatch was observed. Blocked means the tester could not complete the check.](results.svg?v=b5c25014)

A blocked check records the missing prerequisite. If the tester needs your help, it asks and resumes after the step is complete.

### Example report

1. **Save zero and check the banner** · **Pass**
   - Expected a success banner after submitting the count.
   - Observed “Saved” immediately after submission.
2. **Reload the inventory page** · **Fail**
   - Expected the saved count to remain 0.
   - Observed 8 on the same item after reloading.

**Overall verdict — Fail.** The banner appeared, but the saved count did not survive a reload.

The tester writes numbered checks to `report.md` with an overall Pass or Fail and a reason. When requested, it links numbered PNGs in `snapshots/` and checks that each link opens. It closes tabs and capture sessions it started and shares the report in chat unless you specify another destination.

For a code-level investigation of a failed check, give the reproduction to [Lean Code](../lean-code/README.md).
