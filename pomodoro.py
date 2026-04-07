#!/usr/bin/env python3
"""pomodoro — a dead-simple pomodoro timer.

State lives in a single file: a timestamp (ISO 8601) that says when the
current pomodoro started. That is it. No daemon. No background process.
The file IS the state. This is the entire design.

The stub ships with one command: `pomodoro start`. Everything else
(`status`, `stop`, `log`, `stats`, ...) gets added by your Ralph loop as
it works through doc/tickets/.
"""

import os
import sys
from datetime import datetime, timezone

POMODORO_FILE = os.environ.get("POMODORO_FILE", os.path.expanduser("~/.pomodoro"))
DEFAULT_MINUTES = 25


def now() -> datetime:
    """Return 'now'. Override for tests via POMODORO_NOW env var (ISO 8601)."""
    override = os.environ.get("POMODORO_NOW")
    if override:
        return datetime.fromisoformat(override)
    return datetime.now(timezone.utc)


def cmd_start(args: list[str]) -> int:
    started = now().isoformat()
    with open(POMODORO_FILE, "w") as f:
        f.write(started)
    print(f"started ({DEFAULT_MINUTES} min)")
    return 0


COMMANDS = {
    "start": cmd_start,
}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in COMMANDS:
        print(f"usage: pomodoro [{' | '.join(COMMANDS)}]")
        return 2
    return COMMANDS[argv[1]](argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
