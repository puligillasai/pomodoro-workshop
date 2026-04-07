---
id: 010
status: todo
title: "pomodoro break — a 5-minute pomodoro"
---

## Acceptance

- `pomodoro break` starts a 5-minute pomodoro labelled `"break"`.
- Equivalent to `pomodoro start --minutes 5 "break"` but shorter to type.

## What you must do

1. Add a `break` command (a thin alias over `start`).
2. Add a test asserting it starts a 5-minute pomodoro with the right label.
3. All previous tests must still pass.

## Why

One keystroke less to start a break. Tiny ticket, high daily value. Also demonstrates that new commands can be thin aliases over existing ones.
