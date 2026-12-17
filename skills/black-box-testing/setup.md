# Setup

Use an existing browser tool if it can drive the feature and save screenshots. Otherwise install one of these Playwright options.

**Playwright MCP** needs Node.js. Add the server for your agent and reconnect the session so it discovers the tools. Other MCP clients can register `npx` with arguments `@playwright/mcp@latest`. See [Playwright MCP setup](https://github.com/microsoft/playwright-mcp#getting-started).

```sh
codex mcp add playwright -- npx @playwright/mcp@latest
claude mcp add playwright -- npx @playwright/mcp@latest
```

**Playwright without MCP** works in an isolated tools directory. Run your browser script from that directory so it can import `playwright`. See [Playwright browser installation](https://playwright.dev/docs/browsers).

```sh
qa_tools="$(mktemp -d)"
cd "$qa_tools"
npm install playwright
npx playwright install chromium
```

**Snapshot annotation** needs Python 3 and Pillow. If Pillow is missing, install it into a virtual environment and use that environment's Python. Coordinates are `left top right bottom` in the original image. Repeat `--box` for multiple highlights. Use a separate output file.

```sh
qa_snapshot_tools="$(mktemp -d)"
python3 -m venv "$qa_snapshot_tools/venv"
"$qa_snapshot_tools/venv/bin/python" -m pip install Pillow
```

```sh
python3 /path/to/black-box-testing/scripts/snapshot.py capture.png snapshots/01-submit.png \
  --crop 80 140 900 550 --box 140 250 550 300
```
