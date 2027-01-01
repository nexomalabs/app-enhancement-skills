# How to measure

Contents: [Any app, by film](#any-app-by-film) · [Android](#android) · [iPhone and iPad](#iphone-and-ipad) · [React Native and Expo](#react-native-and-expo) · [Web](#web) · [Command line and servers](#command-line-and-servers) · [Where the time usually goes](#where-the-time-usually-goes)

Words in capitals, such as `PACKAGE`, are for you to fill in. Tools change: when a command is refused, read its `--help` instead of guessing.

## Any app, by film

A film of the screen measures what a person sees, without changing the app. It is the fairest method for "how long until I can use it".

1. Film the screen while the action happens, several times with a pause of two seconds between.
2. On a Mac, build the reader once: `swiftc -O <test-app skill>/scripts/film.swift -o /tmp/film`
3. `/tmp/film changes start.mp4` lists when the picture changed, and for how long.
4. `/tmp/film shots start.mp4 shots 400 1.20,1.85` saves those moments. Look at them: the numbers mean nothing until you have seen which change is which.

The film's own rate limits the precision: at 60 pictures a second, a difference under about 17 ms cannot be seen.

## Android

- **Cold start**, five times:
  ```bash
  adb shell am force-stop PACKAGE && sleep 2 && adb shell am start-activity -W -n PACKAGE/.MainActivity
  ```
  `TotalTime` ends at the first picture, which may be the splash screen. Use a film, or `reportFullyDrawn()` in the app, for the first useful screen.
- **Smoothness**: `adb shell dumpsys gfxinfo PACKAGE reset`, use the app, then `adb shell dumpsys gfxinfo PACKAGE`. Read "Janky frames" and the 90th and 95th percentile.
- **Memory**: `adb shell dumpsys meminfo PACKAGE`, the line "TOTAL PSS".
- **Film**: `adb shell screenrecord --time-limit 30 /sdcard/start.mp4`, then `adb pull /sdcard/start.mp4`, then remove it from the phone.

With more than one device connected, add `-s DEVICE` to each command, so that you never touch the wrong one.

## iPhone and iPad

- **Simulator film**: `xcrun simctl io DEVICE recordVideo start.mov`, stopped with Ctrl-C. Good for comparing, not for the speed of a phone.
- **Real device**: Instruments in Xcode, with the templates App Launch, Time Profiler, Animation Hitches and Allocations. Or film the screen with QuickTime Player over the cable.
- **Starting it over the cable**: `xcrun devicectl device process launch --device DEVICE BUNDLE_ID`. `--terminate-existing` ends the running app first. Do that only when the owner knows, because it can take away what they are doing.

## React Native and Expo

- Use a release build: `npx expo run:ios --configuration Release` or `npx expo run:android --variant release`.
- **Inside the app**: note `performance.now()` at the two moments, and log the difference. Remove it afterwards.
- **Why it is slow**: the React Native DevTools profiler, in a development build, shows what draws too often. Use it for finding the cause, never for the numbers in the report.
- **JavaScript size**: `npx expo export --platform ios --output-dir /tmp/export`, then the size of the bundle. Compare exports made in the same way. If the project has live settings in `.env`, they end up in that folder, so delete it afterwards.

## Web

- **Lighthouse**, five times, against a production build:
  ```bash
  npx lighthouse URL --quiet --chrome-flags="--headless=new" --output=json --output-path=run1.json
  ```
  Read `audits["largest-contentful-paint"].numericValue`, `["total-blocking-time"]` and `["cumulative-layout-shift"]`.
- **Limits that are commonly used** for real visitors: LCP 2.5 s, INP 200 ms, CLS 0.1, at the 75th percentile. Lighthouse is a laboratory test and cannot measure INP.
- **Size**: the compressed size of what the first page loads, from the network panel.
- Ask before measuring a live site that belongs to somebody else, and do not load it heavily.

## Command line and servers

`measure.py` times a command by itself. That includes starting the program, so for something very short measure inside it. For a server, test a local copy, never production, unless the user asks for it.

## Where the time usually goes

Look here first. Measure before you believe it.

- Work done before the first screen that could wait until after it: fetching, analytics, reading everything from storage.
- A screen that waits for the network although it has something saved to show.
- Lists that build every row at once, or draw all rows again when one changes.
- Pictures much larger than the space they are shown in.
- Animations that make the app measure its layout in every frame.
- A fixed delay that somebody added to let something finish.
- Large packages loaded for one small function.
