import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote

from scripts.generate_dashboard import discover, generate


class Dashboard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def problem(self, name="001-test", file="test.java"):
        directory = self.root / name
        directory.mkdir(exist_ok=True)
        (directory / file).touch()
        return directory

    def tags(self, *names):
        body = "".join(f"## {name}\n| [001-test](url) |\n" for name in names)
        (self.root / "README.md").write_text(
            "<!---LeetCode Topics Start-->\n" + body + "<!---LeetCode Topics End-->")

    def render(self):
        generate(self.root)
        return (self.root / "DASHBOARD.md").read_text()

    def test_empty(self):
        self.assertIn("0 unique", self.render())
        self.assertTrue((self.root / "difficulty/Hard.md").exists())

    def test_single_and_links(self):
        (self.root / "REVISION.md").touch()  # Generated separately by revise.py
        directory = self.problem(file="a #1.java")
        (directory / "README.md").write_text(
            '<h2><a href="https://leetcode.com/problems/test">1. A | B</a></h2><h3>Easy</h3>')
        page = self.render()
        self.assertIn("a%20%231.java", page)
        self.assertIn("[Open](https://leetcode.com/problems/test)", page)
        self.assertIn("Easy.md) | 1 | 100.0%", page)
        for path in self.root.rglob("*.md"):
            for link in re.findall(r'\]\((?!https:)([^)]+)\)', path.read_text()):
                self.assertTrue((path.parent / unquote(link)).exists(), link)

    def test_order_and_counts(self):
        self.problem("10-ten")
        self.problem("2-two")
        (self.root / "stats.json").write_text(json.dumps({"leetcode": {
            "solved": 9, "shas": {"2-two": {"difficulty": "hard"}}}}))
        page = self.render()
        self.assertLess(page.index("| 2 | ["), page.index("| 10 | ["))
        self.assertIn("Hard.md) | 1 | 50.0%", page)

    def test_duplicate_and_languages(self):
        self.problem()
        self.problem("1-copy", "test.py")
        self.problem(file="other.java")
        page = self.render()
        self.assertIn("1 unique", page)
        self.assertIn("Java **1** · Python **1**", page)
        self.assertEqual(page.count("| 1 | ["), 1)

    def test_topics_collision_and_cleanup(self):
        self.problem()
        self.tags("A/B", "A B", "A/B", "../README")
        self.render()
        self.assertEqual(len(list((self.root / "topics").glob("*.md"))), 4)
        self.tags("Array")
        self.render()
        self.assertEqual(len(list((self.root / "topics").glob("*.md"))), 2)

    def test_missing(self):
        self.problem()
        self.assertIn("| Unknown | Unknown | [Java](001-test/test.java) | Unknown |", self.render())

    def test_malformed(self):
        self.problem()
        for value in ("{", "[]", '{"leetcode":{"shas":null}}'):
            (self.root / "stats.json").write_text(value)
            self.assertEqual(discover(self.root)[0].level, "Unknown")

    def test_preservation_and_repeatability(self):
        directory = self.problem()
        (directory / "README.md").write_text("description")
        self.tags("Array", "Two Pointers")
        (self.root / "stats.json").write_text("{}")

        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        inputs = snapshot()
        self.render()
        first = snapshot()
        self.render()
        self.assertEqual(first, snapshot())
        for path, data in inputs.items():
            self.assertEqual(path.read_bytes(), data)
        for name in ("Array", "Two-Pointers"):
            self.assertIn("../001-test/", (self.root / f"topics/{name}.md").read_text())

    def test_symlink(self):
        (self.root / "topics").symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.render()
