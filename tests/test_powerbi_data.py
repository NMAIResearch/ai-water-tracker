# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
import csv
import os
import pathlib
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest


PROJECT = pathlib.Path(__file__).resolve().parent.parent
PLANNING = "Planning, not measured"


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class PowerBiDataTests(unittest.TestCase):
    def setUp(self):
        source_rows = read_rows(PROJECT / "sites.csv")
        bi_rows = read_rows(PROJECT / "powerbi" / "ai_water_sites.csv")
        self.source = {
            (row["operator"], row["location"]): row for row in source_rows
        }
        self.bi = {
            (
                row["Operator"],
                row["City"] + (", " + row["State"] if row["State"] else ""),
            ): row
            for row in bi_rows
        }
        self.assertEqual(len(self.source), len(source_rows))
        self.assertEqual(len(self.bi), len(bi_rows))
        self.assertEqual(self.source.keys(), self.bi.keys())

    def test_planning_filter_excludes_source_planning_rows(self):
        expected = {
            key for key, row in self.source.items()
            if row["motive_tier"] == "planning_not_measured"
        }
        excluded = {
            key for key, row in self.bi.items() if row["Status"] == PLANNING
        }
        self.assertTrue(expected)
        self.assertEqual(excluded, expected)

    def test_non_planning_rows_retain_source_status(self):
        labels = {
            "primary": "Primary-verified",
            "framework_secondary": "Framework secondary",
        }
        expected = {
            key: labels[row["motive_tier"]]
            for key, row in self.source.items()
            if row["motive_tier"] != "planning_not_measured"
        }
        retained = {
            key: row["Status"] for key, row in self.bi.items()
            if row["Status"] != PLANNING
        }
        self.assertTrue(expected)
        self.assertEqual(retained, expected)

    def test_every_figure_and_label_equals_the_site_table(self):
        numbers = {
            "WaterDemand_ML_d": "W_d_ML_d", "Capacity_ML_d": "K_ML_d", "WCI": "stated_WCI",
            "WUE_L_per_kWh": "WUE_L_per_kWh", "EWIF_lo": "EWIF_lo", "EWIF_hi": "EWIF_hi",
        }
        labels = {"GridRegion": "grid_region", "Reservoir": "reservoir", "Dam": "dam"}
        cooling = {"evaporative": "Evaporative", "closed_loop": "Closed loop"}
        for key, row in self.source.items():
            bi = self.bi[key]
            for ours, theirs in numbers.items():
                with self.subTest(site=key, column=ours):
                    self.assertEqual(float(bi[ours]), float(row[theirs]))
            for ours, theirs in labels.items():
                with self.subTest(site=key, column=ours):
                    self.assertEqual(bi[ours], row[theirs])
            with self.subTest(site=key):
                self.assertEqual(bi["Cooling"], cooling[row["cooling"]])
                self.assertEqual(
                    bi["HydroCoupled"] == "Yes",
                    row["double_coupled_candidate"].upper().startswith("Y"),
                )


class MeasureTests(unittest.TestCase):
    """Reads the text of the guide. The measures are not run, because Power BI is not here."""

    def test_average_and_total_keep_a_filter_already_set_on_status(self):
        guide = (PROJECT / "powerbi" / "BUILD_BRIEF.md").read_text(encoding="utf-8")
        condition = "'ai_water_sites'[Status] <> \"%s\"" % PLANNING
        measures = [line for line in guide.splitlines() if condition in line]
        self.assertEqual(
            [line.split(" = ")[0] for line in measures], ["Avg WCI", "Total Water Demand (ML/d)"])
        for line in measures:
            with self.subTest(measure=line.split(" = ")[0]):
                # Without KEEPFILTERS, CALCULATE replaces the filter that a table by Status sets.
                self.assertTrue(line.endswith(", KEEPFILTERS(%s))" % condition), line)


class QueryTests(unittest.TestCase):
    """Queries 1 and 4 in SQLite, which reads both as they stand. DuckDB itself is not run here."""

    def query(self, number):
        sql = (PROJECT / "powerbi" / "queries.sql").read_text(encoding="utf-8")
        chunk = next(c for c in re.split(r"\n(?=-- \d+\.)", sql) if c.startswith("-- %d." % number))
        rows = read_rows(PROJECT / "powerbi" / "ai_water_sites.csv")
        database = sqlite3.connect(":memory:")
        self.addCleanup(database.close)
        database.execute("CREATE TABLE sites (Operator, Status, WCI REAL, WaterDemand_ML_d REAL)")
        database.executemany(
            "INSERT INTO sites VALUES (:Operator, :Status, :WCI, :WaterDemand_ML_d)", rows)
        return database.execute(chunk.replace("read_csv_auto('ai_water_sites.csv')", "sites")).fetchall()

    def test_average_leaves_planning_rows_out(self):
        self.assertEqual(self.query(1), [("Google", 6, 0.33)])

    def test_memphis_is_not_counted_as_a_planning_row(self):
        self.assertEqual(self.query(4), [
            ("primary-verified", 6, 41.5), ("planning only", 3, 12.5), ("secondary estimate", 1, 3.8)])

    def test_the_runner_prints_without_pandas(self):
        stand_in = (
            "class Result:\n    def show(self): print('shown')\n"
            "def sql(text): return Result()\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "duckdb.py").write_text(stand_in, encoding="utf-8")
            done = subprocess.run(
                [sys.executable, "-B", str(PROJECT / "powerbi" / "run_queries.py")],
                env={**os.environ, "PYTHONPATH": folder}, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count("shown"), 5)


if __name__ == "__main__":
    unittest.main()
