# What to look for

Use the app first, then read the code. What you notice as a person ranks above what you notice as a programmer.

## Speed
- How long until the first useful screen? What is done before it that could wait?
- Does each tap answer at once, even if the work behind it takes longer?
- Does a page wait for the network while it has something saved to show?
- Does a long list stutter? Are large pictures drawn small?
- Do pages jump while they load?

## Clear to use
- Does each screen have one main action, and is it easy to see and to reach with a thumb?
- Does everything that can be tapped look like it? Does text that cannot be tapped look like a button?
- Can each sheet and dialog be closed, visibly, without changing anything?
- After an interruption, can people find the way back to what they were doing?
- How many taps does the most common task take? Which one is not needed?
- Do the words say what happens? "Delete 3 notes" is better than "OK".
- Are errors explained, with a way forward? Is there an undo for what hurts?

## For everybody
- The largest text size, a narrow phone, dark mode, a screen reader, reduced motion.
- Enough contrast: 4.5 to 1 for normal text, 3 to 1 for large text and for the shapes of controls.

## Reliable
- No network, a slow network, a server error, a refused permission.
- Two quick taps, closing in the middle of saving, old data after an update.
- Are errors swallowed silently somewhere?

## Safe and private
For an app with a server, accounts, payments or personal data, use the `owasp-check` skill. For all others, at least:
- Keys and passwords in the code or its history. Anything inside an app can be read by others.
- Personal data in logs, links or analytics. Permissions that are not needed.
- Packages with known holes: `npm audit`, or the tool of that language. Read what an update changes before you take it.

## Honest selling
- Price, period and renewal stand clearly beside the button. The way to close is visible.
- A saving is true and can be checked against the real prices. No invented hurry.
- An offer comes after the app has shown its use, and not in the middle of a task.

## Easy to keep up
- The same thing built in several places; code that nothing uses; files that do everything.
- Important rules, such as money, dates and limits, without a test.
- A README that no longer matches how the project is started.

Do not tidy code that is only old or not to your taste. Each change is a risk, and needs a benefit that you can name.
