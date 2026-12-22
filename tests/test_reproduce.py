# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""Tests for reproduce.py: what it prints and what it counts.

The Layer 3 line must say what SOURCES.md says: the EWIF definition is Siddik et al.'s
and the numerical bands are this tracker's class assumptions.
"""
import contextlib
import csv
import io
import pathlib
import tempfile
import unittest

import reproduce


PROJECT = pathlib.Path(__file__).resolve().parent.parent
BAND_LINE = (
    "LAYER 3 - RELOCATION LEDGER (water RELOCATED off-site, not removed; "
    "off-site share = PUE*EWIF / (WUE + PUE*EWIF), PUE=1.2; EWIF as Siddik "
    "et al. 2021 define it; the bands are this tracker's class assumptions, a "
    "GRID-AVERAGE BOUND, not a per-DC meter):"
)


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = reproduce.main(argv)
    return code, out.getvalue().split(chr(10))


class LedgerLineTests(unittest.TestCase):
    def test_band_line_names_the_class_assumptions(self):
        code, lines = run(["--csv", str(PROJECT / "sites.csv")])
        self.assertIn(BAND_LINE, lines)
        self.assertFalse(any("per Siddik et al. 2021" in line for line in lines))


def seed_with(change):
    """A copy of the seed with change(row) applied to each row, in a new folder."""
    with open(PROJECT / "sites.csv", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields, rows = reader.fieldnames, list(reader)
    for row in rows:
        change(row)
    folder = tempfile.TemporaryDirectory()
    path = pathlib.Path(folder.name) / "sites.csv"
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator=chr(10))
        writer.writeheader()
        writer.writerows(rows)
    return folder, path


class ComparedRowsTests(unittest.TestCase):
    def test_seed_as_shipped_counts_compared_rows(self):
        code, lines = run(["--csv", str(PROJECT / "sites.csv")])
        self.assertEqual(code, 1)
        self.assertIn("Reproduced within 5%: 9 of 10 compared rows "
                      "(a compared row carries a cited WCI)", lines)
        self.assertIn("Rows with no cited WCI, not compared: none", lines)

    def test_henderson_cited_value_blanked_is_not_reproduced(self):
        def blank(row):
            if row["location"] == "Henderson, NV":
                row["stated_WCI"] = ""
        folder, path = seed_with(blank)
        with folder:
            code, lines = run(["--csv", str(path)])
        self.assertNotEqual(code, 0)
        self.assertIn("Reproduced within 5%: 9 of 9 compared rows "
                      "(a compared row carries a cited WCI)", lines)
        self.assertIn("Rows with no cited WCI, not compared: Google Henderson, NV", lines)
        self.assertFalse(any("10/10" in line for line in lines))


class DouglasYearOnYearTests(unittest.TestCase):
    def test_douglas_moves_before_rounding(self):
        code, lines = run(["--csv", str(PROJECT / "sites.csv")])
        rows = [line.split() for line in lines
                if "Douglas Co., GA" in line and line.rstrip().endswith("%")
                and line.split()[-1][0] in "+-"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][-3:], ["0.314", "0.314", "+0.2%"])


class SourceSplitTests(unittest.TestCase):
    def test_reported_potable_and_reclaimed_change(self):
        _, lines = run(["--csv", str(PROJECT / "sites.csv")])
        self.assertIn("7.4 to 46.3 million gallons (+526%)", "\n".join(lines))
        self.assertIn("436.7 to 394.3 million gallons (-9.7%)", "\n".join(lines))

    def test_absent_source_breakdown_is_optional(self):
        with tempfile.TemporaryDirectory() as directory:
            table = pathlib.Path(directory) / "sites.csv"
            table.write_bytes((PROJECT / "sites.csv").read_bytes())
            code, lines = run(["--csv", str(table)])
            self.assertEqual(code, 1)
            self.assertNotIn("million gallons (+526%)", "\n".join(lines))


class CouplingLabelTests(unittest.TestCase):
    def test_dalles_is_qualitative_and_henderson_keeps_primary_label(self):
        _, lines = run(["--csv", str(PROJECT / "sites.csv")])
        coupled = [line for line in lines if "reservoir=" in line and "dam=" in line]
        dalles = [line for line in coupled if "The Dalles, OR" in line]
        henderson = [line for line in coupled if "Henderson, NV" in line]
        self.assertEqual(len(dalles), 1)
        self.assertEqual(len(henderson), 1)
        self.assertTrue(dalles[0].endswith("candidate [verify]"))
        self.assertTrue(henderson[0].endswith("ASSERTED (primary)"))


if __name__ == "__main__":
    unittest.main()
