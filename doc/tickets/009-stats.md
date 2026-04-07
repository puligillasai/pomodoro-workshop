---
id: 009
status: todo
title: "pomodoro stats — session count and total minutes"
---

## Acceptance

- `pomodoro stats` reads the log file and prints:
  - Total session count
  - Total minutes across all sessions
- Format should be human-readable (not JSON).
- Empty log → prints zeros, exits 0.

## What you must do

1. Add a `stats` command.
2. Add tests covering: count + total for several entries, empty log handled.
3. All previous tests must still pass.

## Why

The point of the log is the stats. This is the payoff ticket.
