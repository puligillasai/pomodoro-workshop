---
id: 006
status: todo
title: "pomodoro log — show recent entries"
---

## Acceptance

- `pomodoro log` reads the log file and prints entries in human-readable form.
- Each printed line includes the label and (some representation of) the date.
- Shows at least the most recent 10 entries.
- Works with an empty or missing log file (prints nothing, exits 0).

## What you must do

1. Add a `log` command.
2. Add tests covering: prints existing entries, handles missing log file, includes the label in output.
3. All previous tests must still pass.

## Why

Can't have a log you can't read. This is the read-side of ticket 005.
