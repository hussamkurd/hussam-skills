#!/usr/bin/env python3
"""List git diff hunks, show them, or insert them exactly into an HTML page.

Python 3.8+, standard library only. Reads the repository and never changes it.
"""
import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

SECRET = re.compile(
    r"(^|/)(\.env[^/]*|\.npmrc|\.netrc|\.pypirc|\.pgpass|id_(rsa|ed25519)[^/]*"
    r"|(secrets?|credentials)(\.[^/]*)?)(/|$)|\.(pem|key|p12|pfx|tfstate)$", re.I)
MARKER = re.compile(r"\{\{diff:(.+?)\}\}")
COLORS = {"+": "add", "-": "del", "@": "hunk"}


def git(root, *args, ok=(0,)):
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if run.returncode not in ok:
        raise ValueError(run.stderr.decode(errors="replace").strip())
    return run.stdout.decode(errors="replace")


class Change:
    def __init__(self, status, path, text):
        self.path = path
        self.secret = bool(SECRET.search(path))
        head, *hunks = re.split(r"(?m)^(?=@@ )", text)
        self.hunks = [] if self.secret else hunks
        lines = [line for hunk in hunks for line in hunk.split("\n")[1:]]
        self.added = sum(line.startswith("+") for line in lines)
        self.removed = sum(line.startswith("-") for line in lines)
        self.title = f"{status} {path} +{self.added} -{self.removed}"
        if self.secret:
            self.note = "content hidden: this file may hold secrets"
        elif "Binary files" in head:
            self.note = "binary file"
        else:
            self.note = "" if hunks else "no line changes"


def load(args):
    root = Path(git(args.project, "rev-parse", "--show-toplevel").strip())
    base = git(root, "merge-base", args.base, args.head or "HEAD").strip()
    span = [base, args.head] if args.head else [base]
    options = ["--no-color", "--no-ext-diff", "--no-textconv", "-M"]
    fields = iter(git(root, "diff", *options, "--name-status", "-z", *span, "--").split("\0"))
    changes = []
    for status in fields:
        if not status:
            continue
        paths = [next(fields)]
        if status[0] in "RC":
            paths.append(next(fields))
        text = git(root, "--literal-pathspecs", "diff", *options, *span, "--", *paths)
        changes.append(Change(status[0], paths[-1], text))
    untracked = [] if args.head else [
        path for path in git(root, "ls-files", "--others", "--exclude-standard", "-z").split("\0") if path]
    for path in args.new:
        if path not in untracked:
            raise ValueError(f"--new {path}: not an untracked file (use its path from the repo root)")
        text = git(root, "diff", *options, "--no-index", "--", "/dev/null", path, ok=(0, 1))
        changes.append(Change("A", path, text))
    return changes, [path for path in untracked if path not in args.new]


def pick(changes, target):
    path, number = target, None
    if match := re.fullmatch(r"(.+)#(\d+)", target):
        path, number = match[1], int(match[2])
    change = next((c for c in changes if c.path == path), None)
    if change is None:
        raise ValueError(f"{path} is not in this change")
    if number is None or change.secret:
        return change, change.hunks
    if not 1 <= number <= len(change.hunks):
        raise ValueError(f"{path} has {len(change.hunks)} hunks, not #{number}")
    return change, [change.hunks[number - 1]]


def block(change, hunks):
    if not hunks:
        return f"<p>{html.escape(change.note)}</p>"
    rows = []
    for line in "".join(hunks).rstrip("\n").split("\n"):
        text = html.escape(line) or " "
        rows.append(f'<span class="{COLORS.get(line[:1], "")}">{text}</span>')
    return "<pre><code>" + "".join(rows) + "</code></pre>"


def render(changes, target):
    if target != "all":
        return block(*pick(changes, target))
    return "\n".join(
        f"<details><summary><code>{html.escape(c.title)}</code></summary>{block(c, c.hunks)}</details>"
        for c in changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["list", "show", "fill"])
    parser.add_argument("targets", nargs="*", help="show: path or path#hunk; fill: template and output")
    parser.add_argument("--project", default=".")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head")
    parser.add_argument("--new", action="append", default=[], help="untracked file that is part of the change")
    args = parser.parse_intermixed_args()
    if args.head and args.new:
        raise ValueError("--new works only without --head")
    changes, untracked = load(args)

    if args.command == "list":
        print(f"{len(changes)} files +{sum(c.added for c in changes)} -{sum(c.removed for c in changes)}")
        for change in changes:
            print(change.title + (f" ({change.note})" if change.note else ""))
            for number, hunk in enumerate(change.hunks, 1):
                print(f"  #{number} {hunk.splitlines()[0]}")
        if untracked:
            print(f"Untracked, not included: {len(untracked)}")
            print("\n".join(f"  {path}" for path in untracked[:30]))
    elif args.command == "show":
        for target in args.targets:
            change, hunks = pick(changes, target)
            print(change.title)
            print("".join(hunks) or change.note)
    else:
        if len(args.targets) != 2:
            raise ValueError("fill needs a template and an output path")
        source, output = map(Path, args.targets)
        if source.resolve() == output.resolve():
            raise ValueError("the output must not replace the template")
        page = source.read_text(encoding="utf-8")
        if left := re.search(r"\[\[.*?\]\]", page, re.S):
            raise ValueError(f"template still has {left[0]}")
        output.write_text(MARKER.sub(lambda m: render(changes, m[1]), page), encoding="utf-8")
        print(output)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"diff.py: {error}")
