# Performance report: Example Notes app

> **Example with made-up numbers**, to show what the report looks like.

The app opens in about half the time, and the list answers faster. Saving a note did not clearly change. The download got a little bigger, because of the new icons.

**Result:** 5 better, 1 worse, 1 without a clear change.

- **App:** Example Notes 1.4 (made up)
- **Measured on:** One mid-range phone, the same one for both sides
- **Build:** Release build, installed fresh
- **Data used:** 500 notes, 40 of them with pictures
- **Before:** 1.3 (main)
- **After:** 1.4 (enhance/faster-start)
- **How:** Screen film at 60 pictures a second, 5 runs each; the first run does not count

## Results

| What | Before | After | Change | Result | Limit |
| --- | ---: | ---: | ---: | --- | --- |
| Cold start to the first note | 1,840 ms | 921 ms | −50 % | Better | 1,000 ms, kept |
| Back from the background | 310 ms | 180 ms | −42 % | Better |  |
| Open a note | 420 ms | 238 ms | −43 % | Better | 200 ms, missed |
| Save a note | 104 ms | 99 ms | −5 % | No clear change |  |
| Scrolling the list | 45 fps | 59 fps | +31 % | Better | 58 fps, kept |
| Memory with 500 notes | 215 MB | 166 MB | −23 % | Better |  |
| Download size | 24.1 MB | 25.3 MB | +5 % | Worse |  |

The numbers are medians. A change only counts as better or worse when both sides have at least 3 runs, the runs of the two sides do not overlap (from 8 runs on: their middle halves), and the difference is at least 3 %. Anything else is normal variation until more runs show otherwise. Values that are the same each time, such as a file size, are marked as exact and need only one run.

## What made the difference

- **The list loads 20 notes first, and the rest when needed**: most of the gain at the start and in memory
- **Pictures are kept in the size the screen needs**: smooth scrolling

## What to do next

- Opening a note is still over its limit of 200 ms: the text is prepared twice.
- Make the new icons smaller.

## Not measured

- Older phones
- Battery use
- A slow network

## Every run

| What | Side | Runs | Lowest | Highest | All values |
| --- | --- | ---: | ---: | ---: | --- |
| Cold start to the first note | before | 5 | 1,795 | 1,910 | 1,840, 1,795, 1,910, 1,822, 1,868 |
| Cold start to the first note | after | 5 | 890 | 940 | 905, 940, 890, 921, 933 |
| Cold start to the first note | note | | | | From the tap on the icon until the list can be read. |
| Back from the background | before | 5 | 295 | 322 | 310, 295, 322, 301, 318 |
| Back from the background | after | 5 | 172 | 191 | 180, 172, 191, 176, 185 |
| Open a note | before | 5 | 395 | 441 | 420, 395, 441, 410, 433 |
| Open a note | after | 5 | 229 | 250 | 233, 241, 229, 250, 238 |
| Save a note | before | 5 | 88 | 131 | 96, 120, 88, 131, 104 |
| Save a note | after | 5 | 86 | 117 | 91, 99, 117, 86, 108 |
| Scrolling the list | before | 5 | 43 | 47 | 44, 47, 43, 46, 45 |
| Scrolling the list | after | 5 | 58 | 60 | 59, 58, 60, 59, 60 |
| Memory with 500 notes | before | 3 | 212 | 220 | 212, 220, 215 |
| Memory with 500 notes | after | 3 | 164 | 171 | 164, 171, 166 |
| Download size | before | 1 | 24.1 | 24.1 | 24.1 |
| Download size | after | 1 | 25.3 | 25.3 | 25.3 |
