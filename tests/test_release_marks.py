# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""Every place that shows the version or the release date reads RELEASE.json (tools/release_marks.py)."""
import importlib.util
import pathlib
import unittest


PROJECT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("release_marks", PROJECT / "tools" / "release_marks.py")
release_marks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release_marks)


class ReleaseMarksTests(unittest.TestCase):
    def test_every_place_shows_the_release_file(self):
        rows = release_marks.places(PROJECT)
        self.assertEqual(len(rows), len(release_marks.PLACES))
        self.assertEqual([r for r in rows if r[4] != "ok"], [])


if __name__ == "__main__":
    unittest.main()
