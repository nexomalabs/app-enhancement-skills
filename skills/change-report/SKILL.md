---
name: change-report
description: Writes a report of the code changes on a branch (Markdown and HTML) - what changed for users, each commit explained, files and packages, possible secrets and other risks, what was tested and what was not. Use this whenever the user asks what changed, wants a summary of the work, a change report, release notes, a handover, or something to read before merging or reviewing, and at the end of any larger piece of work on a branch.
---

# Change report

The reader wants to decide: can this be merged, and what should I look at? A list of files does not answer that. The script collects the facts from git, and you add what git does not know: why, for whom, and how it was tested.

The script is in this skill's folder. It needs only git and Python 3.9 or newer, and it only reads the repository.

## 1. Collect

Only commits are in the report, so see that the work is committed (ask first, if the user has not asked you to commit). Then:

```bash
python3 <this skill's folder>/scripts/change_report.py --draft-notes enhancement-reports/notes.json
```

The report starts where the work branch began. Use `--base origin/main` or `--base v1.3` for another starting point.

## 2. Explain

Read the real difference for each commit (`git show <id>`); do not write from memory or from the title alone. Then fill in `notes.json`:

- `summary`: two or three sentences in plain words, for somebody who does not read code.
- `for_users`: what a person will notice in the app. Empty is a fine answer for inside work.
- `commits`: for each one, `why` it was needed, and how to `check` it in under a minute.
- `tested`: what you ran and what came out, such as "248 of 248 passed". Only what really ran.
- `not_tested`: always something. Name the devices, versions and cases that nobody tried.
- `findings`: the answer to each warning, once you have looked at it.

## 3. Write and read it

```bash
python3 <this skill's folder>/scripts/change_report.py --notes enhancement-reports/notes.json --out enhancement-reports
```

Look at every warning yourself before you hand over the report. They come from a simple search: some are harmless, and it cannot find everything.

**Possible secrets** comes first. Every commit is searched, because a key that was added and removed again is still in the history. If one is real, stop: tell the user before anything is pushed, and never repeat the value, not even in the chat. If it was pushed already, the key must be replaced; removing it from the code is not enough.

## 4. Tell the user

Say in a few sentences what changed, what needs their eyes, and what was not tested. Then name the two files. The reports stay uncommitted unless the user wants them in the repository. They leave out author names and e-mail addresses, but they do show file names and commit titles, so mention that if the user plans to publish them.
