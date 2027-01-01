# Starting, driving and filming an app

Contents: [iOS simulator](#ios-simulator) · [iPhone](#iphone) · [Android](#android) · [React Native and Expo](#react-native-and-expo) · [Web](#web)

Words in capitals are for you to fill in. First look for a script or a skill in the project that starts the app already.

## iOS simulator

Needs a Mac with Xcode. Make a device of your own, so that the user's simulators stay as they are:

```bash
xcrun simctl create "App check" "iPhone 17"     # names: xcrun simctl list devicetypes
xcrun simctl boot DEVICE
xcrun simctl install DEVICE path/to/App.app && xcrun simctl launch DEVICE BUNDLE_ID
xcrun simctl io DEVICE screenshot one.png
xcrun simctl ui DEVICE appearance dark
xcrun simctl ui DEVICE content_size accessibility-extra-extra-extra-large
xcrun simctl openurl DEVICE "myapp://wrong/link"
```

`simctl` cannot tap. For taps use a tool the project has (Maestro, Detox, an XCUITest), or write a small XCUITest that reads steps. Shut down and delete your device at the end.

## iPhone

Read "On somebody's own phone" in SKILL.md first.

```bash
xcrun devicectl list devices
xcrun devicectl device install app --device DEVICE path/to/App.app
xcrun devicectl device process launch --device DEVICE --no-activate BUNDLE_ID   # stays in the background
```

Without `--no-activate` the app jumps in front of whatever the person is doing. The phone must be unlocked and trusted, and the build signed for it. If signing fails, tell the user what Xcode says; do not change their certificates.

## Android

```bash
adb devices                                   # with more than one, use -s DEVICE everywhere
adb -s DEVICE install -r app.apk              # -r keeps the data
adb -s DEVICE exec-out screencap -p > one.png
adb -s DEVICE shell uiautomator dump /sdcard/ui.xml && adb -s DEVICE pull /sdcard/ui.xml   # finds places to tap
adb -s DEVICE shell input tap X Y
```

On an **emulator** you may also change settings. Write down the old value first, and put it back:

```bash
adb -s DEVICE shell settings get system font_scale
adb -s DEVICE shell settings put system font_scale 2.0
adb -s DEVICE shell wm size 720x1280 && adb -s DEVICE shell wm density 360    # 320 dp wide
adb -s DEVICE shell wm size reset && adb -s DEVICE shell wm density reset
adb -s DEVICE shell cmd uimode night yes
adb -s DEVICE shell cmd connectivity airplane-mode enable
```

Compute taps from the `bounds` in `ui.xml`, not from a picture that may have been made smaller.

## React Native and Expo

- Expo Go cannot run an app with its own native code; make a development or release build.
- Settings named `EXPO_PUBLIC_…` are written into the JavaScript. Removing `.env` from the copy is not enough when they are also set in the shell, or kept in the bundler's cache: start with `--clear`, then run `check_build.py`.
- To show one page in a certain state, let the **test copy** read the state from a small local file or server. That is quicker and steadier than tapping there each time.
- Android and iOS lay out text differently. Passing on one says little about the other.
- Put `textcheck.ts` into the app's own text component, in the test copy, and read the log.

## Web

- Use the browser tools of this session, or Playwright if the project has it.
- Widths 320, 390, 768 and 1440. Also 200 % zoom, and the browser's own larger text.
- Keyboard only: can everything be reached, and is the focus visible?
- Read the console and the network panel on each page: errors there often have no visible sign.
- Try the slow and offline modes of the developer tools, and reload in the middle of an action.
