"""The second program in tools/audit_pipeline: a row or a file it could not check is never a pass."""
import csv
import pathlib
import subprocess
import sys
import tempfile
import unittest


PROJECT = pathlib.Path(__file__).resolve().parent.parent
TOOL = PROJECT / "tools" / "audit_pipeline"


def audit(*arguments):
    done = subprocess.run([sys.executable, "-B", str(TOOL / "audit_runner.py"), *map(str, arguments)],
                          capture_output=True, text=True)
    return done.returncode, done.stdout


def one_row(folder, **changes):
    with open(PROJECT / "sites.csv", newline="", encoding="utf-8") as handle:
        row = next(r for r in csv.DictReader(handle) if r["location"] == "Council Bluffs, IA")
    row.update(changes)
    path = pathlib.Path(folder) / "one.csv"
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)
    return path


class AuditTests(unittest.TestCase):
    def test_a_missing_file_or_an_empty_one_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(audit("--shard", pathlib.Path(folder) / "none.csv")[0], 1)
            empty = pathlib.Path(folder) / "empty.csv"
            empty.write_text("operator,location\n", encoding="utf-8")
            self.assertEqual(audit("--shard", empty)[0], 1)

    def test_a_row_that_cannot_be_checked_is_not_clean(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(audit("--shard", one_row(folder))[0], 0)
            for column in ("K_ML_d", "stated_WCI"):
                with self.subTest(column=column):
                    code, text = audit("--shard", one_row(folder, **{column: ""}))
                    self.assertEqual(code, 1)
                    self.assertIn("| UNVERIFIED | NOT CHECKED |", text)

    def test_a_run_writes_a_log_only_when_asked(self):
        log = TOOL / "audit_log.jsonl"
        before = log.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            row = one_row(folder)
            audit("--shard", row)
            self.assertEqual(log.read_bytes(), before)
            own = pathlib.Path(folder) / "own.jsonl"
            audit("--shard", row, "--log", own)
            self.assertEqual(len(own.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
