# Change report: Example Notes app

> **Example from a made-up project, to show what the report looks like.**

The list of notes opens faster and scrolls smoothly, and the Save button is now easy to see.

3 commit(s) on enhance/faster-start changed 7 file(s): 57 lines added, 16 removed. Compared with d5c07aecc (where this work branch started).

## What people will notice

- The notes appear about a second earlier.
- The list no longer stutters with many pictures.
- Save is a real button now, not only a word.

## Check before merging

Found by a simple search. Each one is a reason to look, not proof of a mistake.

|   | What | Why it matters | Where | Answer |
| --- | --- | --- | --- | --- |
| 👀 Look | Dependencies changed | Each new one is code from somebody else. Check that it is wanted, and not the side effect of a tool. | package.json | Wanted: image-cache 3 can make small pictures |

## Tested

| What | Result |
| --- | --- |
| Automatic tests | Passed: 3 of 3 |
| Normal and largest text, small and large phone | Passed |
| No network | Passed: notes open and save |

## Not tested

- Updating from versions older than 1.2
- Tablets

## Commit by commit

### Show the first 20 notes at once, and load the rest when needed

_cd892b3b1 · 3 file(s) · +32 −15_

All notes were prepared before the first one was shown. Now the first 20 come at once.

How to check it: Open the app with 500 notes, and scroll to the end.

_src/list/NoteList.tsx, src/list/pages.ts, tests/list.test.ts_

### Keep pictures in the size the screen needs

_859bb40ff · 2 file(s) · +15 −1_

Full pictures were drawn in a small space, and that made scrolling stutter.

How to check it: Scroll quickly through notes with pictures.

_package.json, src/list/thumbnail.ts_

### Show a clear Save button in the note

_e646f3d27 · 2 file(s) · +10 −0_

People did not see that the word Save could be tapped.

How to check it: Open a note at the largest text size: the button must be whole.

_README.md, src/note/NoteEditor.tsx_

## Packages

| Package | Before | After | In |
| --- | --- | --- | --- |
| image-cache | 2.1.0 | 3.0.0 | package.json |

## Where the changes are

| Folder | Files | Added | Removed |
| --- | ---: | ---: | ---: |
| src/list | 3 | 44 | 15 |
| src/note | 1 | 8 | 0 |
| (top folder) | 2 | 3 | 1 |
| tests | 1 | 2 | 0 |

## What kind of files

| Kind | Files | Added | Removed |
| --- | --- | --- | --- |
| Code | 4 | 52 | 15 |
| Documents | 1 | 2 | 0 |
| Dependencies | 1 | 1 | 1 |
| Tests | 1 | 2 | 0 |

## Every file

| File | State | Added | Removed |
| --- | --- | --- | --- |
| README.md | changed | 2 | 0 |
| package.json | changed | 1 | 1 |
| src/list/NoteList.tsx | changed | 0 | 15 |
| src/list/pages.ts | new | 30 | 0 |
| src/list/thumbnail.ts | new | 14 | 0 |
| src/note/NoteEditor.tsx | changed | 8 | 0 |
| tests/list.test.ts | changed | 2 | 0 |
