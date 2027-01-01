# App enhancement skills

Five skills for [Claude Code](https://code.claude.com/docs) that improve an app you already have, and prove that it got better.

You say *"Enhance this app"*. Claude makes a branch of its own, uses and measures the app as it is now, shows you what hurts people most, fixes one thing at a time, tests everything again, and gives you two reports: how fast the app is now compared with before, and what changed in the code.

![Example of a performance report, with made-up numbers](examples/performance-report.png)

*An example with made-up numbers. See also the full [performance report](examples/performance-report.md) and [change report](examples/change-report.md).*

## The skills

| Skill | What it does | What you get |
| --- | --- | --- |
| **enhance-app** | The whole way, from the first look to the handover. Uses the other four. | A better app, one commit for each improvement, both reports |
| **new-branch** | Puts the work on its own branch before any file changes. Never pushes, and never touches your unfinished work. | A branch such as `enhance/faster-start` |
| **test-app** | Uses the app like a person: main tasks, large text, small screens, dark mode, no network, first start. Keeps tests away from your live server and shop. | A table of what was tested, the problems, and what was *not* tested |
| **performance-report** | Measures before and after, several times each, and separates a real change from noise. | `performance-report.html` with charts, and a `.md` version |
| **change-report** | Explains each commit in plain words, and points out risks: possible keys and passwords, changed permissions, new packages, missing tests. | `change-report.html`, and a `.md` version |

You can use each one alone.

## What you need

- Claude Code, git, and Python 3.9 or newer. The scripts need no other Python packages.
- Only for comparing screenshots: Pillow (`python3 -m pip install pillow`).
- Only for iPhone apps, and for timing from a screen film: a Mac with Xcode.
- Only for Android apps: the Android platform tools (`adb`).

## Install

### As a plugin

In Claude Code, type these two lines.

```
/plugin marketplace add nexomalabs/app-enhancement-skills
/plugin install app-enhancement@app-enhancement-skills
```

The skills are then called `/app-enhancement:enhance-app`, `/app-enhancement:test-app` and so on.

### Or copy the folders

For one project, so that everybody who works on it has them:

```bash
git clone https://github.com/nexomalabs/app-enhancement-skills.git
mkdir -p your-app/.claude/skills
cp -R app-enhancement-skills/skills/* your-app/.claude/skills/
```

For all your projects, copy them to `~/.claude/skills/` instead. Then start Claude Code again. The skills are now called `/enhance-app`, `/test-app` and so on.

## Use it

Open Claude Code in the folder of your app, and say what you want. Claude chooses the right skill by itself. You can also type its name.

| You want | Say |
| --- | --- |
| Everything | "Enhance this app. What matters most is that it opens fast." |
| Only tests | "Test the app on the Android emulator, also with the largest text size." |
| Only speed | "How fast does the app start? Make a performance report." |
| A comparison | "Compare the speed of this branch with main." |
| Only the code report | "Write a change report for this branch." |
| A safe start | "Make a new branch for the new settings page." |

### What happens during a full run

1. Claude reads your project and may ask you one or two questions.
2. It makes a branch. Your own branch stays as it is.
3. It tests and measures the app **before** changing anything.
4. It shows you a ranked list. You choose where it is your decision, such as prices, design or removed features.
5. It fixes one thing at a time, and checks each one in the running app.
6. It tests and measures again, and writes the reports into `enhancement-reports/`.
7. It tells you what is better, what to look at, and what was not tested. Nothing is pushed, merged or installed on your phone without your yes.

To see everything that was changed: `git diff main...enhance/faster-start`. To go back: `git switch main`.

## Always work on a new branch

The skill asks Claude to make a branch first. To make this a habit in your project, add this line to its `CLAUDE.md`:

```
Before changing any file, use the new-branch skill. Never work directly on main.
```

If you want a real lock, add a hook. It stops Claude's file edits while you are on `main`, `master`, `develop`, `trunk` or the default branch of your remote. This needs the skills copied into the project (see above). Put this into `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/new-branch/scripts/new_branch.py\" --hook"
          }
        ]
      }
    ]
  }
}
```

The hook sees Claude's editing tools. It does not see files that are changed by a terminal command, and it does not limit you. To protect the branch on GitHub as well, use GitHub's branch protection.

## Read the reports

**Performance.** The large dots are the medians, and the small dots are the single runs. Something counts as *better* or *worse* only when there are at least three runs on each side, the two groups do not overlap, and the difference is 3 % or more. From eight runs on, only the middle half of each group is compared, so that one odd run does not decide. Everything else is called *no clear change*, even if it looks nice.

**Changes.** Start with "Check before merging". Those warnings come from a simple search: they can be harmless, and the search cannot find everything. Then read "Not tested".

The reports are ordinary files on your computer. They load nothing from the internet. They contain file names and commit titles from your project, so look through them before you publish them.

## Use the scripts without Claude

```bash
# measure a command five times, before and after your change
python3 skills/performance-report/scripts/measure.py perf.json --metric "Build" --side before --runs 5 -- npm run build
python3 skills/performance-report/scripts/measure.py perf.json --metric "Build" --side after --runs 5 -- npm run build
python3 skills/performance-report/scripts/performance_report.py perf.json

# what changed since main
python3 skills/change-report/scripts/change_report.py --base main
```

Each script explains itself with `--help`. `performance_report.py --fail-on-worse` ends with an error when something got slower, which is useful in CI.

## Good to know

- The mobile steps come from work on a real Expo / React Native app. The steps for web and other kinds of apps are general guidance, and have been used less.
- A simulator shows whether something changed, but not how fast a real phone is.
- The skills lower the chance of mistakes, but do not remove it. Read the changes before you merge them.
- A full run takes time and uses your Claude plan. For a first try, ask for one thing, such as "test the start of the app".

## What is in here

```
.claude-plugin/     makes the repository installable as a plugin
skills/             the five skills, each with its own scripts
examples/           example reports of a made-up app, and the files they were made from
tests/              automatic tests for the scripts
```

After changing a script, run `python3 -m unittest discover tests`.
