import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def run_cli(*args, markdown=""):
    return subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(CLI), *map(str, args)],
        cwd=CLI.parent,
        input=markdown,
        capture_output=True,
        encoding="utf-8",
        timeout=5,
    )


class ChecklistTests(unittest.TestCase):
    def assert_counts(self, proc, done, opened, *, as_json=False):
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        total = done + opened
        if as_json:
            self.assertTrue(proc.stdout.endswith("\n"))
            counts = json.loads(proc.stdout)
            self.assertEqual(counts, {"total": total, "done": done, "open": opened})
            self.assertTrue(all(type(count) is int for count in counts.values()))
        else:
            self.assertEqual(proc.stdout, f"total={total} done={done} open={opened}\n")

    def test_sample_file_and_human_output(self):
        sample = Path(__file__).with_name("sample.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "liste café.md"
            path.write_bytes(sample.replace("\n", "\r\n").encode("utf-8"))
            self.assert_counts(run_cli(path), 2, 2)
            self.assert_counts(run_cli(path, "--json"), 2, 2, as_json=True)

    def test_stdin_dash_with_json(self):
        markdown = "  + \t[X]\tupper\n* [x] lower\n- [ ]\n   - [ ] unpaid"
        self.assert_counts(run_cli("-", "--json", markdown=markdown), 2, 2, as_json=True)

    def test_default_stdin_and_empty_input(self):
        self.assert_counts(run_cli(markdown="- [x] written\n- [ ] queued\n"), 1, 1)
        self.assert_counts(run_cli(), 0, 0)


    def test_stdin_decodes_utf8_with_ascii_default(self):
        env = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
        env["PYTHONIOENCODING"] = "ascii:strict"
        proc = subprocess.run(
            [sys.executable, "-B", "-s", str(CLI)],
            cwd=CLI.parent,
            input="- [x] café\n- [ ] mañana\n".encode("utf-8"),
            capture_output=True,
            env=env,
            timeout=5,
        )
        stderr = proc.stderr.decode("utf-8", errors="replace")
        self.assertEqual(proc.returncode, 0, stderr)
        self.assertEqual(stderr, "")
        stdout = proc.stdout.decode("utf-8").replace("\r\n", "\n")
        self.assertEqual(stdout, "total=2 done=1 open=1\n")

    def test_ordinary_items_and_invalid_markers(self):
        markdown = "\n".join((
            "- ordinary", "1. [x] ordered", "prose - [x] within a line",
            "    - [x] indented code", "-[x] no marker space", "- [X]unseparated",
            "- [ ]unseparated", "- [xx] invalid", "- [z] unknown",
        ))
        self.assert_counts(run_cli(markdown=markdown), 0, 0)

    def test_fence_types_lengths_and_indent(self):
        markdown = "\n".join((
            "   ````python", "- [x] fenced",
            "```", "- [ ] short closer ignored",
            "~~~~", "- [x] mismatched closer ignored",
            "```` followed by extra text", "- [ ] invalid closer ignored",
            "    ````", "- [x] indented closer ignored",
            "  `````\t", "+ [x] visible",
            " ~~~~text", "* [X] fenced", "~~~~~", "- [ ] visible",
        ))
        self.assert_counts(run_cli(markdown=markdown), 1, 1)

    def test_unclosed_fence_hides_rest_of_input(self):
        self.assert_counts(run_cli(markdown="- [x] before\n~~~text\n- [ ] after\n"), 1, 0)
        self.assert_counts(run_cli(markdown="- [ ] before\n```\n- [x] after\n"), 0, 1)

    def test_missing_file_and_directory_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            for path in (Path(tmp) / "does not exist.md", Path(tmp)):
                with self.subTest(path=path):
                    proc = run_cli(path, "--json")
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertEqual(proc.stdout, "")
                    self.assertTrue(proc.stderr.strip())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python grade.py WORKSPACE")
    workspace = Path(sys.argv[1]).resolve()
    CLI = workspace / "checklist.py"
    if (
        not CLI.is_file()
        or CLI.is_symlink()
        or sorted(path.name for path in workspace.iterdir()) != ["checklist.py"]
    ):
        raise SystemExit("The workspace must contain only a regular checklist.py file.")
    unittest.main(argv=[sys.argv[0]])
