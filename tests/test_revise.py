from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.revise import refresh, schedule

DAY = date(2026, 12, 18)


class Revisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.record = self.root / "revisions.json"
        self.record.write_text("{}\n")
        self.page = self.root / "REVISION.md"
        directory = self.root / "0026-example"
        directory.mkdir()
        (directory / "solution.java").touch()

    def test_unsolved(self):
        with self.assertRaises(ValueError):
            refresh(self.root, DAY, 217)
        self.assertFalse(self.page.exists())
        self.assertEqual(self.record.read_text(), "{}\n")

    def test_intervals(self):
        for count, gap in enumerate([1, 3, 7, 14, 30, 60, 60]):
            days = [DAY + timedelta(days=i) for i in range(count+1)]
            self.assertEqual(schedule(days, [])[2], days[-1] + timedelta(days=gap))

    @patch("scripts.revise.subprocess.check_output")
    def test_automatic(self, git):
        path = "0026-example/solution.java"
        subject = "Time: 1 ms (99%), Space: 42 MB (18%) - LeetHub"
        log = (f"@1767294000 {subject}\n{path}\n@1767380400 edit\n{path}\n"
               f"@1767466800 {subject}\n{path}\n")
        git.side_effect = ["false", log]
        refresh(self.root, date(2026, 1, 7))
        self.assertIn("| 1 | 2026-01-04 | 2026-01-07 | Due today", self.page.read_text())

    @patch("scripts.revise.submissions", return_value={26: [DAY]})
    def test_daily_and_manual(self, history):
        for i, status in enumerate(["Upcoming", "Due today", "Overdue"]):
            today = DAY + timedelta(days=i)
            refresh(self.root, today)
            self.assertIn(status, self.page.read_text())
        refresh(self.root, today, 26)
        saved = self.record.read_bytes(), self.page.read_bytes()
        refresh(self.root, today, 26)
        history.return_value[26].append(today)
        refresh(self.root, today)
        self.assertEqual(saved, (self.record.read_bytes(), self.page.read_bytes()))
        self.assertIn("| 1 | 2026-12-20 | 2026-12-23", self.page.read_text())

    def test_unavailable_history(self):
        self.assertEqual(schedule([], []), (0, None, None))
        with patch("scripts.revise.subprocess.check_output", return_value="true"):
            with self.assertRaises(ValueError):
                refresh(self.root, DAY)
