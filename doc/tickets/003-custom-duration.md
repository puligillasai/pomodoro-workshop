---
id: 003
status: todo
title: "pomodoro start --minutes N for custom duration"
---

## Acceptance

- `pomodoro start --minutes 50` starts a 50-minute pomodoro.
- `pomodoro status` while that is running computes remaining time based on 50, not 25.
- `pomodoro start` with no flags still defaults to 25 minutes (no regression).
- The startup message includes the chosen duration.

## What you must do

1. Update `pomodoro start` to accept `--minutes N`.
2. The state file probably needs to become JSON now (e.g. `{"started": "...", "minutes": 50}`) — your call.
3. Update `pomodoro status` so it respects the custom duration.
4. Add tests for: custom duration starts, custom duration shows correct remaining, default 25 still works.
5. All previous tests must still pass.

## Why

The first time the file format needs to carry more than a timestamp. Migration time.
