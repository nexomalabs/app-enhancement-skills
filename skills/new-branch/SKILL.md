---
name: new-branch
description: Puts work on a git branch of its own before any file changes, and checks that later steps are still on it. Use this at the start of every task that will change code in a repository, such as enhancing, fixing, refactoring, redesigning or speeding up an app, even when the user does not mention a branch. Also use it when the user says "new branch", "don't touch main", or "always work on a branch".
---

# New branch

The user should be able to throw the work away, compare it, or merge it when they choose. That only works when none of it lands on the branch other people build on. So make the branch first, before the first edit.

The commands below use `scripts/new_branch.py` in this skill's folder. Run it with its full path, from inside the user's repository.

## Start

```bash
python3 <this skill's folder>/scripts/new_branch.py "faster start"
```

Name it after the goal, in two to four words. The branch becomes `enhance/faster-start`, or `enhance/faster-start-2` when that exists. It starts from where the user is now, because that is the version they are looking at. Use `--from origin/main` when they want a clean start, and `--prefix` when the project has its own naming rule.

What the exit code means:

- **0**: done. Tell the user the name of the branch in one line, and how to go back.
- **3**: there are uncommitted changes. They may be somebody's unfinished work, so do not stash, commit or discard them. Show the list, and ask whether to take them along (`--carry`) or whether the user commits them first.
- **2**: it cannot be done yet: no repository, no first commit, or an unfinished merge. Say which. Offer `git init` only when there is no repository.

If the script says that the branch is behind its remote, mention it before going on. Updating later can mean conflicts.

## When the user has a branch already

Sometimes they say "work on this branch". Then use `--here`. It accepts the current branch unless it is a shared one (`main`, `master`, `develop`, `trunk`, or the default of the remote).

## Before each later step

```bash
python3 <this skill's folder>/scripts/new_branch.py --check
```

Exit 0 means that it is still a work branch. People switch branches in another window while you work, so check again before you commit.

## Limits to respect

- Never push, merge or delete a branch because of this skill. Those are the user's decisions, each time.
- One goal, one branch. Start a new one when the user moves to something unrelated.
- This skill is an instruction, and an instruction can be missed. If the user wants a guarantee, offer the hook: `--hook` stops file edits on a shared branch. The README of this project shows the setting. Add it only after the user agrees, because it changes how Claude Code behaves in that project.
