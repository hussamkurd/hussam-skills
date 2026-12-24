# Contributing to hussam-skills

We welcome bug reports, clearer examples, fixes to existing skills and new skills. A small example of a skill making the wrong decision is especially useful.

## Report a problem or propose an idea

[Search existing issues](https://github.com/hussamkurd/hussam-skills/issues) or [open an issue](https://github.com/hussamkurd/hussam-skills/issues/new). Include the skill name and version, the tool you used, a minimal prompt, what happened and what you expected. Use synthetic examples and remove credentials, private code and customer data.

For a new skill, explain when someone would choose it over the [existing skills](README.md#skills). You can open a pull request directly for a focused fix.

## Submit a change

1. [Fork the repository](https://github.com/hussamkurd/hussam-skills/fork), clone your fork and create a branch from the latest `main`.
2. Keep the change focused. Agent instructions live in `skills/<name>/SKILL.md`. Update the skill’s `README.md` when its usage changes.
3. Try the edited skill from your checkout in a disposable project. Give the agent the local path to the edited `SKILL.md` so it uses your version. For a behavior change, compare the same prompt before and after. Include a nearby case that should stay the same.
4. Follow [the repository rules](AGENTS.md). Bump the plugin version in `.claude-plugin/plugin.json` and add a root `CHANGELOG.md` entry for every contribution, including documentation. For each changed skill, also bump `metadata.version` and update its changelog. Start new skills at `1.0.0` and add them to the [skills table](README.md#skills).
5. Run `claude plugin validate .` from the repository root. After committing, compare your branch with the original repository’s main branch. In a fork, `origin` usually points to your copy. If you named the original remote `upstream`, run `git fetch upstream main`, then `git diff upstream/main...HEAD --stat` and `git diff upstream/main...HEAD --check`.
6. Push to your fork and [open a pull request](https://github.com/hussamkurd/hussam-skills/compare) targeting `hussamkurd/hussam-skills` on `main`. Summarize the problem, the change, what you verified and any remaining gaps. For documentation changes, check the links and examples you edited.

## Example of useful evidence

> Lean Code simplified the inventory handler but skipped zero counts. With the same prompt after the fix, a count of zero triggers one save. A missing count still triggers none.

Only include material you have permission to contribute under the project’s [MIT license](LICENSE).
