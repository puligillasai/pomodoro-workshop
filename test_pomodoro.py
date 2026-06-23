#!/usr/bin/env python3
"""Tests for pomodoro.py — runs with stdlib unittest only.

    python3 -m unittest test_pomodoro -v

There is exactly ONE test in this file when you clone the repo. The Ralph
loop is going to add more — one per ticket — as it works through doc/tickets/.

Tests are deterministic because pomodoro.now() reads POMODORO_NOW from the
environment, and POMODORO_FILE points at a temp file set per-test. No
time-mocking libraries, no fixtures, no magic.

The PomodoroTestBase class below sets all this up. New tests should subclass
it. The test that's already written is a worked example of the pattern.
"""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone

import pomodoro


def iso(minutes_from_now: int = 0) -> str:
    """Return an ISO 8601 timestamp for `minutes_from_now` minutes from the test clock."""
    base = datetime(2026, 4, 8, 13, 0, 0, tzinfo=timezone.utc)
    return (base + timedelta(minutes=minutes_from_now)).isoformat()


class PomodoroTestBase(unittest.TestCase):
    """Base class for pomodoro tests. Use this for every new test you add.

    setUp gives each test:
    - a fresh temp file as POMODORO_FILE (so tests don't pollute each other)
    - a fresh temp file as POMODORO_LOG
    - POMODORO_NOW set to a known timestamp (so time math is deterministic)
    - run_cmd(...) helper that returns (exit_code, stdout)
    """

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        os.unlink(self.tmp.name)  # We want it to NOT exist by default.
        os.environ["POMODORO_FILE"] = self.tmp.name
        os.environ["POMODORO_NOW"] = iso(0)
        pomodoro.POMODORO_FILE = self.tmp.name

        # Also set up a temp log file
        self.log_tmp = tempfile.NamedTemporaryFile(delete=False)
        self.log_tmp.close()
        os.unlink(self.log_tmp.name)
        os.environ["POMODORO_LOG"] = self.log_tmp.name
        pomodoro.POMODORO_LOG = self.log_tmp.name

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)
        if os.path.exists(self.log_tmp.name):
            os.unlink(self.log_tmp.name)
        os.environ.pop("POMODORO_NOW", None)
        os.environ.pop("POMODORO_FILE", None)
        os.environ.pop("POMODORO_LOG", None)

    def run_cmd(self, *args) -> tuple[int, str]:
        """Run pomodoro.main with the given args and return (exit_code, stdout)."""
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = pomodoro.main(["pomodoro"] + list(args))
        return rc, buf.getvalue()


# ---------- The one and only seed test ------------------------------------------------


class TestSeed(PomodoroTestBase):
    """The one passing test in the stub. Worked example of the test pattern."""

    def test_start_writes_iso_timestamp(self):
        rc, out = self.run_cmd("start")
        self.assertEqual(rc, 0)
        self.assertIn("started", out)
        self.assertTrue(os.path.exists(self.tmp.name))
        with open(self.tmp.name) as f:
            content = f.read().strip()
        # New format is JSON with "started" and "minutes"
        import json
        data = json.loads(content)
        self.assertEqual(data["started"], iso(0))
        self.assertEqual(data["minutes"], 25)


# ---------- status command tests ----------------------------------------------------------


class TestStatusNoFile(PomodoroTestBase):
    """status with no pomodoro file prints 'no pomodoro running' and exits non-zero."""

    def test_status_no_file(self):
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 1)
        self.assertEqual(out.strip(), "no pomodoro running")


class TestStatusExpired(PomodoroTestBase):
    """status when pomodoro has expired prints 'done'."""

    def test_status_expired(self):
        # Write a start time 30 minutes ago (past the 25 min default)
        with open(self.tmp.name, "w") as f:
            f.write(iso(-30))
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "done")


class TestStatusRunning(PomodoroTestBase):
    """status when pomodoro is running prints remaining time."""

    def test_status_running(self):
        # Write a start time 5 minutes ago
        with open(self.tmp.name, "w") as f:
            f.write(iso(-5))
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        # 25 - 5 = 20 minutes left = 20m 0s
        self.assertEqual(out.strip(), "20m 0s left")

    def test_status_running_with_seconds(self):
        # Write a start time 5 minutes 30 seconds ago
        base = datetime(2026, 4, 8, 13, 0, 0, tzinfo=timezone.utc)
        started = (base - timedelta(minutes=5, seconds=30)).isoformat()
        with open(self.tmp.name, "w") as f:
            f.write(started)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        # 25 min - 5:30 = 19:30 left = 19m 30s
        self.assertEqual(out.strip(), "19m 30s left")


# ---------- stop command tests ------------------------------------------------------------


class TestStopRemovesFile(PomodoroTestBase):
    """stop removes the pomodoro file."""

    def test_stop_removes_file(self):
        # First start a pomodoro
        rc, out = self.run_cmd("start")
        self.assertEqual(rc, 0)
        self.assertTrue(os.path.exists(self.tmp.name))

        # Now stop it
        rc, out = self.run_cmd("stop")
        self.assertEqual(rc, 0)
        self.assertFalse(os.path.exists(self.tmp.name))
        self.assertEqual(out.strip(), "")  # No output expected


class TestStopIdempotent(PomodoroTestBase):
    """stop when nothing is running exits 0 (idempotent)."""

    def test_stop_idempotent(self):
        # No pomodoro file exists
        self.assertFalse(os.path.exists(self.tmp.name))

        # stop should still succeed
        rc, out = self.run_cmd("stop")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "")  # No output expected
        self.assertFalse(os.path.exists(self.tmp.name))


# ---------- custom duration tests -----------------------------------------------------------


class TestStartCustomDuration(PomodoroTestBase):
    """start --minutes N writes JSON with custom minutes."""

    def test_start_custom_duration(self):
        rc, out = self.run_cmd("start", "--minutes", "50")
        self.assertEqual(rc, 0)
        self.assertIn("started (50 min)", out)
        self.assertTrue(os.path.exists(self.tmp.name))
        with open(self.tmp.name) as f:
            content = f.read().strip()
        import json
        data = json.loads(content)
        self.assertEqual(data["started"], iso(0))
        self.assertEqual(data["minutes"], 50)

    def test_start_default_duration(self):
        rc, out = self.run_cmd("start")
        self.assertEqual(rc, 0)
        self.assertIn("started (25 min)", out)
        with open(self.tmp.name) as f:
            content = f.read().strip()
        import json
        data = json.loads(content)
        self.assertEqual(data["started"], iso(0))
        self.assertEqual(data["minutes"], 25)


class TestStatusCustomDuration(PomodoroTestBase):
    """status respects custom duration from JSON state."""

    def test_status_custom_duration(self):
        # Write a 50-minute pomodoro started 10 minutes ago
        state = {"started": iso(-10), "minutes": 50}
        with open(self.tmp.name, "w") as f:
            json.dump(state, f)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        # 50 - 10 = 40 minutes left
        self.assertEqual(out.strip(), "40m 0s left")

    def test_status_custom_duration_expired(self):
        # Write a 50-minute pomodoro started 60 minutes ago (expired)
        state = {"started": iso(-60), "minutes": 50}
        with open(self.tmp.name, "w") as f:
            json.dump(state, f)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "done")


# ---------- backward compatibility tests ----------------------------------------------------


class TestLegacyFormat(PomodoroTestBase):
    """Old plain-timestamp state files still work (default 25 min)."""

    def test_legacy_format_status(self):
        # Write legacy plain timestamp (10 minutes ago)
        with open(self.tmp.name, "w") as f:
            f.write(iso(-10))
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        # Should default to 25 minutes: 25 - 10 = 15 left
        self.assertEqual(out.strip(), "15m 0s left")

    def test_legacy_format_expired(self):
        # Write legacy plain timestamp (30 minutes ago, past 25 default)
        with open(self.tmp.name, "w") as f:
            f.write(iso(-30))
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "done")


# ---------- label tests ----------------------------------------------------------------


class TestStartWithLabel(PomodoroTestBase):
    """start with a label stores it in the state file."""

    def test_start_with_label(self):
        rc, out = self.run_cmd("start", "deep work on the report")
        self.assertEqual(rc, 0)
        self.assertIn("started (25 min): deep work on the report", out)
        with open(self.tmp.name) as f:
            content = f.read().strip()
        data = json.loads(content)
        self.assertEqual(data["started"], iso(0))
        self.assertEqual(data["minutes"], 25)
        self.assertEqual(data["label"], "deep work on the report")

    def test_start_with_label_and_minutes(self):
        rc, out = self.run_cmd("start", "--minutes", "50", "code review")
        self.assertEqual(rc, 0)
        self.assertIn("started (50 min): code review", out)
        with open(self.tmp.name) as f:
            content = f.read().strip()
        data = json.loads(content)
        self.assertEqual(data["started"], iso(0))
        self.assertEqual(data["minutes"], 50)
        self.assertEqual(data["label"], "code review")

    def test_start_without_label(self):
        rc, out = self.run_cmd("start")
        self.assertEqual(rc, 0)
        self.assertIn("started (25 min)", out)
        self.assertNotIn(":", out)  # No label means no colon
        with open(self.tmp.name) as f:
            content = f.read().strip()
        data = json.loads(content)
        self.assertEqual(data["label"], "")


class TestStatusShowsLabel(PomodoroTestBase):
    """status displays the label when present."""

    def test_status_shows_label(self):
        state = {"started": iso(-5), "minutes": 25, "label": "deep work"}
        with open(self.tmp.name, "w") as f:
            json.dump(state, f)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "20m 0s left: deep work")

    def test_status_no_label(self):
        state = {"started": iso(-5), "minutes": 25, "label": ""}
        with open(self.tmp.name, "w") as f:
            json.dump(state, f)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "20m 0s left")

    def test_status_legacy_no_label_field(self):
        # Legacy JSON without label field
        state = {"started": iso(-5), "minutes": 25}
        with open(self.tmp.name, "w") as f:
            json.dump(state, f)
        rc, out = self.run_cmd("status")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "20m 0s left")


# ---------- completion log tests -----------------------------------------------------------


class TestStopWritesLogEntry(PomodoroTestBase):
    """stop appends a JSONL entry to the log file."""

    def test_stop_writes_log_entry(self):
        # Start a pomodoro
        self.run_cmd("start", "test label")
        # Stop it
        self.run_cmd("stop")
        # Check log file
        self.assertTrue(os.path.exists(self.log_tmp.name))
        with open(self.log_tmp.name) as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 1)
        entry = json.loads(lines[0])
        self.assertEqual(entry["started"], iso(0))
        self.assertEqual(entry["label"], "test label")
        self.assertEqual(entry["minutes"], 25)

    def test_stop_writes_log_entry_with_custom_minutes(self):
        self.run_cmd("start", "--minutes", "50", "custom duration")
        self.run_cmd("stop")
        with open(self.log_tmp.name) as f:
            entry = json.loads(f.readline())
        self.assertEqual(entry["minutes"], 50)
        self.assertEqual(entry["label"], "custom duration")


class TestStopNoPomodoroNoLogEntry(PomodoroTestBase):
    """stop when nothing is running does NOT write a log entry."""

    def test_stop_no_pomodoro_no_log(self):
        # No pomodoro running
        self.run_cmd("stop")
        # Log file should not exist or be empty
        self.assertFalse(os.path.exists(self.log_tmp.name))


class TestLogPathOverridable(PomodoroTestBase):
    """Log path is overridable via POMODORO_LOG."""

    def test_log_path_overridable(self):
        # Use a different log path
        other_log = tempfile.NamedTemporaryFile(delete=False)
        other_log.close()
        os.unlink(other_log.name)
        try:
            os.environ["POMODORO_LOG"] = other_log.name
            pomodoro.POMODORO_LOG = other_log.name
            self.run_cmd("start", "test")
            self.run_cmd("stop")
            # Check the custom log file was written
            self.assertTrue(os.path.exists(other_log.name))
            with open(other_log.name) as f:
                entry = json.loads(f.readline())
            self.assertEqual(entry["label"], "test")
        finally:
            if os.path.exists(other_log.name):
                os.unlink(other_log.name)


# ---------- log command tests ------------------------------------------------------------


class TestLogEmpty(PomodoroTestBase):
    """log with no log file prints nothing and exits 0."""

    def test_log_empty(self):
        rc, out = self.run_cmd("log")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "")


class TestLogShowsEntries(PomodoroTestBase):
    """log prints entries with label and date."""

    def test_log_shows_entries(self):
        self.run_cmd("start", "first task")
        self.run_cmd("stop")
        self.run_cmd("start", "second task")
        self.run_cmd("stop")
        rc, out = self.run_cmd("log")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 2)
        # Each line should have the timestamp and label
        self.assertIn("first task", lines[0])
        self.assertIn("second task", lines[1])
        # Should show minutes
        self.assertIn("25m", lines[0])
        self.assertIn("25m", lines[1])


class TestLogLimitsToTen(PomodoroTestBase):
    """log shows at most 10 most recent entries."""

    def test_log_limits_to_ten(self):
        # Create 12 entries
        for i in range(12):
            self.run_cmd("start", f"task {i}")
            self.run_cmd("stop")
        rc, out = self.run_cmd("log")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 10)
        # Should show the last 10 (task 2 through task 11)
        self.assertIn("task 2", lines[0])
        self.assertIn("task 11", lines[-1])


# ---------- log --today tests ------------------------------------------------------------


class TestLogToday(PomodoroTestBase):
    """log --today filters to entries started today."""

    def test_log_today_filters(self):
        # Today is 2026-04-08 (from iso(0))
        # Create an entry for "today" (started 0 minutes ago = 2026-04-08T13:00:00)
        self.run_cmd("start", "today task")
        self.run_cmd("stop")

        # Create an entry for "yesterday" by manipulating the log directly
        # We need to write an entry with yesterday's date
        yesterday = iso(-24 * 60)  # 24 hours ago
        with open(self.log_tmp.name, "a") as f:
            f.write(json.dumps({"started": yesterday, "label": "yesterday task", "minutes": 25}) + "\n")

        # log --today should only show today's entry
        rc, out = self.run_cmd("log", "--today")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 1)
        self.assertIn("today task", lines[0])
        self.assertNotIn("yesterday task", out)


class TestLogTodayEmpty(PomodoroTestBase):
    """log --today with no today entries prints nothing."""

    def test_log_today_empty(self):
        # Only yesterday's entry
        yesterday = iso(-24 * 60)
        with open(self.log_tmp.name, "a") as f:
            f.write(json.dumps({"started": yesterday, "label": "yesterday task", "minutes": 25}) + "\n")

        rc, out = self.run_cmd("log", "--today")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "")


# ---------- log --tag tests ------------------------------------------------------------


class TestLogTag(PomodoroTestBase):
    """log --tag filters by #tag in label."""

    def test_log_tag_filters(self):
        # Create entries with different tags
        self.run_cmd("start", "task #work")
        self.run_cmd("stop")
        self.run_cmd("start", "task #personal")
        self.run_cmd("stop")
        self.run_cmd("start", "task #work #urgent")
        self.run_cmd("stop")

        # Filter by #work
        rc, out = self.run_cmd("log", "--tag", "work")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 2)
        self.assertIn("#work", lines[0])
        self.assertIn("#work", lines[1])
        self.assertNotIn("#personal", out)

    def test_log_tag_case_insensitive(self):
        self.run_cmd("start", "task #WORK")
        self.run_cmd("stop")
        self.run_cmd("start", "task #Work")
        self.run_cmd("stop")
        self.run_cmd("start", "task #work")
        self.run_cmd("stop")

        rc, out = self.run_cmd("log", "--tag", "work")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 3)

    def test_log_tag_no_match(self):
        self.run_cmd("start", "task #work")
        self.run_cmd("stop")

        rc, out = self.run_cmd("log", "--tag", "personal")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "")

    def test_log_tag_with_today(self):
        # Today entry with #work
        self.run_cmd("start", "today #work")
        self.run_cmd("stop")
        # Yesterday entry with #work
        yesterday = iso(-24 * 60)
        with open(self.log_tmp.name, "a") as f:
            f.write(json.dumps({"started": yesterday, "label": "yesterday #work", "minutes": 25}) + "\n")

        # Both filters together
        rc, out = self.run_cmd("log", "--today", "--tag", "work")
        self.assertEqual(rc, 0)
        lines = out.strip().split("\n")
        self.assertEqual(len(lines), 1)
        self.assertIn("today #work", lines[0])


import json

if __name__ == "__main__":
    unittest.main()
