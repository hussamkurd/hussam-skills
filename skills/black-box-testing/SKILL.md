---
name: black-box-testing
description: Verify every requested acceptance point through a real browser on staging or local, with optional cropped screenshots, red outlines, and a linked test report.
license: MIT
metadata:
  version: 1.2.3
---

# Black Box Testing

Run with `$black-box-testing` or `/black-box-testing`. Add "with snapshots" for screenshots, or "without snapshots" for text only.

## Before testing

- Use the stated environment and feature URL.
- Unclear target, URL, or access: ask the user first.
- Use the browser tools or Playwright. Missing tools: follow [Setup](setup.md).

## Testing

- Turn the requested points into numbered checks.
- For a change: record the baseline, do the action, check the result.
- Use the normal browser UI, network panel, or live endpoint response.
- JSON output: click **Prettify JSON** (or "Pretty print") if it exists, so the result is easy to read.
- Step outside the browser: use an authorized API, CLI, or manual step, and say what you did.
- Step needs the user: ask, then resume.

## Verdict per check

- Behavior matches: say it is correctly matched.
- Any part does not match: say it is not matching the expected behavior, and which part.

## Snapshots (when requested)

- Capture before the next action changes the state.
- Crop to the proof, with enough context to identify the page or record.
- No unrelated tabs, desktop, or sensitive data.
- Draw a red rectangle with [snapshot.py](scripts/snapshot.py) and check it.

## Report

- Save `report.md`, and numbered PNGs in `snapshots/`.
- Each check: action, expected, observed, **Pass**, **Fail**, or **Blocked**.
- Write checks as numbered points, never tables, so the report is easy to copy into Jira.
- End with an overall verdict, **Pass** or **Fail**, and a short justification why.
- Every point has a result, and every image link opens.
- Close browser tabs and stop screen capture you started.
- Share the report in the conversation only. Post elsewhere only if the user says where.

```markdown
1. **Submit the form**: Pass
   - Expected: success banner
   - Result: banner appeared, correctly matched · [proof](snapshots/01-submit.png)

## Verdict: Pass
All 3 checks match the expected behavior.
```
