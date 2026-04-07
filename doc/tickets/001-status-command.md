---
id: 001
status: todo
title: "pomodoro status — show how long is left"
---

## Acceptance

- `pomodoro status` reads the `.pomodoro` file and prints how many minutes/seconds are left in the current pomodoro (default 25 minutes).
- If the file does not exist, prints `no pomodoro running` and exits non-zero.
- If the pomodoro has expired, prints `done`.

## What you must do

1. Implement the `status` command in `pomodoro.py`.
2. Add tests to `test_pomodoro.py` covering the three cases above. Subclass `PomodoroTestBase`. Follow the pattern of `TestSeed.test_start_writes_iso_timestamp`.
3. Run `python3 -m unittest test_pomodoro` and make sure ALL tests pass — your new ones AND the existing ones.

## Why this is the first ticket

It's the smallest possible useful read. After this, the tool actually does something for the user. Everything else extends this.

## Hints

- Use `pomodoro.now()` for the "current time" — it honours `POMODORO_NOW` so your tests can be deterministic.
- The tests in this codebase override `POMODORO_NOW` and `POMODORO_FILE` per test — use the same pattern.
