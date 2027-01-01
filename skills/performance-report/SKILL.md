---
name: performance-report
description: Measures an app before and after a change, and writes a performance report (Markdown, plus an HTML page with charts) that shows medians, every run, limits, and what is only noise. Use this whenever the user asks if an app is fast, wants it faster, or mentions slow start, lag, stutter, frame rate, memory, app size, load time, Lighthouse, a benchmark, a before/after comparison, or a performance report. Also use it after any work that claims to make something faster.
---

# Performance report

A report is worth reading only if the reader can trust the numbers. Most wrong performance claims come from the same few mistakes: a development build, one single run, different data on each side, or a fast computer in place of a real device. The steps below avoid those.

The scripts are in this skill's folder, and need only Python 3.9 or newer. Run them from the user's project with their full path.

## 1. Choose what to measure

Measure what a person waits for, in the order they meet it: opening the app, the first useful screen, the main action, scrolling, coming back. Then memory and download size. Five to eight measurements are enough.

Write down for each one where it starts and where it ends ("from the tap on the icon until the list can be read"). Without that, the number cannot be repeated.

Read [references/how-to-measure.md](references/how-to-measure.md) for the commands for Android, iOS, React Native, web and command-line programs.

## 2. Measure "before" first

Do this before you change any code; afterwards it takes a second build of the old version. Keep these the same on both sides, and write them in the file:

- a **release build**. Development builds are many times slower, in ways that say nothing about the real app;
- the same device, with the same data. Use as much data as a loyal user has, not an empty app;
- the same method, with nothing heavy running beside it.

Do five runs when you can, and at least three. Leave out the first one: it fills the caches.

```bash
P=<this skill's folder>/scripts
python3 $P/measure.py enhancement-reports/perf.json --metric "Production build" --side before --runs 5 -- npm run build
python3 $P/measure.py enhancement-reports/perf.json --metric "Cold start" --group Start --side before --budget 1000 --read "TotalTime: ([0-9]+)" -- ./cold-start.sh
python3 $P/measure.py enhancement-reports/perf.json --metric "Open Settings" --group Screens --side before --values 210 198 205
python3 $P/measure.py enhancement-reports/perf.json --metric "Download size" --unit MB --side before --exact --values 24.1
```

`--budget` is a limit to stay within. Use the user's own limit, or one from the platform, and say where it comes from. Leave it out if there is none.

## 3. Change one thing, measure again

Use `--side after`. Measure after each change, not only at the end, so that you know which change did what. Take out a change that made the code harder to read and helped nobody.

## 4. Write the report

Add these to the JSON file by hand. Leave out what you do not know; never fill in a likely value.

```json
{
  "title": "Performance report: <app>",
  "app": "<name and version>",
  "device": "<model and system version>",
  "build": "Release build",
  "data_set": "<what was in the app>",
  "before_label": "<version or commit>",
  "after_label": "<version or commit>",
  "date": "<when it was measured>",
  "method": "<how, and how many runs>",
  "summary": "<two or three sentences: what a person will notice>",
  "changes": [{"what": "<the change>", "commit": "<short id>", "effect": "<which number it moved>"}],
  "next": ["<what is still slow, and why>"],
  "not_measured": ["<older phones, battery, slow network, ...>"],
  "metrics": []
}
```

```bash
python3 $P/performance_report.py enhancement-reports/perf.json --out enhancement-reports
```

It writes `performance-report.md` and `performance-report.html`. Open the HTML page and look at it before you hand it over. With `--fail-on-worse` the command fails when a number got worse or missed its limit, which is useful in CI.

## 5. Tell the user

Begin with what a person will notice, then show the table. Keep to the verdicts of the script:

- **No clear change** means exactly that, even when the median looks better. Do not present it as a gain.
- **Too few runs** is not a result. Measure again, or say that it is not proven.
- **Worse** belongs in the first lines of your message, not at the end.

Say what was not measured. A simulator or emulator shows whether something changed, but not how fast a phone is, so label those numbers.
