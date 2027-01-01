#!/usr/bin/env python3
"""Start work on a branch of its own, and check later that you are still on it.

  new_branch.py "faster start"            makes enhance/faster-start from where you are
  new_branch.py "faster start" --from origin/main
  new_branch.py "faster start" --carry    takes uncommitted changes along
  new_branch.py --here                    uses the branch you are on, if it is not a shared one
  new_branch.py --check                   exit 0 only on a branch made or chosen like this
  new_branch.py --hook                    for Claude Code: stops file edits on a shared branch

Never pushes, stashes, resets or deletes anything.
Exit codes: 0 fine, 1 not on a work branch, 2 cannot be done, 3 uncommitted changes.
"""
import argparse
import json
import os
import re
import subprocess
import sys


def git(*args, ok=False):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if r.returncode and not ok:
        print(f"git {args[0]} failed: {r.stderr.strip()}", file=sys.stderr)
        raise SystemExit(2)
    return r.stdout.rstrip() if r.returncode == 0 else None


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48].strip("-") or "work"


def shared(name, where="."):
    """The branches other people build on: the remote's default one, and the usual names."""
    default = git("-C", where, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", ok=True) or ""
    return name in {"main", "master", "develop", "trunk", default.split("/", 1)[-1]}


def hook():
    """Claude Code sends the planned edit as JSON. Exit 2 stops it and shows Claude the reason."""
    try:
        path = json.load(sys.stdin)["tool_input"]
        path = os.path.abspath(path.get("file_path") or path.get("notebook_path"))
    except (ValueError, KeyError, TypeError, AttributeError):
        return 0
    where = os.path.dirname(path)
    while not os.path.isdir(where):
        where = os.path.dirname(where)
    if git("-C", where, "rev-parse", "--is-inside-work-tree", ok=True) != "true":
        return 0
    name = git("-C", where, "symbolic-ref", "--short", "-q", "HEAD", ok=True)
    if name and not shared(name, where):
        return 0
    print(f"Not changed: this repository is on {repr(name) if name else 'no branch'}. "
          "Start a work branch first, with the new-branch skill.", file=sys.stderr)
    return 2


def here():
    name = git("symbolic-ref", "--short", "-q", "HEAD", ok=True)
    if not name or shared(name):
        print(f"{repr(name) if name else 'No branch'} cannot be used for this work. Make a new branch instead.")
        return 1
    git("config", f"branch.{name}.enhancebase", git("rev-parse", "HEAD"))
    print(f"Using '{name}' for this work, from here on.")
    return 0


def check():
    name = git("symbolic-ref", "--short", "-q", "HEAD", ok=True)
    if not name:
        print("Not on a branch (detached HEAD). Make one before changing anything.")
        return 1
    base = git("config", "--get", f"branch.{name}.enhancebase", ok=True)
    if not base:
        print(f"'{name}' was not made for this work. Make a new branch before changing anything.")
        return 1
    print(f"On work branch '{name}', started at {base[:9]}.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name", nargs="?", help="what the work is about, in a few words")
    p.add_argument("--from", dest="start", default="HEAD", help="where to start (default: where you are)")
    p.add_argument("--prefix", default="enhance", help="first part of the branch name")
    p.add_argument("--carry", action="store_true", help="take uncommitted changes along")
    p.add_argument("--offline", action="store_true", help="do not ask the remote for news")
    p.add_argument("--check", action="store_true", help="only check the current branch")
    p.add_argument("--here", action="store_true", help="use the current branch for this work")
    p.add_argument("--hook", action="store_true", help="read a planned edit from Claude Code, and stop it on a shared branch")
    a = p.parse_args()
    if a.hook:
        return hook()

    if git("rev-parse", "--is-inside-work-tree", ok=True) != "true":
        print("This folder is not a git repository.")
        return 2
    if a.check:
        return check()
    if not a.name and not a.here:
        p.error("say what the work is about, or use --here or --check")
    if git("rev-parse", "--verify", "-q", "HEAD", ok=True) is None:
        print("This repository has no commit yet. Make the first commit, then start a branch.")
        return 2
    if a.here:
        return here()

    gitdir = git("rev-parse", "--absolute-git-dir")
    busy = [n for n in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")
            if os.path.exists(os.path.join(gitdir, n))]
    if busy:
        print("A merge, rebase or similar is not finished here. Finish it first.")
        return 2

    changes = git("-c", "core.quotepath=off", "status", "--porcelain")
    if changes and not a.carry:
        print("There are uncommitted changes, and they may be somebody's unfinished work:")
        print("\n".join("  " + line for line in changes.splitlines()[:30]))
        print("Ask the owner: commit them first, or take them along with --carry.")
        return 3

    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=10")
    if not a.offline and git("remote"):
        try:
            if subprocess.run(["git", "fetch", "--quiet"], env=env, capture_output=True, timeout=60).returncode:
                print("Note: the remote could not be reached, so this starts from what is on this computer.")
        except subprocess.TimeoutExpired:
            print("Note: the remote did not answer in time, so this starts from what is on this computer.")
    if a.start == "HEAD":
        behind = git("rev-list", "--count", "HEAD..@{upstream}", ok=True)
        if behind and behind != "0":
            print(f"Note: this branch is {behind} commit(s) behind its remote. Consider updating it first.")

    start = git("rev-parse", "--verify", "-q", a.start + "^{commit}", ok=True)
    if not start:
        print(f"There is no commit called '{a.start}'.")
        return 2
    came_from = git("symbolic-ref", "--short", "-q", "HEAD", ok=True) or start[:9]
    want = name = f"{a.prefix}/{slug(a.name)}"
    n = 2
    while git("show-ref", "--verify", "--quiet", f"refs/heads/{name}", ok=True) is not None:
        name = f"{want}-{n}"
        n += 1
    git("switch", "--no-track", "-c", name, start)
    git("config", f"branch.{name}.enhancebase", start)
    print(f"Now on '{name}', started at {start[:9]} (you were on '{came_from}').")
    print(f"Nothing was pushed. To go back: git switch {came_from}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
