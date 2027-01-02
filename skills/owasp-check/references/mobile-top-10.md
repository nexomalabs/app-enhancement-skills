# OWASP Mobile Top 10 (2024), what to look for

The official text is at https://owasp.org/projects/mobile-top-10. Write these as `M1:2024` and so on, in a second table of the report. The points are a practical selection.

Anybody can unpack the app, read what is in it, and call its server without it. So a check inside the app alone never protects data on a server.

| | Category | What to look for |
| --- | --- | --- |
| M1 | Improper Credential Usage | Keys and passwords in the code, in `EXPO_PUBLIC_` variables, `app.json`, `Info.plist`, `strings.xml` or `BuildConfig`. Keys that are meant to be public must be limited to this app and to few rights. |
| M2 | Inadequate Supply Chain Security | Packages and native SDKs with known holes. Who holds the signing keys, and are they in the repository? Who can publish an update over the air? |
| M3 | Insecure Authentication/Authorization | Does the server check each request? Is a face or fingerprint check only a yes or no in the app, or does it unlock a key? |
| M4 | Insufficient Input/Output Validation | Links into the app, shared files, QR codes, data from other apps, messages between a web view and the app. |
| M5 | Insecure Communication | Exceptions in App Transport Security (`NSAllowsArbitraryLoads`), `usesCleartextTraffic`, certificate checks switched off. |
| M6 | Inadequate Privacy Controls | Personal data in logs, analytics, crash reports, the clipboard, the picture in the app switcher, or on the lock screen (notifications, widgets, live activities). Does "delete my data" remove everything, also temporary files, shared pictures, imported copies and what widgets and notifications hold? Does the privacy policy match the code? Permissions that are not needed. Privacy details in the shop that do not match. |
| M7 | Insufficient Binary Protections | Secrets or valuable logic that can be read from the release build. Judge by what it is worth: many apps need little here. |
| M8 | Security Misconfiguration | `android:debuggable`, `allowBackup`, exported activities, services and providers without permission, wide file provider paths, web views that may read files. |
| M9 | Insecure Data Storage | Tokens in AsyncStorage, `UserDefaults`, `SharedPreferences` or plain SQLite in place of Keychain or Keystore. Files in shared storage. What remains after signing out? |
| M10 | Insufficient Cryptography | Old methods, fixed keys or IVs in the code, weak random numbers. |

Check the release build as well as the code: merged manifests and the packed JavaScript often contain more than the source shows. `check_build.py` of the `test-app` skill looks for the real values of your `.env` in a build, and prints only names.
