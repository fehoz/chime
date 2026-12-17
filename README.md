# chime
Chime runs as many named countdowns as you like side by side, so the pasta, the laundry and the forty-minute focus block each get their own clock and their own bell.

## Overview

One window, one list. Each row is a timer with a name, the time left and a state (ready, running, paused or done). Add a timer by typing a name and a length at the top, select a row, and start it. Any number can run at once. When a countdown reaches zero the app rings the system bell three times and opens a small message that names the timer that finished.

## Typing a length

The length box is forgiving. All of these are valid:

| You type | Means |
|---|---|
| `5` | 5 minutes (a bare number is always minutes) |
| `90s` | 90 seconds |
| `25m` | 25 minutes |
| `1h30m` | one hour thirty minutes |
| `5:00` | 5 minutes 0 seconds (two parts are minutes:seconds) |
| `1:30:00` | one hour thirty minutes (three parts are hours:minutes:seconds) |

Spaces are ignored and letters are not case sensitive. Zero, negative values, gibberish, and anything over 99 hours are refused with a hint in the status line instead of creating a broken timer. If the name field is empty the timer is called "Timer 1", "Timer 2" and so on.

## Working with the list

- **Start / Pause** toggles the selected timer. Pausing keeps the exact remaining time.
- **Reset** returns the selected timer to its full length and stops it.
- **Remove** deletes the row.
- Double-click a row as a shortcut for Start / Pause.
- Starting a finished timer begins it again from the full length.

The display refreshes four times per second. Timing is based on a monotonic clock, so changing the system time or the machine's clock being adjusted does not make a countdown jump.

## Keyboard

| Keys | Action |
|---|---|
| Enter (in either text box) | Add the timer |
| Ctrl+N | Jump to the name field |
| Space | Start or pause the selected timer, while the list has focus |
| Ctrl+R | Reset the selected timer |
| Delete | Remove the selected timer, while the list has focus |
| Ctrl+Q | Save and quit |

Click a row first so that the list has focus; Space and Delete are deliberately ignored while you are typing in a text box.

## Some ways people use it

- **Cooking.** Name the timers after the dishes: "Rice 12m", "Roast 1h30m", "Rest 10m". Start each when it goes on the heat and let the bell tell you which one needs attention.
- **Focus blocks.** Keep a "Focus 25m" and a "Break 5m" timer saved permanently. When one finishes, reset and start the other.
- **Meetings and calls.** Add a ten-minute timer for each agenda item before the meeting starts, and start them one at a time.
- **Short reminders.** Type `45s` or `2` for a quick nudge such as "check the oven" without leaving a note on the desk.

Because saved timers come back at full length on every launch, the usual routine is to build your small collection once and then simply select and start.

## The bell

chime uses tkinter's built-in `bell()`, which asks the operating system for its standard alert sound. Whether you hear anything depends on your system settings. A silent or muted alert sound means a silent chime, and the message box that appears is then the only signal. For long timers, make sure the machine will not sleep, because a sleeping computer cannot ring.

## Running it

Requires Python 3.8+ with tkinter.

```
python3 app.py
```

For a release bundle use `python3 chime.pyz`. There is nothing to install.

## What gets saved

The list of timers, meaning each name and its full length, is stored so that your regular timers are waiting when you reopen the program. Running state is **not** saved: after a restart every timer is back to ready at its full length.

- macOS and Linux: `~/.config/chime/timers.json`
- Windows: `%APPDATA%\chime\timers.json`

An unreadable or hand-edited file with bad entries simply yields an empty or shortened list.

## Caveats

- Timers only count down while the program is open. Closing the window stops everything.
- The alert is the system beep plus a dialog; there is no custom sound and no volume setting.
- If several timers finish in the same quarter second you get one dialog per timer, one after the other.
- Time left is shown to the second; fractions are rounded.
- There is no repeat or interval mode, so a timer that should recur has to be started by hand.
- Names are cut off at 30 characters.

## Common questions

**Can I rename a timer?**
Not at present. Remove it and add it again.

**Can I run it in the background?**
Minimise the window and it keeps ticking. Closing it ends the timers.

**Why does the dialog steal focus?**
It is meant to be noticed. It appears over whichever window is active on most systems, though some window managers only flash the taskbar.

**What happens if I press Start on a timer that is already running?**
It pauses. The same control starts and stops.

## Housekeeping notes

The window can be resized, and the list grows with it. A long list scrolls by mouse wheel. Nothing in the program writes to disk except the one JSON file, and it only writes when a timer is added or removed or when you close the window.

## Wishlist

- Repeating timers with a configurable number of rounds.
- Choose a sound file.
- Rename in place.
- Keep timers alive across a restart using absolute end times.
- A compact always-on-top mode.

## License

MIT, see LICENSE.
