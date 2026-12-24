# hussam-skills

Choose a skill for the question you need answered. Each visual guide follows the same inventory example. A count of **zero** must be saved, while a missing count leaves stock unchanged.

![Choose Lean Code for maintainability, Senior Review for release risk, Black Box Testing for user-visible behavior, Production Ready for repository cleanup or Explain Change to understand what changed.](assets/choose-a-skill.svg?v=6076fcf2)

## Skills

Open a visual guide to see how the skill works and try an example prompt.

| Open a guide | What you will see | What changes |
|---|---|---|
| [Lean Code](skills/lean-code/README.md) | A handler before and after simplification, the engineering trade-offs and two ways to test the result | Edits code when asked to build, fix or simplify. Review and explanation are read-only. |
| [Senior Review](skills/senior-review/README.md) | How four review lanes examine the same change, decide what blocks shipping and turn decisions into a spec | Writes reports outside the checkout. Leaves source files alone. |
| [Black Box Testing](skills/black-box-testing/README.md) | A save that looks successful until reload, plus a sample test report | Performs browser actions on a test target. Can change test data. |
| [Production Ready](skills/production-ready/README.md) | Which comments stay, which decisions move and how the cleanup is checked | Edits source and documentation locally. Leaves the diff uncommitted. |
| [Explain Change](skills/explain-change/README.md) | How a change becomes one line, one picture, the exact code and one next step | Reads the repository only. Saves a page outside the checkout for larger changes. |

Each folder contains a `SKILL.md` for agents and a `README.md` for people. Use the skills independently in Claude Code, Codex or another compatible agent. [Jump to installation](#install) · [Engineering references](#engineering-references) · [Contribute](CONTRIBUTING.md)

## How they work together

Each skill works alone. For a larger change, this is a good order.

![Build with Lean Code, understand the result with Explain Change, look for risk with Senior Review, test what users see with Black Box Testing, then tidy code and docs with Production Ready.](assets/workflow.svg?v=32562fe3)

| Step | Example in Codex |
|---|---|
| Build | `$lean-code a zero count never gets saved. Reproduce it first, then fix it` |
| Explain | `$explain-change` |
| Review | `$senior-review review this branch, report only` |
| Test | `$black-box-testing check that zero survives a reload on staging` |
| Clean up | `$production-ready clean up the inventory package and its docs` |

Explain Change describes a change. Senior Review judges it. If the cleanup ships in the same PR, do it before the review.

## Which review should I use?

| Question | Example in Codex |
|---|---|
| Can a maintainer follow this code and simplify it safely? | `$lean-code review this handler for readability and duplicated rules` |
| What could this change break, and is it ready to ship? | `$senior-review review PR 412` |
| Is this small fix safe? | `$senior-review light` |
| Can I get the full review without a decision session? | `$senior-review review my staged changes, report only` |

Senior Review includes the code quality checks. Run it once when you want both. In Claude Code, replace `$` with `/`.

## Senior Review at a glance

> `$senior-review review PR 412`

![Risk asks whether the change could break production, Design whether it follows the principles, Scope whether it is what was asked for, and Verify whether it works. Together they produce one report.](skills/senior-review/lanes.svg?v=162f7694)

It works out which parts of your system the change touches, and checks each one.

![Senior Review checks the database, infrastructure, I/O, API contract, security and core logic a change touches. It then answers four safety questions: rollback, feature gate, what must not change and blast radius. Production is never touched by default.](skills/senior-review/infrastructure.svg?v=83dda150)

It also checks the design against [eight principles](skills/senior-review/README.md#design--does-it-follow-the-principles).

## Explain Change at a glance

> `$explain-change PR 412`

![An example answer. The first line says a stock count of zero is now saved. A before and now picture, the changed lines, a check, the test result and one next step follow.](skills/explain-change/answer.svg?v=91585daf)

It is shaped for readers with ADHD and helps anyone short on time. [See the guide](skills/explain-change/README.md).

## Lean Code in action

> `$lean-code simplify this handler and check that zero still gets saved`

The original handler buries the write inside two checks. Early returns put the write and the log together on the main path. The explicit null check matters because a count of **zero** is valid.

![Before and after JavaScript example. Early returns reduce conditional nesting from three levels to one. Seven cases matched, including the order of saves and logs.](assets/lean-code.svg?v=e15537b0)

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

### Lean Code next to other skills

We gave five setups the same 12 Python tickets in a single prompt, five times each. The tasks covered inventory, billing, retry behavior, pagination, reporting and SQLite reservations.

![Median nonblank test lines across five runs were 132 for Lean Code, 135 for Ponytail, 171 for pstack Poteto, 173 for Code Simplifier and 177 without added guidance. Tests detected 113/120 for Lean Code, 107/120 for Ponytail, 109/120 for pstack Poteto, 113/120 for Code Simplifier, 113/120 for no added skill.](skills/lean-code/experiment.svg?v=8c4ed738)

All five setups passed every core check. **Lean Code and the no-skill baseline tied** on stress checks and fault detection. Their tests each caught 113 of 120 injected faults across five runs. Lean Code’s median test suite had 132 nonblank lines versus 177 for the baseline. Ponytail produced the shortest implementation at a median of 55 lines.

The experiment compares one response per prompt with tools disabled. [See the separate stress results and limitations](skills/lean-code/README.md#how-it-compares) or [run the benchmark](benchmarks/lean-code/README.md).

### Try Lean Code on your own changes

Use `$lean-code` in Codex or `/lean-code` in Claude Code, followed by a request.

| Task | Example request |
|---|---|
| Build | Add a retry limit. Zero means a single attempt. |
| Fix | A zero count never gets saved. Reproduce it first, then fix it. |
| Simplify | Flatten this handler and compare the result and write order. |
| Review | Find redundant checks in my diff without editing. |
| Find debt | Rank the technical debt in the inventory module. |
| Explain | Walk me through why a failed save skips the success log. |

## Install

Choose a skill by its command name. The examples below use `lean-code`. Substitute `senior-review`, `black-box-testing`, `production-ready` or `explain-change` for the other guides.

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

Omit `-g` for a project-only install.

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

## Engineering references

[Lean Code](skills/lean-code/README.md) uses these ideas to choose an implementation. [Senior Review](skills/senior-review/README.md) asks for evidence that a proposed change makes the code safer or easier to maintain. The questions below show how the skills apply each book.

For example, *Clean Code* encourages small functions, while *A Philosophy of Software Design* emphasizes how much complexity an interface hides. In the inventory handler, keep the distinction between zero and a missing count easy to see. Extract the save operation if doing so lets callers stop managing transaction details.

### Writing and changing code

| Book | Authors | Practical question |
|---|---|---|
| *The Pragmatic Programmer* | Andrew Hunt and David Thomas | If the stock rule changes, how many places must change together? |
| *Clean Code* | Robert C. Martin | Do the names and control flow make the main path easy to follow? |
| *A Philosophy of Software Design* | John Ousterhout | Which details can the module hide from its callers? |
| *Code Complete* | Steve McConnell | Are boundary values, defaults and error paths explicit? |
| *Design Patterns* | Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides | What actual variation would this pattern simplify? |
| *Refactoring* | Martin Fowler | Can we improve the structure in small steps and verify behavior after each one? |
| *Working Effectively with Legacy Code* | Michael Feathers | What existing behavior should we capture before changing untested code? |
| *Why Programs Fail* | Andreas Zeller | Where does the smallest failing case first diverge from a passing one? |

### Algorithms and program structure

| Book | Authors | Practical question |
|---|---|---|
| *Introduction to Algorithms* | Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein | How do time and memory grow with the input? |
| *The Art of Computer Programming, Vol. 1 — Fundamental Algorithms* | Donald E. Knuth | What stays true at each step, and why does the algorithm terminate? |
| *The C Programming Language* | Brian W. Kernighan and Dennis M. Ritchie | Who owns each resource and releases it on failure? |
| *Structure and Interpretation of Computer Programs* | Harold Abelson and Gerald Jay Sussman with Julie Sussman | Can the data representation change without changing the operations callers use? |

### Architecture and data

| Book | Authors | Practical question |
|---|---|---|
| *Designing Data-Intensive Applications* | Martin Kleppmann | What happens if a write succeeds but the caller times out and retries? |
| *Database Internals* | Alex Petrov | How does the index affect reads and writes under the expected workload? |
| *Software Architecture: The Hard Parts* | Neal Ford, Mark Richards, Pramod Sadalage and Zhamak Dehghani | Which components must change, deploy or recover together? |
| *Building Microservices* | Sam Newman | Does independent deployment justify a network boundary and its failure modes? |

### Delivery and teamwork

| Book | Authors | Practical question |
|---|---|---|
| *The Mythical Man-Month* | Frederick P. Brooks Jr. | Which work can proceed independently, and where will coordination slow it down? |
| *Staff Engineer* | Will Larson | Can another engineer act on the decision and verify the outcome? |
| *Extreme Ownership* | Jocko Willink and Leif Babin | Who will resolve the risk and confirm the fix? |
| *Peopleware* | Tom DeMarco and Timothy Lister | Can the team review this change without unnecessary context switching? |

## Contributing

Bug reports, examples, fixes and new skills are welcome. [Open an issue](https://github.com/hussamkurd/hussam-skills/issues/new) with a prompt that shows the problem, or follow the [contribution guide](CONTRIBUTING.md) to test a change and submit a pull request.

## Acknowledgments

These projects inspired the implementation and review workflows.

- DietrichGebert’s [Ponytail](https://github.com/DietrichGebert/ponytail) ([MIT](https://github.com/DietrichGebert/ponytail/blob/main/LICENSE)) inspired the focus on small, complete changes and reuse of existing code.
- Anthropic’s [Code Simplifier](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) ([Apache 2.0](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-simplifier/LICENSE)) inspired the emphasis on clearer names and simpler control flow while preserving behavior.
- Lauren Tan’s [pstack](https://github.com/cursor/plugins/tree/main/pstack) ([MIT](https://github.com/cursor/plugins/blob/main/pstack/LICENSE)) inspired the task-specific workflows, state modeling, test-first bug fixes and explanations of design choices.
- Senior Review draws on [pstack](https://github.com/cursor/plugins/tree/main/pstack) for adversarial checks and downstream impact, and [Cursor Team Kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit) for structural review.
- Matt Pocock’s [skills](https://github.com/mattpocock/skills) ([MIT](https://github.com/mattpocock/skills/blob/main/LICENSE)) inspired the code smell prompts, which come from Martin Fowler’s *Refactoring*, and the use of change history to find debt.
- Anthropic’s [Code Review](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review) and [PR Review Toolkit](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit) inspired rule validation and focused checks for errors, types, tests and comments.
- Explain Change combines ideas from four projects: Julius Brussee’s [caveman](https://github.com/JuliusBrussee/caveman) ([Apache 2.0](https://github.com/JuliusBrussee/caveman/blob/main/LICENSE)) for terse answers that keep every fact, [i-have-adhd](https://github.com/ayghri/i-have-adhd) ([MIT](https://github.com/ayghri/i-have-adhd/blob/main/LICENSE)) for ADHD-friendly structure, HumanLayer’s [show-me](https://github.com/humanlayer/skills) ([MIT](https://github.com/humanlayer/skills/blob/main/LICENSE)) for small text diagrams, and Nico Bailon’s [visual-explainer](https://github.com/nicobailon/visual-explainer) ([MIT](https://github.com/nicobailon/visual-explainer/blob/main/LICENSE)) for visual diff pages.

## License

[MIT](LICENSE)

## Safety

Skills run with your agent's permissions. Read a `SKILL.md` before you install it.
