# hussam-skills

Skills that help engineers work like seniors when they **build, review, test, and ship products with AI**, and ship them **with confidence**.

Each skill is a plain `SKILL.md` folder. It works with Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, and any other agent that reads skills.

## Skills

| Skill | Stage | What it does | Call it with |
|---|---|---|---|
| [lean-code](skills/lean-code) | Build · Simplify | Write, fix or simplify code. Ask for a read-only quality review of clarity, duplication and engineering principles. | `/lean-code` |
| [senior-review](skills/senior-review) | Review · Test · Ship | Review a PR, branch or local diff for correctness, requirements, downstream risk, structure and test gaps. Get an HTML report and a fix spec after decisions. | `/senior-review` |
| [production-ready](skills/production-ready) | Ship | Cleans a repo for production. Removes status and noise comments, debug leftovers and dead code, moves decisions into `docs/decisions/`, trims docs that copy the code, and asks before major `AGENTS.md` / `CLAUDE.md` changes. Tests must pass the same before and after. | `/production-ready` |
| [black-box-testing](skills/black-box-testing) | Test | Verifies acceptance points in a browser and delivers a linked report with optional cropped screenshots and red outlines. | `/black-box-testing` |

## Which review should I use?

| Question | Example in Codex |
|---|---|
| Can a maintainer follow this code and simplify it safely? | `$lean-code review this handler for readability and duplicated rules` |
| What could this change break, and is it ready to ship? | `$senior-review review PR 412` |
| Can I get the full review without a decision session? | `$senior-review review my staged changes, report only` |

Senior Review includes the code quality checks. Run it once when you want both. In Claude Code, replace `$` with `/`.

## Lean Code in action

> `$lean-code simplify this handler and check that zero still gets saved`

The original handler buries the write inside two checks. Early returns put the write and the log together on the main path. The explicit null check matters because a count of **zero** is valid.

![Before and after JavaScript example. Early returns reduce conditional nesting from three levels to one. Seven cases matched, including the order of saves and logs.](assets/lean-code.svg)

| Input | What both versions do |
|---|---|
| Missing item, missing count or null count | Return `null` without writing |
| Count of `0` or `3` | Save → log success → return the count |
| Count of `-1` | Reject the count before writing |
| Write fails for `1` | Attempt the save → throw the error → skip the success log |

<details>
<summary>Run the seven checks with Node.js</summary>

Save this example as `check.cjs` and run `node check.cjs`. Each version must meet the expected result for every input. If both accidentally skip zero, the check still fails.

```js
function before(item, save, log) {
  if (item) {
    if (item.count != null) {
      if (item.count < 0)
        throw Error("negative")
      save(item.count)
      log("saved")
      return item.count
    }
  }
  return null
}

function after(item, save, log) {
  if (!item || item.count == null)
    return null
  if (item.count < 0)
    throw Error("negative")

  save(item.count)
  log("saved")
  return item.count
}

const assert = require("node:assert/strict")

function run(update, item, fail) {
  const events = []
  function save(count) {
    events.push(["save", count])
    if (fail) throw Error("write failed")
  }
  try {
    const result = update(item, save, msg => events.push(["log", msg]))
    return { result, events }
  } catch (err) {
    return { error: [err.name, err.message], events }
  }
}

const skipped = { result: null, events: [] }
const cases = [
  [null, skipped],
  [{}, skipped],
  [{ count: null }, skipped],
  [{ count: 0 }, { result: 0, events: [["save", 0], ["log", "saved"]] }],
  [{ count: 3 }, { result: 3, events: [["save", 3], ["log", "saved"]] }],
  [{ count: -1 }, { error: ["Error", "negative"], events: [] }],
  [{ count: 1 }, { error: ["Error", "write failed"], events: [["save", 1]] }, true]
]

for (const [item, expected, fail] of cases) {
  assert.deepEqual(run(before, item, fail), expected)
  assert.deepEqual(run(after, item, fail), expected)
}
console.log("Both versions passed all 7 cases")
```

</details>

### Try Lean Code on your own changes

Use `$lean-code` in Codex or `/lean-code` in Claude Code, followed by a request.

| Task | Example request |
|---|---|
| Build | Add a retry limit. Zero means a single attempt. |
| Fix | A zero count never gets saved. Reproduce it first, then fix it. |
| Simplify | Flatten this handler and compare the result and write order. |
| Review | Find redundant checks in my diff without editing. |
| Explain | Walk me through why a failed save skips the success log. |

## Install

### Install Lean Code

With Node.js and npm installed, run **one** command in your terminal. Each option installs only Lean Code for your user account using the [skills CLI](https://github.com/vercel-labs/skills).

**Codex**

```sh
npx skills add hussamkurd/hussam-skills -g -a codex -s lean-code -y
```

**Claude Code**

```sh
npx skills add hussamkurd/hussam-skills -g -a claude-code -s lean-code -y
```

**Both**

```sh
npx skills add hussamkurd/hussam-skills -g -a claude-code codex -s lean-code -y
```

Omit `-g` for a project-only install. To install a different skill, replace `lean-code` with its name from the table above.

Start a new session in your project and try a read-only review.

| Tool | Prompt |
|---|---|
| Codex | `$lean-code review my diff without editing` |
| Claude Code | `/lean-code review my diff without editing` |

### Choose skills and agents interactively

```sh
npx skills add hussamkurd/hussam-skills -g
```

### Install the full Claude Code plugin

Choose this option if you want the whole collection in Claude Code. Skip the standalone Claude Code install above to avoid duplicate skills. Run these commands inside Claude Code.

```
/plugin marketplace add hussamkurd/hussam-skills
/plugin install hussam-skills@hussam-skills
```

Use the plugin prefix when calling a skill, for example `/hussam-skills:lean-code review my diff without editing`.

### Copy Lean Code manually for both tools

```sh
git clone https://github.com/hussamkurd/hussam-skills.git
mkdir -p ~/.claude/skills ~/.agents/skills
cp -R hussam-skills/skills/lean-code ~/.claude/skills/   # Claude Code
cp -R hussam-skills/skills/lean-code ~/.agents/skills/   # Codex
```

## Update

```sh
npx skills update -g                                # skills CLI
/plugin marketplace update hussam-skills            # Claude Code plugin
git -C hussam-skills pull                           # manual (copy again)
```

## Uninstall

| Installed with | Remove with |
|---|---|
| skills CLI | `npx skills remove lean-code -g` (all agents), or add `-a codex` for one agent |
| Claude Code plugin | `/plugin uninstall hussam-skills@hussam-skills`, then `/plugin marketplace remove hussam-skills` |
| Manual copy | `rm -rf ~/.claude/skills/lean-code ~/.agents/skills/lean-code` |

Check what is installed with `npx skills list -g`.

## Acknowledgments

These projects inspired the implementation and review workflows.

- DietrichGebert’s [Ponytail](https://github.com/DietrichGebert/ponytail) ([MIT](https://github.com/DietrichGebert/ponytail/blob/main/LICENSE)) inspired the focus on small, complete changes and reuse of existing code.
- Anthropic’s [Code Simplifier](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) ([Apache 2.0](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-simplifier/LICENSE)) inspired the emphasis on clearer names and simpler control flow while preserving behavior.
- Lauren Tan’s [pstack](https://github.com/cursor/plugins/tree/main/pstack) ([MIT](https://github.com/cursor/plugins/blob/main/pstack/LICENSE)) inspired the task-specific workflows, state modeling, test-first bug fixes and explanations of design choices.
- Senior Review draws on [pstack](https://github.com/cursor/plugins/tree/main/pstack) for adversarial checks and downstream impact, and [Cursor Team Kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit) for structural review.
- Anthropic’s [Code Review](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review) and [PR Review Toolkit](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit) inspired rule validation and focused checks for errors, types, tests and comments.

## License

[MIT](LICENSE)

## Safety

Skills run with your agent's permissions. Read a `SKILL.md` before you install it.
