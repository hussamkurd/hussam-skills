# Explain Change

Use Explain Change to answer **“What changed, and what does it mean?”** It turns a commit, branch or PR into one line, one picture and the exact code. It reads the repository and never edits it.

> `$explain-change PR 412`

In Claude Code, use `/explain-change`. [Install](https://github.com/hussamkurd/hussam-skills#install) · [Read the instructions](SKILL.md)

![An example answer. The first line says a stock count of zero is now saved. A before and now picture, the changed lines, a check, the test result and one next step follow.](answer.svg?v=91585daf)

## Why it reads this way

Long summaries are hard to follow, above all with ADHD. Every answer has the same parts in the same order, so you always know where to look.

| Problem | What the skill does |
|---|---|
| The point is buried | Says what is different now in the first line |
| Too much to hold in your head | Shows five ideas at most, grouped by what they do |
| Words alone are hard to picture | Draws the same path before and now |
| A summary can be wrong | Shows the real lines from git with their file and line |
| It is unclear what to do next | Ends with one small action |

Short does not mean incomplete. The skill accounts for every changed file and names what was not tested.

## Choose what to explain

| Request | What you get |
|---|---|
| `$explain-change` | Your current branch, with uncommitted work |
| `$explain-change last commit` | One commit |
| `$explain-change PR 412` | A pull request |
| `$explain-change PR 412 chat` | The chat answer only |
| `$explain-change last commit page` | A page, even for a small change |

Changes with three or more files, or two or more ideas, also get a page. It is one HTML file in `~/.agents/explanations/` that works offline, in light and dark mode. The full diff is folded at the bottom.

## Exact code on the page

A small Python script copies the diff from git into the page, so the agent does not retype it. You can also run it yourself from this folder:

```sh
python3 scripts/diff.py list --project ~/code/shop --base main
python3 scripts/diff.py show --project ~/code/shop --base main "src/stock.js#1"
```

It needs git and Python 3.8 or newer.

**Secrets.** The script hides the content of files such as `.env` and private keys. It decides by file name, so it cannot spot a password inside a normal source file. Check a page before you share it.

## Use it with the other skills

- After [Lean Code](../lean-code/README.md) builds something, use it to understand the result.
- Before [Senior Review](../senior-review/README.md), use it to learn what the PR does. Explain Change describes a change. Senior Review decides whether it is safe to ship.
