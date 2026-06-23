#!/usr/bin/env python3
"""pomodoro — a dead-simple pomodoro timer.

State lives in a single file: JSON with {"started": "...", "minutes": N, "label": "..."}.
No daemon. No background process. The file IS the state.

The stub ships with one command: `pomodoro start`. Everything else
(`status`, `stop`, `log`, `stats`, ...) gets added by your Ralph loop as
it works through doc/tickets/.
"""

import json
import os
import sys
from datetime import datetime, timezone

POMODORO_FILE = os.environ.get("POMODORO_FILE", os.path.expanduser("~/.pomodoro"))
POMODORO_LOG = os.environ.get("POMODORO_LOG", os.path.expanduser("~/.pomodoro-log"))
DEFAULT_MINUTES = 25
DEFAULT_SECONDS = DEFAULT_MINUTES * 60


def now() -> datetime:
    """Return 'now'. Override for tests via POMODORO_NOW env var (ISO 8601)."""
    override = os.environ.get("POMODORO_NOW")
    if override:
        return datetime.fromisoformat(override)
    return datetime.now(timezone.utc)


def read_state() -> dict:
    """Read pomodoro state file. Returns dict with 'started', 'minutes', 'label' keys.
    Handles both new JSON format and legacy plain timestamp format."""
    if not os.path.exists(POMODORO_FILE):
        return {}
    with open(POMODORO_FILE) as f:
        content = f.read().strip()
    if not content:
        return {}
    try:
        # Try JSON format first
        data = json.loads(content)
        if "started" in data:
            return data
    except json.JSONDecodeError:
        pass
    # Legacy format: plain ISO timestamp
    return {"started": content, "minutes": DEFAULT_MINUTES, "label": ""}


def write_state(started: str, minutes: int, label: str = "") -> None:
    """Write pomodoro state file as JSON."""
    with open(POMODORO_FILE, "w") as f:
        json.dump({"started": started, "minutes": minutes, "label": label}, f)


def parse_minutes(args: list[str]) -> int:
    """Parse --minutes N from args. Returns DEFAULT_MINUTES if not provided."""
    for i, arg in enumerate(args):
        if arg == "--minutes" and i + 1 < len(args):
            try:
                return int(args[i + 1])
            except ValueError:
                pass
    return DEFAULT_MINUTES


def parse_label(args: list[str]) -> tuple[int, str]:
    """Parse args for --minutes and optional label. Returns (minutes, label)."""
    minutes = DEFAULT_MINUTES
    label = ""
    i = 0
    while i < len(args):
        if args[i] == "--minutes" and i + 1 < len(args):
            try:
                minutes = int(args[i + 1])
                i += 2
                continue
            except ValueError:
                pass
        elif not args[i].startswith("-"):
            # This is the label (first non-flag arg)
            label = " ".join(args[i:])
            break
        i += 1
    return minutes, label


def cmd_start(args: list[str]) -> int:
    minutes, label = parse_label(args)
    started = now().isoformat()
    write_state(started, minutes, label)
    if label:
        print(f"started ({minutes} min): {label}")
    else:
        print(f"started ({minutes} min)")
    return 0


def cmd_status(args: list[str]) -> int:
    state = read_state()
    if not state:
        print("no pomodoro running")
        return 1
    started = datetime.fromisoformat(state["started"])
    minutes = state.get("minutes", DEFAULT_MINUTES)
    label = state.get("label", "")
    total_seconds = minutes * 60
    elapsed = (now() - started).total_seconds()
    if elapsed >= total_seconds:
        print("done")
        return 0
    remaining = int(total_seconds - elapsed)
    m = remaining // 60
    s = remaining % 60
    if label:
        print(f"{m}m {s}s left: {label}")
    else:
        print(f"{m}m {s}s left")
    return 0


def cmd_stop(args: list[str]) -> int:
    state = read_state()
    if not state:
        # Nothing was running - no log entry
        if os.path.exists(POMODORO_FILE):
            os.unlink(POMODORO_FILE)
        return 0

    # Append to log file
    log_entry = {
        "started": state["started"],
        "label": state.get("label", ""),
        "minutes": state.get("minutes", DEFAULT_MINUTES),
    }
    with open(POMODORO_LOG, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

    # Remove the state file
    os.unlink(POMODORO_FILE)
    return 0


def cmd_log(args: list[str]) -> int:
    """Show recent log entries (up to 10)."""
    # Parse --today flag
    show_today = "--today" in args

    # Parse --tag flag
    tag_filter = None
    for i, arg in enumerate(args):
        if arg == "--tag" and i + 1 < len(args):
            tag_filter = args[i + 1].lower()
            break

    if not os.path.exists(POMODORO_LOG):
        return 0

    entries = []
    with open(POMODORO_LOG) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    # Filter by today if --today flag is set
    if show_today:
        today = now().date()
        filtered = []
        for entry in entries:
            started_str = entry.get("started", "")
            try:
                started_dt = datetime.fromisoformat(started_str)
                if started_dt.date() == today:
                    filtered.append(entry)
            except ValueError:
                pass
        entries = filtered

    # Filter by tag if --tag flag is set
    if tag_filter is not None:
        filtered = []
        for entry in entries:
            label = entry.get("label", "")
            # Extract tags: whitespace-separated tokens starting with #
            tags = [token[1:].lower() for token in label.split() if token.startswith("#")]
            if tag_filter in tags:
                filtered.append(entry)
        entries = filtered

    # Show most recent 10 entries
    for entry in entries[-10:]:
        started = entry.get("started", "")
        label = entry.get("label", "")
        minutes = entry.get("minutes", DEFAULT_MINUTES)
        # Format: "2026-04-08T13:00:00+00:00 25m: label"
        if label:
            print(f"{started} {minutes}m: {label}")
        else:
            print(f"{started} {minutes}m")

    return 0


def cmd_stats(args: list[str]) -> int:
    """Show session count and total minutes from log."""
    if not os.path.exists(POMODORO_LOG):
        print("sessions: 0")
        print("total minutes: 0")
        return 0

    count = 0
    total_minutes = 0
    with open(POMODORO_LOG) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entry = json.loads(line)
                    count += 1
                    total_minutes += entry.get("minutes", DEFAULT_MINUTES)
                except json.JSONDecodeError:
                    pass

    print(f"sessions: {count}")
    print(f"total minutes: {total_minutes}")
    return 0


COMMANDS = {
    "start": cmd_start,
    "status": cmd_status,
    "stop": cmd_stop,
    "log": cmd_log,
    "stats": cmd_stats,
}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in COMMANDS:
        print(f"usage: pomodoro [{' | '.join(COMMANDS)}]")
        return 2
    return COMMANDS[argv[1]](argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
