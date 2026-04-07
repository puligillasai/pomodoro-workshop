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

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)
        os.environ.pop("POMODORO_NOW", None)
        os.environ.pop("POMODORO_FILE", None)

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
        # Must be parseable as ISO 8601 and equal to POMODORO_NOW
        parsed = datetime.fromisoformat(content)
        self.assertEqual(parsed, datetime.fromisoformat(iso(0)))


if __name__ == "__main__":
    unittest.main()
