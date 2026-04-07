---
id: 007
status: todo
title: "pomodoro log --today filters to entries started today"
---

## Acceptance

- `pomodoro log --today` only shows entries whose `started` date is today (UTC).
- "Today" is determined using `pomodoro.now()` (which honours the test clock via POMODORO_NOW).
- Yesterday's and earlier entries are excluded.

## What you must do

1. Add a `--today` flag to `pomodoro log`.
2. Add tests with at least one yesterday entry and one today entry — assert only today's appears.
3. All previous tests must still pass.

## Why

First filter. Also proves `pomodoro.now()` is the right hook for date logic — never use `datetime.now()` directly.
