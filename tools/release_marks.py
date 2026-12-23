#!/usr/bin/env python3
# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""release_marks.py: one version number and one release date for every place that shows them.

RELEASE.json, at the top of the repository, holds the version and the date. The release
step sets them there, writes the new entry at the top of both version histories, starting
"- **v{version} ({date}).** ", and then runs

    python3 tools/release_marks.py --write

which writes each place listed in PLACES from that file. Without --write the tool only
checks that every place shows the file's values, and exits 1 if one does not or if a place
cannot be found. Stdlib only. Older version-history entries are history and are not places:
if the newest entry names another version, nothing is written and the tool exits 1.
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NL = chr(10)

# (file, how its line is found, what the line starts with, the text from which the rest of
# the line is kept, or None for the whole line). A finder is ("start", text): the one line
# that starts with text; or ("after", heading, text): the first line starting with text
# after the line that equals heading. {version} and {date} come from RELEASE.json.
PLACES = [
    ("AI_Water_Tracker_2026-08-08.md", ("start", "**NMAI Research** (ORCID "),
     "**NMAI Research** (ORCID 0009-0003-4213-7769) · {date} · v{version}", None),
    ("AI_Water_Tracker_2026-08-08.md", ("after", "## Version history", "- **v"),
     "- **v{version} ({date})", ".** "),
    ("SOURCES.md", ("after", "## Version history", "- **v"),
     "- **v{version} ({date})", ".** "),
    ("README.md", ("start", "- The working note (paper), "),
     "- The working note (paper), v{version}, {date}", ". On Zenodo"),
    ("README.md", ("start", "## Status ("),
     "## Status ({date}, v{version})", None),
    ("index.html", ("start", '  <p class="stamp">Interactive front end over the frozen v'),
     '  <p class="stamp">Interactive front end over the frozen v{version} dataset, published {date}',
     ". Water-source"),
]


def load_release(root):
    data = json.loads((root / "RELEASE.json").read_text(encoding="utf-8"))
    return {"version": str(data["version"]), "date": str(data["date"])}


def read_lines(path):
    text = path.read_bytes().decode("utf-8")
    if chr(13) in text:
        raise ValueError("%s holds carriage returns" % path.name)
    return text.split(NL)


def locate(lines, finder):
    if finder[0] == "start":
        hits = [i for i, s in enumerate(lines) if s.startswith(finder[1])]
        return hits[0] if len(hits) == 1 else None
    heads = [i for i, s in enumerate(lines) if s == finder[1]]
    if len(heads) != 1:
        return None
    for i in range(heads[0] + 1, len(lines)):
        if lines[i].startswith(finder[2]):
            return i
    return None


def places(root=ROOT):
    """One row per place: (file, line index or None, the line now, the line as it must read, state)."""
    rel = load_release(root)
    rows = []
    for name, finder, template, keep_from in PLACES:
        lines = read_lines(root / name)
        i = locate(lines, finder)
        head = template.format(**rel)
        if i is None:
            rows.append((name, None, None, head, "place not found"))
            continue
        line = lines[i]
        if keep_from is None:
            have, rest = line, ""
        else:
            k = line.find(keep_from)
            if k < 0:
                rows.append((name, i, line, head, "kept text not found"))
                continue
            have, rest = line[:k], line[k:]
            if finder[0] == "after" and not line.startswith("- **v%s " % rel["version"]):
                rows.append((name, i, line, head, "no entry for v%s yet; write it first" % rel["version"]))
                continue
        rows.append((name, i, line, head + rest, "ok" if have == head else "differs"))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check or write the version and date places.")
    ap.add_argument("--write", action="store_true", help="write every place from RELEASE.json")
    args = ap.parse_args(argv)
    rel = load_release(ROOT)
    rows = places(ROOT)
    print("RELEASE.json: version %s, date %s" % (rel["version"], rel["date"]))
    for name, i, line, want, state in rows:
        print("  %s line %s: %s" % (name, i + 1 if i is not None else "?", state))
    if any(r[4] not in ("ok", "differs") for r in rows):
        return 1
    if not args.write:
        return 1 if any(r[4] == "differs" for r in rows) else 0
    edits = {}
    for name, i, line, want, state in rows:
        if state == "differs":
            edits.setdefault(name, []).append((i, want))
    for name, items in edits.items():
        path = ROOT / name
        lines = read_lines(path)
        for i, want in items:
            lines[i] = want
        path.write_bytes(NL.join(lines).encode("utf-8"))
    print("places written: %d" % sum(len(v) for v in edits.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
