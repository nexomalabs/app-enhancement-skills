---
name: enhance-app
description: Improves an existing app from start to end - makes a work branch, tests and measures the app as it is, finds what hurts people most, fixes one thing at a time, and proves the result with a performance report and a change report. Use this whenever the user wants to enhance, improve, polish, modernise, speed up, clean up or "make better" an app or website, asks what should be improved, or wants it ready for release, even if they name only one part of it.
---

# Enhance an app

The aim is an app that is better for the people who use it, with proof, and a history the user can follow and undo. Five other skills do the separate steps: `new-branch`, `test-app`, `owasp-check`, `performance-report` and `change-report`. Load each one when its step comes. If one is not installed, do the step by hand, following the same idea.

If the user asks for one small thing, do that one thing: make a branch, fix it, test it, report it. The whole flow is for "make this app better".

## 1. Understand

Read the README, the project's own rules (such as `CLAUDE.md`), the structure and the latest commits. Find out who uses the app and for what. Open the app and use it once as a new person would.

Ask the user only what you cannot find out and what changes the plan: what matters most to them, what must not change, which devices they have. Ask once, together.

## 2. Branch

Use `new-branch` before the first edit.

## 3. Write down how it is now

Run the tests, use the app (`test-app`) and measure it (`performance-report`, side "before"). Do this before any change. Without a "before" there is no proof later.

If the app has a server, accounts, payments or personal data, check it with `owasp-check` too. Its findings go into the list of step 4.

## 4. Find and rank

Use [references/what-to-look-for.md](references/what-to-look-for.md). Note for each finding where it is, whom it hurts and how often, how to fix it, and what could break. Say what you have seen, and mark what you only suspect.

Sort them: data loss, crashes and security first; then things people cannot do; then waiting; then confusion; then looks. Show the user the short list with your recommendation, and wait for their choice where it is theirs: prices, wording of offers, removed features, new packages, a new design, anything about personal data. For clear mistakes inside what they asked for, go ahead.

Prefer a few finished improvements to many half-done ones. Removing something confusing is often better than adding something.

## 5. Improve, one at a time

For each item:

1. Repeat the problem first, so that you know you are fixing the right thing.
2. Make the smallest change that solves it, in the style of the code around it.
3. Add a test that would have caught it, if it can be tested.
4. Look at it in the running app, at a normal and a large text size.
5. If it was about speed, measure it again. Take it back if it did not help.
6. Commit it alone, if the user agreed to commits. One plain sentence that says what is different for people. Include the documentation that the change makes wrong.

Check `git status` before each commit, so that no test file, setting or side effect of a tool gets in.

## 6. Test everything again

Use `test-app` for the main flows, the changed places and the pages beside them, on a release build. The last change can break the first one.

## 7. Report

Measure the "after" side, and write the reports with `performance-report` and `change-report`. Look at both pages. If you used `owasp-check`, update its report: what is fixed, and what is still open.

Then tell the user, in this order: what is better for people, what they should look at or decide, what was not tested, and where the reports are. If something got worse, say it at the top.

## 8. Hand over

Pushing, merging, installing on a phone, sending to a store and deleting the branch each need the user's yes at that moment. An earlier yes was for an earlier thing. Stop what you started, and remove your test files.
