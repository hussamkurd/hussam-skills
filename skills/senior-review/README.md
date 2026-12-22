# senior-review

Use Senior Review for a full PR, branch or explicitly requested local review. Use [Lean Code](../lean-code) for a quick check of readability, simplicity and engineering principles. Each skill works on its own.

## How it works

1. **Set up.** Pin the comparison and requirement. Work in a separate checkout. By default the review covers commits. Ask explicitly for staged or working-tree changes to review a local snapshot.
2. **Review.** Four reviewers work in parallel when available. The same checks can run sequentially.
   - **Risk** traces downstream consumers, silent failures, load, security, partial writes and rollback.
   - **Design** compares structure, type contracts and scoped project rules with simpler alternatives.
   - **Scope** checks requirements, comments, documentation and unrelated edits.
   - **Verify** challenges important assumptions with isolated tests and compares expected outcomes with actual behavior.
3. **Merge.** Recheck findings against the baseline, combine shared causes and separate confirmed defects from missing evidence. A missing release-critical check holds the recommendation until it is resolved. A report-only request ends here.
4. **You decide.** A summary grouped by component, then one clear question per finding: what changes, where, what the code does today, and what happens if you skip it. Accept, reject, defer, or change it. Last: ship or hold.
5. **Spec.** Accepted findings become tasks with a "done when" check. Rejected ones are listed as "do not change", deferred ones as follow-ups. Any implementation skill or agent can run it.

Output goes to `~/.agents/reviews/<repo>/<pr-or-branch>/`, outside the repo: `review.html` (a visual summary to open in a browser), `review.md` and `spec.md`. Your working tree is never touched.

## Install

```sh
npx skills add hussamkurd/hussam-skills -g -s senior-review
```

## Use

Call `$senior-review` in Codex or `/senior-review` in Claude Code. Examples for Claude Code follow.

```
/senior-review            # current branch
/senior-review 412        # GitHub PR #412
/senior-review base=main  # force a base branch
/senior-review staged changes, report only
/senior-review review my working-tree changes, including new source files
/senior-review html       # rebuild review.html from the last review.md, no new review
```

You can also render the page yourself from any finished review:

```sh
python3 scripts/render_html.py ~/.agents/reviews/billing-api/pr-412
```

After decisions, hand the spec to an implementation pass, for example: "implement `~/.agents/reviews/billing-api/pr-412/spec.md`".

## Files

- `SKILL.md`: the steps.
- `finding.md`: the finding shape, severities and evidence rule.
- `lanes/`: the brief for each parallel reviewer.
- `templates/`: the shape of `review.md` and `spec.md`.
- `scripts/render_html.py`: turns `review.md` into `review.html` (Python 3.8+, standard library only).

## Requirements

- `git` (required)
- `python3` (for `review.html`)
- `gh` (optional, for GitHub PRs)
- `docker` (optional, for throwaway databases)
- An issue-tracker tool (optional, to fetch the linked ticket)
- Subagent support (optional; without it the lanes run one after another)
