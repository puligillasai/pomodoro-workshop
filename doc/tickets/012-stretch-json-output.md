---
id: 012
status: todo
title: "pomodoro status --json for shell prompt scripting"
---

## Acceptance

- `pomodoro status --json` prints a single JSON object on one line.
- Fields include at least: `running` (bool), `remaining_seconds` (int, 0 if not running), `label` (string, empty if none).
- Exit code 0 in all cases, so shell prompts can rely on it.

## What you must do

1. Add a `--json` flag to `pomodoro status`.
2. Add tests covering: running pomodoro JSON, no pomodoro JSON, label included.
3. All previous tests must still pass.

## Why

Stretch ticket. This is how you wire pomodoro into your terminal prompt. Demonstrates "output format as a flag", a common refactor pattern.
