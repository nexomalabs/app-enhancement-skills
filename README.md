# App enhancement skills

Six skills for [Claude Code](https://code.claude.com/docs) that improve an app you already have, and prove that it got better.

You say *"Enhance this app"*. Claude makes a branch of its own, uses and measures the app as it is now, shows you what hurts people most, fixes one thing at a time, tests everything again, and gives you two reports: how fast the app is now compared with before, and what changed in the code. If the app has a server, accounts, payments or personal data, it is also checked against the OWASP Top 10, and you get a security report.

![Example of a performance report, with made-up numbers](examples/performance-report.png)

*An example with made-up numbers. See also the full [performance report](examples/performance-report.md) and [change report](examples/change-report.md).*

## The skills

| Skill | What it does | What you get |
| --- | --- | --- |
| **enhance-app** | The whole way, from the first look to the handover. Uses the other five. | A better app, one commit for each improvement, and the reports |
| **new-branch** | Puts the work on its own branch before any file changes. Never pushes, and never touches your unfinished work. | A branch such as `enhance/faster-start` |
| **test-app** | Uses the app like a person: main tasks, large text, small screens, dark mode, no network, first start. Keeps tests away from your live server and shop. | A table of what was tested, the problems, and what was *not* tested |
| **owasp-check** | Checks the app against the [OWASP Top 10:2025](https://top10.owasp.org/2025/), phone apps also against the OWASP Mobile Top 10, and apps that use AI against the [LLM Top 10](https://genai.owasp.org/top-10-for-llm-applications-2026/). Searches the whole git history for keys. Sends test requests only to a local copy, and changes no code until you have seen the findings. | `security-report.md`, with a result for each category, the findings with their fix, and what was *not* checked |
| **performance-report** | Measures before and after, several times each, and separates a real change from noise. | `performance-report.html` with charts, and a `.md` version |
| **change-report** | Explains each commit in plain words, and points out risks: possible keys and passwords, changed permissions, new packages, missing tests. | `change-report.html`, and a `.md` version |

You can use each one alone.

## Tested on a real app

These skills were tested on a real phone app, built with Expo / React Native for iPhone and Android, and the improvements were put into that app:

- **Enhanced**: the work was done on a branch of its own, and the changes were added to the app.
- **Security checked**: **owasp-check** went through the OWASP Top 10:2025 and the Mobile Top 10, and searched the whole git history for keys. It found real problems, none rated above low, and they were fixed.
- **Skills improved**: what we learned went back into the skills. For example, each finding is now checked for both iPhone and Android.

The scripts also have their own automatic tests. The security check has not been used on a web app, an app with a server, or an app that uses AI yet. If you try it on one, please open an issue and tell us how it went.

## What you need

- Claude Code, git, and Python 3.9 or newer. The scripts need no other Python packages.
- Only for comparing screenshots: Pillow (`python3 -m pip install pillow`).
- Only for iPhone apps, and for timing from a screen film: a Mac with Xcode.
- Only for Android apps: the Android platform tools (`adb`).

## Install

There are three ways. Use only one of them in a project, because otherwise you see each skill twice.

### In VS Code

The Claude Code panel does not take long `/plugin ...` commands. If you see *"This command didn't run"*, use the window instead:

1. Type only `/plugin` in the Claude Code panel and press Enter. The window **Manage Plugins** opens.
2. Open the tab **Marketplaces**, type `nexomalabs/app-enhancement-skills` into the field, and click **Add**. `app-enhancement-skills` appears in the list below:

   ![The window Manage Plugins with the tab Marketplaces open. The field contains nexomalabs/app-enhancement-skills, with the button Add beside it. Below is the entry app-enhancement-skills, with a round arrow and a bin.](examples/install/marketplaces.png)

3. Open the tab **Plugins**, find `app-enhancement` and **install** it. Do not stop after step 2: adding the marketplace only tells Claude Code where to look, and installs nothing.
4. You can install it for one project or for yourself in all projects. If you choose one project, the skills are missing in your other projects.
5. Start a **new chat**. A chat that was already open may not know the new skills.

### In the terminal

Start `claude` in the folder of your app, and type these two lines, one after the other:

```
/plugin marketplace add nexomalabs/app-enhancement-skills
/plugin install app-enhancement@app-enhancement-skills
```

Then start a new chat.

### Check that it works

Type `/app-enhancement:` in a new chat. The six skills should be offered:

| Type | To |
| --- | --- |
| `/app-enhancement:enhance-app` | improve the whole app |
| `/app-enhancement:new-branch` | start on a branch of its own |
| `/app-enhancement:test-app` | test the app like a person |
| `/app-enhancement:owasp-check` | check the security |
| `/app-enhancement:performance-report` | measure the speed |
| `/app-enhancement:change-report` | explain what changed |

### If a skill is missing

| What you see | What to do |
| --- | --- |
| "This command didn't run" | You are in VS Code. Type only `/plugin`, and use the window. |
| The marketplace is in the list, but there are no skills | The plugin is not installed yet. Do step 3. |
| It works in one project, but not in another | It was installed for one project. Install it in the other one too, or for yourself in all projects. |
| Only some of the skills, for example no `owasp-check` | You have an old version. Update it, as described below. |
| Installed, but this chat does not know it | Start a new chat. |

### Update or remove

In the tab **Marketplaces**, click the round arrow beside `app-enhancement-skills` to get the newest list. Then look in the tab **Plugins** whether `app-enhancement` has the new version, and start a new chat. The bin removes the marketplace.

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
| Only security | "Check this app against the OWASP Top 10." |
| Only leaked keys | "Search this project and its git history for keys and passwords." |
| Only speed | "How fast does the app start? Make a performance report." |
| A comparison | "Compare the speed of this branch with main." |
| Only the code report | "Write a change report for this branch." |
| A safe start | "Make a new branch for the new settings page." |

### What happens during a full run

1. Claude reads your project and may ask you one or two questions.
2. It makes a branch. Your own branch stays as it is.
3. It tests and measures the app **before** changing anything, and checks it against the OWASP Top 10 if it has a server, accounts, payments or personal data.
4. It shows you a ranked list. You choose where it is your decision, such as prices, design or removed features.
5. It fixes one thing at a time, and checks each one in the running app.
6. It tests and measures again, and writes the reports into `enhancement-reports/`. The security report then says what is fixed and what is still open.
7. It tells you what is better, what to look at, and what was not tested. Nothing is pushed, merged or installed on your phone without your yes.

To see everything that was changed: `git diff main...enhance/faster-start`. To go back: `git switch main`.

## The security check

`owasp-check` reads the code, the settings and the packages of your app, and gives a result for every category of the lists below.

### Which lists it follows

| List | Edition | Used for |
| --- | --- | --- |
| [OWASP Top 10](https://top10.owasp.org/2025/) | 2025 | Every app, and the server behind a phone app |
| [OWASP Mobile Top 10](https://owasp.org/projects/mobile-top-10) | 2024 | Phone apps |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/top-10-for-llm-applications-2026/) | 2026 | Apps that send text to an AI model |

The names and the order of the categories are OWASP's. The points to look for in each one are our own practical selection, not OWASP's text. This project is not made, checked or approved by OWASP.

| OWASP Top 10:2025 | The question |
| --- | --- |
| A01 Broken Access Control | Can I see or change what is not mine? |
| A02 Security Misconfiguration | Is something open that should be closed? |
| A03 Software Supply Chain Failures | Can I trust what the app is built from? |
| A04 Cryptographic Failures | Can secrets or personal data be read? |
| A05 Injection | Can input become a command? |
| A06 Insecure Design | Is a rule missing that no code could repair? |
| A07 Authentication Failures | Can I become somebody else? |
| A08 Software or Data Integrity Failures | Does it trust data or updates without checking them? |
| A09 Security Logging and Alerting Failures | Would anybody notice an attack? |
| A10 Mishandling of Exceptional Conditions | What happens when something fails? |

The points for each category are in [owasp-top-10.md](skills/owasp-check/references/owasp-top-10.md), [mobile-top-10.md](skills/owasp-check/references/mobile-top-10.md) and [llm-top-10.md](skills/owasp-check/references/llm-top-10.md).

### How it works

1. It writes down what is worth protecting, who uses the app, and where data comes in.
2. It goes through all categories, and searches the files and the git history for keys.
3. It follows each suspicion through the code, and shows it on a local copy where that is safe.
4. It rates what is left as critical, high, medium or low, by what can really happen in your app.
5. It writes the report and tells you the worst finding first.
6. It fixes the holes only if you want that: on a branch, one at a time, each with a test.

Each category gets one of five results: *problem found*, *suspected*, *nothing found*, *not checked* or *does not apply*.

### The rules it is given

- Check only apps that you own or may test.
- Send test requests only to a copy on your computer, with made-up data. A live server needs your yes each time.
- Never show the value of a key or password.
- Change no code before you have seen the findings.
- Never call an app "secure" or "OWASP compliant".

These are instructions to Claude, not a technical lock.

### The search for keys

[find_secrets.py](skills/owasp-check/scripts/find_secrets.py) looks through your files and the whole git history, with all branches, and also finds keys that were removed again. It prints the place and the kind, never the value:

```
src/config.js:12@3f2a9c81d0e4  AWS access key, only in the history
```

- **It knows** private keys, keys for AWS, GitHub, GitLab, npm, Slack, Stripe, SendGrid, Google, Supabase and AI services, passwords inside addresses, and common ways of writing a password in code. It also names files that often hold secrets, such as `.env` or `.p12`.
- **It leaves out** files that git ignores, the content of binary files, and submodules.
- **When it ends**, the exit code is 0 for nothing found, 1 for something to look at, and 2 when it could not look everywhere.
- **Checked and harmless?** Put the place into a text file, one per line, with the reason after ` #`, and use `--allow allowed.txt`.

A real key must be replaced at its service. Removing it from the code is not enough.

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

![Example of a change report: what people will notice, what to check before merging, what was tested and what was not, and each commit explained](examples/change-report.png)

*An example from a made-up project.*

The reports are ordinary files on your computer. They load nothing from the internet. They contain file names and commit titles from your project, so look through them before you publish them.

**Security.** Start with "Result", then the findings, worst first. *Confirmed* means that the way to the hole was followed in the code or shown on a local copy; *suspected* means that somebody must still look. *Nothing found* does not mean safe. The report explains how to attack your app, so keep it private until the holes are closed.

## Use the scripts without Claude

```bash
# measure a command five times, before and after your change
python3 skills/performance-report/scripts/measure.py perf.json --metric "Build" --side before --runs 5 -- npm run build
python3 skills/performance-report/scripts/measure.py perf.json --metric "Build" --side after --runs 5 -- npm run build
python3 skills/performance-report/scripts/performance_report.py perf.json

# keys and passwords in the files and the whole git history (prints places, never values)
python3 skills/owasp-check/scripts/find_secrets.py

# what changed since main
python3 skills/change-report/scripts/change_report.py --base main
```

Each script explains itself with `--help`. `performance_report.py --fail-on-worse` ends with an error when something got slower, which is useful in CI. So does `find_secrets.py` when it finds something. In CI it needs the full history (`fetch-depth: 0` in GitHub Actions).

## Good to know

- The mobile steps come from work on a real Expo / React Native app. The steps for web and other kinds of apps are general guidance, and have been used less.
- A simulator shows whether something changed, but not how fast a real phone is.
- The skills lower the chance of mistakes, but do not remove it. Read the changes before you merge them.
- The OWASP check is a careful reading by Claude, not a certificate or a professional penetration test. It can miss things and be wrong, and the search knows only common kinds of keys. Finding nothing is not proof.
- A full run takes time and uses your Claude plan. For a first try, ask for one thing, such as "test the start of the app".

## What is new

### 1.1.1

- Tested on a real phone app, and improved with what we learned there.
- **owasp-check** looks at each finding on both Android and iPhone, and checks whether "delete my data" removes everything.
- `find_secrets.py` is faster, and says how many different values it found.
- A longer install guide, with the steps for VS Code and help when a skill is missing.
- A picture of the change report.

### 1.1.0

- New skill **owasp-check**, with the OWASP Top 10:2025, the Mobile Top 10 (2024) and the LLM Top 10 (2026).
- New script `find_secrets.py`, which searches the files and the whole git history for keys and passwords.
- New `security-report.md`, with a result for each category.
- **enhance-app** now includes the security check when the app has a server, accounts, payments or personal data.
- Four new automatic tests for the search.

### 1.0.0

- The first five skills: enhance-app, new-branch, test-app, performance-report and change-report.

## What is in here

```
.claude-plugin/     makes the repository installable as a plugin
skills/             the six skills, with their scripts and reference lists
examples/           example reports of a made-up app, the files they were made from, and the pictures of the install guide
tests/              automatic tests for the scripts
```

After changing a script, run `python3 -m unittest discover tests`.

## License

[MIT](LICENSE), © 2027 Nexoma Labs. You may use, change and share the skills, also in paid work, as long as the copyright and license text stays with them.
