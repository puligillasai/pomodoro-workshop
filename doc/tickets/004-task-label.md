---
id: 004
status: todo
title: "pomodoro start \"deep work\" stores a label"
---

## Acceptance

- `pomodoro start "deep work on the report"` records the label in the state file.
- `pomodoro status` prints the label as part of its output.
- Labels with spaces work correctly.
- `pomodoro start` with no label still works (label is empty/absent).

## What you must do

1. Update `pomodoro start` to accept an optional positional label.
2. Update `pomodoro status` to display the label when present.
3. Add tests covering label storage, display, and the no-label case.
4. All previous tests must still pass.

## Why

A pomodoro without a label is anonymous. You forget why you started it. The label is what makes this tool useful an hour later.
