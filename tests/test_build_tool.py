# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
import json
import pathlib
import re
import tempfile
import unittest
from html.parser import HTMLParser

import build_tool


HERE = pathlib.Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
PROJECT = HERE.parent


class IdCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        del tag
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)


class BuildToolTests(unittest.TestCase):
    def fixture_data(self):
        sites = build_tool.read_csv(FIXTURES / "sites.csv")
        sources = build_tool.read_csv(FIXTURES / "water_source_evidence.csv")
        return build_tool.build_site_data(sites, sources)

    def test_fixture_calculations_and_statuses(self):
        data = self.fixture_data()
        self.assertEqual(len(data), 2)
        measured, planning = data
        self.assertAlmostEqual(measured["fy2024"]["consumed"], 5.0)
        self.assertAlmostEqual(measured["fy2024"]["wci"], 0.5)
        self.assertAlmostEqual(measured["fy2025"]["wci"], 0.72)
        self.assertTrue(measured["hydro_coupled"])
        self.assertEqual(measured["water_source"]["potable_2024_Mgal"], 20.0)
        self.assertEqual(planning["status"], "planning_not_measured")
        self.assertEqual(planning["water_source"]["source_class"], "unknown")
        self.assertIsNone(planning["fy2025"]["wci"])

    def test_unknown_evidence_key_is_rejected(self):
        sites = build_tool.read_csv(FIXTURES / "sites.csv")
        sources = build_tool.read_csv(FIXTURES / "water_source_evidence.csv")
        sources[0]["location"] = "Absent Site, ZZ"
        with self.assertRaisesRegex(ValueError, "no matching seed row"):
            build_tool.build_site_data(sites, sources)

    def test_incomplete_source_split_is_rejected(self):
        sites = build_tool.read_csv(FIXTURES / "sites.csv")
        sources = build_tool.read_csv(FIXTURES / "water_source_evidence.csv")
        sources[0]["potable_2024_Mgal"] = ""
        with self.assertRaisesRegex(ValueError, "incomplete 2024 source split"):
            build_tool.build_site_data(sites, sources)

    def test_data_embedding_is_idempotent(self):
        data = self.fixture_data()
        template = (
            "<script>\n/* DATA-START */\nconst DATA = [];\n"
            "/* DATA-END */\n</script>\n"
        )
        rendered = build_tool.render_html(template, data)
        self.assertEqual(build_tool.render_html(rendered, data), rendered)
        match = re.search(
            r"/\* DATA-START \*/\nconst DATA = (.*);\n/\* DATA-END \*/",
            rendered,
            re.DOTALL,
        )
        self.assertIsNotNone(match)
        self.assertEqual(len(json.loads(match.group(1))), 2)

    def test_check_mode_detects_stale_and_current_blocks(self):
        with tempfile.TemporaryDirectory() as directory:
            html = pathlib.Path(directory) / "index.html"
            html.write_text(
                "<script>\n/* DATA-START */\nconst DATA = [];\n"
                "/* DATA-END */\n</script>\n",
                encoding="utf-8",
            )
            args = (
                FIXTURES / "sites.csv",
                FIXTURES / "water_source_evidence.csv",
                html,
            )
            self.assertEqual(build_tool.run(*args, check=True), 1)
            self.assertEqual(build_tool.run(*args, check=False), 0)
            self.assertEqual(build_tool.run(*args, check=True), 0)

    def test_generated_page_has_unique_ids_and_ten_rows(self):
        html = (PROJECT / "index.html").read_text(encoding="utf-8")
        parser = IdCollector()
        parser.feed(html)
        self.assertEqual(len(parser.ids), len(set(parser.ids)))
        match = re.search(
            r"/\* DATA-START \*/\nconst DATA = (.*);\n/\* DATA-END \*/",
            html,
            re.DOTALL,
        )
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(len(data), 10)
        counts = {
            status: sum(row["status"] == status for row in data)
            for status in ("primary", "planning_not_measured", "framework_secondary")
        }
        self.assertEqual(
            counts,
            {"primary": 6, "planning_not_measured": 3, "framework_secondary": 1},
        )
        documented = [
            row for row in data if row["water_source"]["source_class"] != "unknown"
        ]
        # Memphis lost its label: no record of the kind of water it uses is held.
        self.assertEqual({row["location"] for row in documented}, {"Douglas Co., GA", "Mayes Co., OK"})
        self.assertNotIn("context_cases", html)
        self.assertNotIn("Imperial Valley Computer Manufacturing", html)

    def question_rows(self):
        return build_tool.read_csv(PROJECT / "per_question_figures.csv")

    def test_question_block_takes_its_figures_from_the_file(self):
        rows = self.question_rows()
        page = (PROJECT / "index.html").read_text(encoding="utf-8")
        self.assertIn(build_tool.question_block(rows), page)
        for row in rows:
            if row["row_id"] == "GOOG-E-MED":
                row["figure"] = "0.77"
        self.assertIn("Google: median 0.77 Wh", build_tool.question_block(rows))

    def test_question_block_refuses_a_row_that_no_longer_fits_the_words(self):
        for column, value, message in (
            ("statistic", "average", "no longer the reported median"),
            ("figure_status", "not found", "no longer the reported median"),
            ("sample_and_period", "ChatGPT and Codex, August 2026", "no longer covers: July 2026"),
        ):
            with self.subTest(column=column):
                rows = self.question_rows()
                for row in rows:
                    if row["row_id"] == "OAI-E-MED":
                        row[column] = value
                with self.assertRaisesRegex(ValueError, message):
                    build_tool.question_block(rows)

    def test_heavy_jobs_explain_the_average_electricity_only(self):
        rows = {row["row_id"]: row for row in self.question_rows()}
        self.assertIn("long, demanding jobs", rows["OAI-E-MEAN"]["note"])
        self.assertNotIn("demanding jobs", rows["OAI-DW-MEAN"]["note"])
        block = build_tool.question_block(self.question_rows())
        self.assertIn("long, demanding jobs raises its average electricity use.", block)
        self.assertNotIn("very heavy questions", block)

    def test_question_block_says_that_the_two_water_figures_do_not_add_up(self):
        self.assertIn(
            "Do not add OpenAI's two water figures together",
            build_tool.question_block(self.question_rows()),
        )
        rows = self.question_rows()
        for row in rows:
            if row["row_id"] == "OAI-DW-MED":
                row["sample_and_period"] = "ChatGPT and Codex, July 2026. US sites only"
        with self.assertRaisesRegex(ValueError, "no longer covers: Sampled sites worldwide"):
            build_tool.question_block(rows)

    def test_links_to_the_notes_open_the_readable_view(self):
        page = (PROJECT / "index.html").read_text(encoding="utf-8")
        links = re.findall(r'(?:href="|"detail_href": ")([^"]*\.md[^"]*)"', page)
        self.assertGreater(len(links), 10)
        self.assertEqual([link for link in links if not link.startswith(build_tool.READABLE_VIEW)], [])


if __name__ == "__main__":
    unittest.main()
