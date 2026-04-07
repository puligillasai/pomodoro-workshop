---
id: 002
status: todo
title: "pomodoro stop — cancel a running pomodoro"
---

## Acceptance

- `pomodoro stop` removes the `.pomodoro` file.
- Running `pomodoro stop` when nothing is running still exits 0 (idempotent — no error).

## What you must do

1. Add a `stop` command to `pomodoro.py`. Wire it into the `COMMANDS` dict.
2. Add tests in `test_pomodoro.py` for both cases above.
3. Run `python3 -m unittest test_pomodoro` and make sure ALL tests pass.

## Why

The smallest possible "mutate the state file" change. Once you can start and stop, you have a real timer.
