# What to check

Choose what fits the app. The first group is for every app.

## The main things people do
- Each main action from start to end, and the result afterwards: saved, shown, still there after a restart.
- Back, close and cancel on each page, sheet and dialog. Is there always a visible way out, also when nothing was changed?
- Leaving in the middle: another tab, the home screen, a call, closing the app. Is the work still there, and can it be found again?
- Two quick taps on the same button. Does it happen twice?

## Can it be seen and used
- **Text size**: normal, large, and the largest the system offers. Look for cut words, buttons out of reach, text over text. Fixed heights are the usual cause.
- **Width**: 320 points, a normal phone, a large phone, a tablet if supported, and landscape if allowed.
- **Light and dark**, and a change between them while the app is open.
- **Screen reader**: each control has a name, a role and a state, in a sensible order. A sheet keeps the reader inside.
- **Reduced motion**: nothing important is only shown by movement.
- Controls look like controls. Plain text that can be tapped is missed by many; so is a value that can be changed but looks fixed.
- Touch areas of at least 44 points (iOS) or 48 dp (Android).
- Colour is never the only sign.

## Data
- First start, with nothing in it: does each empty page say what to do?
- One item; a great many; a very long name; emoji; text from right to left.
- Zero, the largest allowed value, yesterday, the change of year, another time zone.
- An update over the old version, with old data in it.

## When things go wrong
- No network from the start, and lost in the middle. A slow network. A server that answers with an error.
- Permission refused, and given later in the system settings.
- A wrong or old link into the app.
- Storage full, if the app saves much.

## Buying and accounts
Only in the shop's test mode.
- Price, period and renewal can be read before paying. Cancel, restore, and a purchase that fails.
- What was paid for opens at once, and stays open after a restart and without a network.
- Signing out, and signing in as somebody else: nothing of the first person remains.

## Before a release
- A release build from a clean copy, not the development build.
- Version number, icon, splash screen, links to help, terms and privacy.
- No test data, log output, test keys or half-finished pages.
- Each commit passes the tests by itself, so that one can be taken back alone: `git archive <commit> | tar -x -C <empty folder>`, install, test.
