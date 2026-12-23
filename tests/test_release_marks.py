# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""Every place that shows the version or the release date reads RELEASE.json (tools/release_marks.py)."""
import importlib.util
import json
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock


PROJECT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("release_marks", PROJECT / "tools" / "release_marks.py")
release_marks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release_marks)


class ReleaseMarksTests(unittest.TestCase):
    def test_every_place_shows_the_release_file(self):
        rows = release_marks.places(PROJECT)
        self.assertEqual(len(rows), len(release_marks.PLACES))
        self.assertEqual([r for r in rows if r[4] != "ok"], [])

    def write(self, version, date):
        """Run --write in a copy that holds another release; the exit code and the changed files."""
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            names = {place[0] for place in release_marks.PLACES}
            for name in names:
                shutil.copy(PROJECT / name, root / name)
            (root / "RELEASE.json").write_text(json.dumps({"version": version, "date": date}), encoding="utf-8")
            with mock.patch.object(release_marks, "ROOT", root), mock.patch("builtins.print"):
                code = release_marks.main(["--write"])
            return code, {n for n in names if (root / n).read_bytes() != (PROJECT / n).read_bytes()}

    def test_write_never_turns_an_old_history_entry_into_the_new_one(self):
        self.assertEqual(self.write("9.9", "2099-01-15"), (1, set()))

    def test_write_still_changes_the_date_of_the_current_release(self):
        version = release_marks.load_release(PROJECT)["version"]
        code, changed = self.write(version, "2099-01-15")
        self.assertEqual((code, changed), (0, {place[0] for place in release_marks.PLACES}))


if __name__ == "__main__":
    unittest.main()
