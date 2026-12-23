"""The page's own script, run in Node with a small stand-in for the browser.

Without Node these tests are reported as skipped: the page's controls were then not checked.
"""
import json
import pathlib
import re
import shutil
import subprocess
import unittest


PAGE = pathlib.Path(__file__).resolve().parent.parent / "index.html"
BROWSER = """
const made = {}, saved = {};
const element = (extra = {}) => Object.assign({ innerHTML: "", textContent: "", value: "", dataset: {}, on: {},
  attributes: {}, classList: { toggle() {} }, focus() {},
  setAttribute(name, value) { this.attributes[name] = value; }, getAttribute(name) { return this.attributes[name] || null; },
  addEventListener(name, run) { this.on[name] = run; } }, extra);
const years = ["fy2024", "fy2025"].map(year => element({ dataset: { year } }));
const siteButton = element({ dataset: { index: "0" } });
const localStorage = { getItem: key => saved[key] || null, setItem: (key, value) => { saved[key] = value; } };
const document = { documentElement: element(), getElementById: id => made[id] = made[id] || element(),
  querySelectorAll: what => what === "[data-year]" ? years : [siteButton] };
"""
TOOLS = """
const search = text => { made.search.on.input({ target: { value: text } });
  return [selectedRows().map(row => row.location), (made["search-note"] || element()).innerHTML]; };
const openSite = place => { siteButton.dataset.index = String(DATA.findIndex(row => row.location === place)); siteButton.on.click(); };
"""


def ask(expression):
    """The value of a JavaScript expression after the page's script has run."""
    scripts = re.findall(r"<script>\n(.*?)</script>", PAGE.read_text(encoding="utf-8"), re.DOTALL)
    code = "\n".join([BROWSER, *scripts, TOOLS, "console.log(JSON.stringify((() => { %s })()));" % expression])
    done = subprocess.run(["node", "-"], input=code, capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise AssertionError(done.stderr[-1500:])
    return json.loads(done.stdout)


@unittest.skipUnless(shutil.which("node"), "Node is not installed: the page's controls were not checked")
class PageScriptTests(unittest.TestCase):
    def test_search_takes_words_commas_and_state_names(self):
        for text, place in (
            ("Google, Nevada", "Henderson, NV"),
            ("Google, Henderson, NV", "Henderson, NV"),
            ("nevada google", "Henderson, NV"),
            ("Iowa", "Council Bluffs, IA"),
            ("OR", "The Dalles, OR"),
            ("Douglas County, Georgia", "Douglas Co., GA"),
        ):
            with self.subTest(text=text):
                self.assertEqual(ask("return search(%s);" % json.dumps(text)), [[place], ""])

    def test_every_state_code_has_its_name(self):
        self.assertEqual(ask(
            "return DATA.map(row => row.location.match(/, ([A-Z]{2})$/)).filter(m => m && !STATE_NAMES[m[1]]).map(m => m[1]);"
        ), [])

    def test_search_names_a_site_that_a_filter_hides_and_shows_it(self):
        rows, note = ask('return search("Meta");')
        self.assertEqual(rows, [])
        self.assertIn("1 matching site is hidden by the filters above: Meta, Lebanon, IN", note)
        self.assertEqual(ask(
            'search("Meta"); made["show-hidden"].on.click(); return [search("Meta"), made.status.value];'
        ), [[["Lebanon, IN"], ""], "all"])

    def test_search_without_a_match_says_so(self):
        self.assertEqual(ask('return search("Ohio");'), [[], "None of the 10 sites matches this search."])
        self.assertEqual(ask('return search(", ");')[1], "")

    def test_site_panel_follows_the_year_and_empties_when_filtered_out(self):
        self.assertIn("FY2025", ask('openSite("Henderson, NV"); years[1].on.click(); return made.detail.innerHTML;'))
        self.assertIn("No site selected", ask('openSite("Henderson, NV"); search("Iowa"); return made.detail.innerHTML;'))

    def test_theme_is_saved_only_when_chosen(self):
        self.assertEqual(ask("return saved;"), {})
        self.assertEqual(ask("made.themeToggle.on.click(); return saved;"), {"nmai-theme": "dark"})


if __name__ == "__main__":
    unittest.main()
