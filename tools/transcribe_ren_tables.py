#!/usr/bin/env python3
# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""Transcribe the ten sites' rows of Tables 6, S5 and S6 of arXiv 2606.21760 into one CSV.

The input is the text view that `pdftotext -layout` makes from the paper's PDF. For each
site in sites.csv the tool finds the one row of each table that begins with the site's
label, takes the printed numbers in column order and records the line of the text view
that each value stands on:

    Table 6   W_d (ML/d), r, PF
    Table S5  K (MGD) and K (ML/d); a dagger after K (MGD) marks the cumulative capacity
              of several treatment plants
    Table S6  WCI

Values are kept as printed, with thousands separators removed. K (ML/d) is checked
against K (MGD) times 3.785411784 to within 0.006. The output also records the paper's
arXiv identifier and version as the text view prints them, the SHA-256 of the text view
and the SHA-256 of the PDF. With --check the tool writes nothing and compares a fresh
transcription with the existing output file, digests included. Stdlib only.

Usage:
    python3 tools/transcribe_ren_tables.py --text PAPER.txt --pdf PAPER.pdf
    python3 tools/transcribe_ren_tables.py --text PAPER.txt --pdf PAPER.pdf --check
"""
import argparse
import csv
import hashlib
import io
import re
import sys

NUMBER = re.compile(r"(?<![0-9A-Za-z.,])(?:[0-9]{1,3}(?:,[0-9]{3})+(?:[.][0-9]+)?|[0-9]+(?:[.][0-9]+)?)")
VERSION = re.compile(r"arXiv:([0-9]{4}[.][0-9]{4,5})(v[0-9]+)")
DAGGER = chr(0x2020)
FORM_FEED = chr(12)
NEWLINE = chr(10)
ML_PER_MG = 3.785411784
LABELS = {"Wisconsin": "Wisconsin site"}
FIELDS = (
    "operator", "location", "paper_label",
    "W_d_ML_d", "W_d_line", "r", "r_line", "PF", "PF_line",
    "K_MGD", "K_MGD_line", "K_cumulative_plants", "K_ML_d", "K_ML_d_line",
    "WCI", "WCI_line",
    "source", "text_view_sha256", "pdf_sha256",
)


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def caption_index(lines, prefix):
    hits = [i for i, line in enumerate(lines) if line.lstrip(FORM_FEED + " ").startswith(prefix)]
    if len(hits) != 1:
        raise ValueError("expected one caption %r, found %d" % (prefix, len(hits)))
    return hits[0]


def table_spans(lines):
    t6 = caption_index(lines, "Table 6.")
    s5 = caption_index(lines, "Table S5.")
    s6 = caption_index(lines, "Table S6.")
    end = next((i for i in range(s6, len(lines)) if lines[i].strip() == "References"), None)
    if end is None:
        raise ValueError("no References line after Table S6")
    return {"T6": (t6, t6 + 40), "S5": (s5, s6), "S6": (s6, end)}


def row_index(lines, span, label):
    start, stop = span
    hits = []
    for i in range(start, min(stop, len(lines))):
        text = lines[i].strip()
        if text.startswith(label) and (len(text) == len(label) or text[len(label)] == " "):
            hits.append(i)
    if len(hits) != 1:
        raise ValueError("expected one row for %r, found %d" % (label, len(hits)))
    return hits[0]


def numbers_after(line, label):
    rest = line.strip()[len(label):]
    return [(m.group(0).replace(",", ""), rest[m.end():m.end() + 1]) for m in NUMBER.finditer(rest)]


def transcribe(text_path, pdf_path, sites_path):
    with open(text_path, encoding="utf-8") as handle:
        lines = handle.read().split(NEWLINE)
    ids = sorted(set(VERSION.findall(NEWLINE.join(lines))))
    if len(ids) != 1:
        raise ValueError("expected one arXiv identifier with version, found %d" % len(ids))
    source = "arXiv " + ids[0][0] + ids[0][1]
    text_digest, pdf_digest = sha256(text_path), sha256(pdf_path)
    spans = table_spans(lines)
    with open(sites_path, newline="", encoding="utf-8") as handle:
        sites = list(csv.DictReader(handle))
    rows = []
    for site in sites:
        location = site["location"].strip()
        label = LABELS.get(location, location)
        i6 = row_index(lines, spans["T6"], label)
        i5 = row_index(lines, spans["S5"], label)
        j6 = row_index(lines, spans["S6"], label)
        t6 = numbers_after(lines[i6], label)
        s5 = numbers_after(lines[i5], label)
        s6 = numbers_after(lines[j6], label)
        if len(t6) < 3 or len(s5) < 2 or not s6:
            raise ValueError("too few numbers in a row for %r" % label)
        k_mgd, k_ml = float(s5[0][0]), float(s5[1][0])
        if abs(k_mgd * ML_PER_MG - k_ml) > 0.006:
            raise ValueError("K (ML/d) %s does not match K (MGD) %s for %r" % (s5[1][0], s5[0][0], label))
        rows.append({
            "operator": site["operator"].strip(),
            "location": location,
            "paper_label": label,
            "W_d_ML_d": t6[0][0], "W_d_line": i6 + 1,
            "r": t6[1][0], "r_line": i6 + 1,
            "PF": t6[2][0], "PF_line": i6 + 1,
            "K_MGD": s5[0][0], "K_MGD_line": i5 + 1,
            "K_cumulative_plants": "Y" if s5[0][1] == DAGGER else "",
            "K_ML_d": s5[1][0], "K_ML_d_line": i5 + 1,
            "WCI": s6[0][0], "WCI_line": j6 + 1,
            "source": source,
            "text_view_sha256": text_digest,
            "pdf_sha256": pdf_digest,
        })
    return rows


def render(rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator=NEWLINE)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split(NEWLINE)[0])
    parser.add_argument("--text", required=True, help="pdftotext -layout view of the paper")
    parser.add_argument("--pdf", required=True, help="the paper's PDF, for its digest")
    parser.add_argument("--sites", default="sites.csv")
    parser.add_argument("--out", default="ren_tables_2606.21760v1.csv")
    parser.add_argument("--check", action="store_true", help="compare with --out; write nothing")
    args = parser.parse_args(argv)
    try:
        text = render(transcribe(args.text, args.pdf, args.sites))
    except (OSError, ValueError, KeyError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    count = text.count(NEWLINE) - 1
    if args.check:
        try:
            with open(args.out, encoding="utf-8", newline="") as handle:
                same = handle.read() == text
        except OSError as exc:
            print("error: %s" % exc, file=sys.stderr)
            return 1
        print("%s is %s: %d rows" % (args.out, "current" if same else "stale", count))
        return 0 if same else 1
    try:
        with open(args.out, "x", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except FileExistsError:
        print("%s exists; nothing written (use --check to compare)" % args.out, file=sys.stderr)
        return 2
    print("wrote %s: %d rows" % (args.out, count))
    return 0


if __name__ == "__main__":
    sys.exit(main())
