---
id: 011
status: todo
title: "pomodoro streak — consecutive days with at least one pomodoro"
---

## Acceptance

- `pomodoro streak` reads the log and prints the current streak: the count of consecutive days, ending today, on which at least one pomodoro was completed.
- If today has no sessions yet but yesterday did, the streak is still live — print the count through yesterday.
- If there's a gap, print 0.

## What you must do

1. Add a `streak` command.
2. Add tests covering: streak with consecutive days, broken streak (gap), empty log.
3. All previous tests must still pass.

## Why

Stretch ticket. By this point the loop's example pool should give it enough pattern to do this well — watch how much faster it goes than ticket 002 did.
