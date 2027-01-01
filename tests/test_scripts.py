"""Tests for the scripts, in throw-away folders. Run: python3 -m unittest discover tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = "new-branch/scripts/new_branch.py"
MEASURE = "performance-report/scripts/measure.py"
PERF = "performance-report/scripts/performance_report.py"
CHANGE = "change-report/scripts/change_report.py"
BUILD = "test-app/scripts/check_build.py"
SHOTS = "test-app/scripts/compare_shots.py"
FAKE_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"  # has the shape of a key, and opens nothing


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)

    def run_script(self, script, *args, code=0, stdin=None):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "skills", script), *args], cwd=self.dir,
                           capture_output=True, text=True, input=stdin, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", *args],
                              cwd=self.dir, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def read(self, name):
        with open(os.path.join(self.dir, name), encoding="utf-8") as f:
            return f.read()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def repo(self):
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.write("src/a.py", "a = 1\n")
        self.write("package.json", '{"dependencies": {"left": "1.0.0"}}')
        self.commit("First")


class Branch(Case):
    def test_makes_marks_and_never_reuses_a_name(self):
        self.repo()
        self.run_script(BRANCH, "--check", code=1)
        self.run_script(BRANCH, "Faster start!")
        self.assertEqual(self.git("branch", "--show-current"), "enhance/faster-start")
        self.run_script(BRANCH, "--check")
        self.run_script(BRANCH, "Faster start!")
        self.assertEqual(self.git("branch", "--show-current"), "enhance/faster-start-2")

    def test_leaves_unfinished_work_alone(self):
        self.repo()
        self.write("src/a.py", "a = 2\n")
        self.assertIn("src/a.py", self.run_script(BRANCH, "x", code=3))
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.run_script(BRANCH, "x", "--carry")
        self.assertEqual(self.read("src/a.py"), "a = 2\n")

    def test_refuses_what_cannot_work(self):
        self.run_script(BRANCH, "x", code=2)
        self.git("init", "-q")
        self.run_script(BRANCH, "x", code=2)
        self.write("a", "a")
        self.commit("First")
        self.run_script(BRANCH, "x", "--from", "nope", code=2)

    def test_uses_a_branch_that_is_there(self):
        self.repo()
        self.run_script(BRANCH, "--here", code=1)
        self.git("switch", "-q", "-c", "mine")
        self.run_script(BRANCH, "--check", code=1)
        self.run_script(BRANCH, "--here")
        self.run_script(BRANCH, "--check")

    def test_hook_stops_edits_on_a_shared_branch_only(self):
        self.repo()
        edit = json.dumps({"tool_input": {"file_path": os.path.join(self.dir, "new/folder/b.py")}})
        self.assertIn("new-branch", self.run_script(BRANCH, "--hook", code=2, stdin=edit))
        self.git("switch", "-q", "-c", "mine")
        self.run_script(BRANCH, "--hook", stdin=edit)
        with tempfile.TemporaryDirectory() as other:
            self.run_script(BRANCH, "--hook", stdin=json.dumps({"tool_input": {"file_path": other + "/x"}}))
        self.run_script(BRANCH, "--hook", stdin="nonsense")


class Performance(Case):
    def values(self, name, before, after, *more):
        for side, v in (("before", before), ("after", after)):
            self.run_script(MEASURE, "p.json", "--metric", name, "--side", side, *more, "--values", *map(str, v))

    def test_verdicts(self):
        self.values("faster", [100, 102, 98], [50, 51, 49])
        self.values("slower", [50, 51, 49], [100, 102, 98])
        self.values("overlaps", [100, 140, 90], [95, 80, 120])
        self.values("tiny", [1000, 1001, 1002], [990, 991, 992])
        self.values("one run", [100], [50])
        self.values("frames", [40, 41, 42], [58, 59, 60], "--better", "higher", "--unit", "fps")
        self.values("size", [24.1], [24.3], "--exact", "--unit", "MB")
        out = self.run_script(PERF, "p.json", "--out", "r")
        for word, name in (("Better", "faster"), ("Worse", "slower"), ("No clear change", "overlaps"),
                           ("No clear change", "tiny"), ("Too few runs", "one run"), ("Better", "frames"), ("Worse", "size")):
            self.assertRegex(out, rf"{word}\s+{name}:")
        self.run_script(PERF, "p.json", "--out", "r", "--fail-on-worse", code=1)

    def test_limit(self):
        self.values("start", [900, 901, 902], [500, 501, 502], "--budget", "400")
        self.run_script(PERF, "p.json", "--fail-on-worse", code=1)
        self.assertIn("400 ms, missed", self.read("enhancement-reports/performance-report.md"))

    def test_text_cannot_break_the_page(self):
        self.values("<script>alert(1)</script> | x", [1, 2, 3], [4, 5, 6])
        self.run_script(PERF, "p.json", "--out", "r")
        self.assertNotIn("<script>alert", self.read("r/performance-report.html"))

    def test_measures_a_command(self):
        say = "print('took 1,234.5 ms')"
        self.run_script(MEASURE, "p.json", "--metric", "a", "--side", "before", "--runs", "3", "--read", "took ([0-9.,]+)", "--", sys.executable, "-c", say)
        self.run_script(MEASURE, "p.json", "--metric", "b", "--side", "before", "--runs", "2", "--", sys.executable, "-c", "pass")
        m = json.loads(self.read("p.json"))["metrics"]
        self.assertEqual(m[0]["before"], [1234.5] * 3)
        self.assertEqual(len(m[1]["before"]), 2)

    def test_a_failed_command_saves_nothing(self):
        self.run_script(MEASURE, "p.json", "--metric", "a", "--side", "before", "--", sys.executable, "-c", "raise SystemExit(3)", code=1)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "p.json")))


class Change(Case):
    def test_report(self):
        self.repo()
        self.run_script(CHANGE, code=1)
        self.run_script(BRANCH, "work")
        self.write("src/a.py", f"a = 2\nkey = '{FAKE_KEY}'\n")
        self.write("package.json", '{"dependencies": {"left": "2.0.0", "right": "1.0.0"}}')
        self.commit("Start faster\n\nLoads less. Ask me@example.com.\n\nCo-Authored-By: Somebody <somebody@example.com>")
        self.write("src/a.py", "a = 3\n")  # the key is gone again, but not from the history
        self.commit("Tidy up")
        self.write("loose.txt", "x")
        self.run_script(CHANGE, "--draft-notes", "enhancement-reports/notes.json")
        self.run_script(CHANGE, "--draft-notes", "enhancement-reports/notes.json", code=1)
        notes = json.loads(self.read("enhancement-reports/notes.json"))
        next(iter(notes["commits"].values()))["why"] = "Because of | <b>this</b>"
        notes["not_tested"] = ["Older phones"]
        self.write("enhancement-reports/notes.json", json.dumps(notes))
        out = self.run_script(CHANGE, "--notes", "enhancement-reports/notes.json")
        self.assertIn("STOP: Possible secrets (1)", out)
        for kind in ("md", "html"):
            text = self.read(f"enhancement-reports/change-report.{kind}")
            self.assertNotIn(FAKE_KEY, text)
            self.assertNotIn("example.com", text)
            for part in ("Code changed, but no test did", "right", "Older phones", "loose.txt", "src/a.py:2"):
                self.assertIn(part, text)
            self.assertNotIn("notes.json", text)
        self.assertIn("&lt;b&gt;this", self.read("enhancement-reports/change-report.html"))


class Testing(Case):
    def test_finds_real_settings_without_showing_them(self):
        self.write(".env", "# x\nAPI_URL=https://live.example.com # real\nexport KEY=\"abc123456\"\nDEBUG=true\nEMPTY=\n")
        self.write("good.js", "url='http://localhost'")
        self.write("out/bad.js", "k='abc123456'")
        self.assertIn("DEBUG", self.run_script(BUILD, "--env", ".env", "good.js"))
        out = self.run_script(BUILD, "--env", ".env", "out", code=1)
        self.assertIn("REAL SETTING: KEY", out)
        self.assertNotIn("abc123456", out)
        self.run_script(BUILD, "--env", ".env", "missing.js", code=2)
        self.run_script(BUILD, "--env", ".env", "https://example.com/app.js", code=2)

    def test_compares_pictures(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        for d in ("a", "b"):
            os.makedirs(os.path.join(self.dir, d))
        im = Image.new("RGB", (60, 100), "white")
        im.save(self.dir + "/a/one.png")
        im.putpixel((5, 3), (0, 0, 0))  # in the clock
        im.save(self.dir + "/b/one.png")
        self.run_script(SHOTS, "a", "b", code=1)
        self.run_script(SHOTS, "a", "b", "--ignore-top", "10")
        im.putpixel((30, 50), (255, 235, 255))
        im.save(self.dir + "/b/one.png")
        self.assertIn("x 30-31, y 50-51", self.run_script(SHOTS, "a", "b", "--ignore-top", "10", "--out", "d", code=1))
        self.assertTrue(os.path.exists(self.dir + "/d/one.png"))


if __name__ == "__main__":
    unittest.main()
