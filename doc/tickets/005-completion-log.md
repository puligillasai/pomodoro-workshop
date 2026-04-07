---
id: 005
status: todo
title: "completed pomodoros append to a JSONL log"
---

## Acceptance

- When `pomodoro stop` is called and a pomodoro was running, append a JSONL entry to a log file.
- Log path defaults to `~/.pomodoro-log`, overridable via `POMODORO_LOG` env var.
- Each entry is a single JSON object with at least: `started` (ISO 8601), `label` (string, may be empty), `minutes` (int).
- Stopping when no pomodoro is running does NOT write a log entry.

## What you must do

1. Update `pomodoro stop` to append to the log file when a session was running.
2. Use `POMODORO_LOG` env var so tests can isolate the log path (same pattern as `POMODORO_FILE`).
3. Add tests covering: log entry written on stop, no log entry when nothing was running, log path overridable.
4. All previous tests must still pass.

## Why

A pomodoro without history is just a timer. A pomodoro with history is a productivity record.
