---
name: test-app
description: Tests an app the way people really use it, on a simulator, emulator, browser or a connected phone - main flows, large text, small screens, dark mode, offline, first start, odd data - without touching live services or the user's own data. Use this whenever the user asks to test, check, verify or try an app, says "make sure it works", asks if something is ready to release, or after any change to what people see or do in the app, even if automatic tests already pass.
---

# Test the app

Automatic tests show that the code does what its author thought of. This skill finds the rest: the button that is cut off at a large text size, the sheet nobody can close, the page that stays empty without a network. You find those only by opening the app and looking.

Scripts are in this skill's folder. Run them with their full path.

## 1. Be safe first

Testing must not reach real people. A test that posts to the live server, buys something or sends a message cannot be taken back.

- Find out what the app talks to: servers, shop, analytics, notifications. Read the settings by name; do not print their values.
- Work in a **copy** of the project without its live settings, or with settings for testing. Replace the shop and the server with pretend ones.
- Prove it before the first start. This looks for the real values in the built code, and prints only names:
  ```bash
  python3 <this skill's folder>/scripts/check_build.py --env /path/to/project/.env "http://localhost:8081/index.bundle?platform=ios"
  ```
  Use the address or folder your tool really loads. Exit 1 means: do not start it.
- Keep test tools, pretend data and test pictures out of the user's project.

## 2. Run what exists

Run the project's own tests, type check and lint, as its documentation says. Note the result before you change anything; otherwise you cannot tell which failures are yours. Look at `git status` afterwards, because some tools install packages or rewrite files by themselves.

## 3. Write a short plan

List the main things people do in this app, most important first, and the places the latest changes touch. Then choose from [references/what-to-check.md](references/what-to-check.md). Show the plan to the user if it is long; otherwise start.

For starting, driving and filming an app, read [references/devices.md](references/devices.md).

## 4. Use the app, and look

Do each step as a person would: tap, wait, go back, close. Take a picture after each step and **really look at it**. A test that only asks "is this text there?" passes on a page where the text is unreadable.

Useful tools:

- `assets/textcheck.ts` (React Native, test copy only): each text reports when a word is cut in two, when its end is missing, or when it lies outside its box. Much faster than searching by eye at each text size.
- `scripts/compare_shots.py before/ after/`: compares pictures to the pixel. Use it to prove that the pages you did not mean to change are the same.
- `scripts/film.swift` (Mac): reads from a screen film when something moved, and for how long. For flicker, jumps and waiting times.

Write down what you find as you go: where, what happens, what should happen, and how to repeat it.

## 5. When something fails

First suspect the test. Was the app ready? Was a pretend part missing? Is it the right build? Many "bugs" are mistakes in the script. Repeat it by hand before you report it, and say so when you could not repeat it.

After fixing something, repeat the failed step, then the steps around it. Then look for the same mistake elsewhere: a button cut off on one page often has sisters.

## 6. On somebody's own phone

A connected phone is in use by a person, with their data in it.

- Ask before you install or open anything, and say what they will see. Installing closes the app.
- Do not bring the app to the front while they are using the phone. Do not change settings, and do not cause passcode prompts.
- Update the app, never delete it: deleting removes its data. Check that their data is still there afterwards.
- Delete films and copies of their data when you are done, on the phone as well.

## 7. Report

Put the result first: works, works except for this, or not ready. Then a table with what was tested, where, and what came out. Then the problems, worst first, each with how to repeat it. Then **what was not tested**, such as real purchases, old phones, or the other platform. Give a count only for what really ran.

Stop the servers, simulators and programs that you started, and only those.
