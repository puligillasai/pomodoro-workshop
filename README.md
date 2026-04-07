# pomodoro

A dead-simple pomodoro timer. State lives in a single file (`~/.pomodoro`)
containing an ISO 8601 timestamp — no daemon, no background process.

The stub ships with one command (`pomodoro start`) and one passing test.
Everything else lives as a `status: todo` ticket in `doc/tickets/`.

## Use

    python3 pomodoro.py start

## Tests

    python3 -m unittest test_pomodoro

Tests are deterministic via two env vars (`POMODORO_FILE`, `POMODORO_NOW`)
— no time-mocking libraries.

## Requirements

Python 3.11+. Standard library only.

## License

MIT.
