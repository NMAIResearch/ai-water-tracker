#!/usr/bin/env python3
# Release preparation used OpenAI Codex. The accompanying article lists the models and harnesses.
"""Build the self-contained GitHub Pages explorer from the frozen source files.

The ten-site comparison remains defined by sites.csv. water_source_evidence.csv
adds only explicit source classifications. The block on one AI question takes its
figures from per_question_figures.csv. The generated page embeds all data and has
no runtime dependencies.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import pathlib
import re
import sys
from typing import Any


HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_SITES = HERE / "sites.csv"
DEFAULT_SOURCES = HERE / "water_source_evidence.csv"
DEFAULT_QUESTIONS = HERE / "per_question_figures.csv"
DEFAULT_HTML = HERE / "index.html"

# Markdown files are opened in their readable view on GitHub, not as raw text.
READABLE_VIEW = "https://github.com/NMAIResearch/ai-water-tracker/blob/main/"

DATA_PATTERN = re.compile(
    r"(?P<start>/\* DATA-START \*/\n).*?(?P<end>\n/\* DATA-END \*/)", re.DOTALL
)
QUESTION_PATTERN = re.compile(
    r"(?P<start><!-- QUESTION-START -->\n).*?(?P<end><!-- QUESTION-END -->)", re.DOTALL
)
STATUS_LABELS = {
    "primary": "Primary verified",
    "planning_not_measured": "Planning, not measured",
    "framework_secondary": "Framework secondary",
}
SOURCE_CLASSES = {"reclaimed_potable", "surface_water", "aquifer_municipal"}
EVIDENCE_TIERS = {"primary", "framework_secondary", "news_report"}

UNKNOWN_SOURCE = {
    "source_class": "unknown",
    "source_label": "Unknown",
    "evidence_tier": "not_reported",
    "evidence_note": (
        "No potable, reclaimed, surface-water or groundwater classification is "
        "carried for this seed row. Grid and reservoir fields are not used to infer it."
    ),
    "detail_href": "SOURCES.md#per-row-sources",
    "total_2024_Mgal": None,
    "potable_2024_Mgal": None,
    "reclaimed_2024_Mgal": None,
    "total_2025_Mgal": None,
    "potable_2025_Mgal": None,
    "reclaimed_2025_Mgal": None,
}


def read_csv(path: pathlib.Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value: str | None) -> float | None:
    text = (value or "").strip()
    return None if not text else float(text)


def readable_link(href: str) -> str:
    is_local_note = "://" not in href and href.split("#")[0].endswith(".md")
    return READABLE_VIEW + href if is_local_note else href


def ratio(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return numerator / denominator


def water_metrics(
    withdrawal: float | None,
    consumptive_ratio: float | None,
    peaking_factor: float | None,
    capacity: float | None,
) -> dict[str, float | None]:
    if withdrawal is None or consumptive_ratio is None:
        consumed = None
        peak_consumed = None
    else:
        consumed = withdrawal * consumptive_ratio
        peak_consumed = (
            consumed * peaking_factor if peaking_factor is not None else None
        )
    return {
        "withdrawal": withdrawal,
        "consumed": consumed,
        "peak_consumed": peak_consumed,
        "wci": ratio(peak_consumed, capacity),
    }


def offsite_share(wue: float | None, ewif: float | None, pue: float = 1.2) -> float | None:
    if wue is None or ewif is None:
        return None
    offsite = pue * ewif
    total = wue + offsite
    return None if total == 0 else offsite / total


def evidence_index(rows: list[dict[str, str]]) -> dict[tuple[str, str], dict[str, Any]]:
    indexed: dict[tuple[str, str], dict[str, Any]] = {}
    numeric_fields = (
        "total_2024_Mgal",
        "potable_2024_Mgal",
        "reclaimed_2024_Mgal",
        "total_2025_Mgal",
        "potable_2025_Mgal",
        "reclaimed_2025_Mgal",
    )
    for row in rows:
        key = (row["operator"].strip(), row["location"].strip())
        if key in indexed:
            raise ValueError(f"duplicate water-source evidence row: {key}")
        source_class = row["source_class"].strip()
        evidence_tier = row["evidence_tier"].strip()
        if source_class not in SOURCE_CLASSES:
            raise ValueError(f"unknown water-source class for {key}: {source_class}")
        if evidence_tier not in EVIDENCE_TIERS:
            raise ValueError(f"unknown water-source evidence tier for {key}: {evidence_tier}")
        item: dict[str, Any] = {
            "source_class": source_class,
            "source_label": row["source_label"].strip(),
            "evidence_tier": evidence_tier,
            "evidence_note": row["evidence_note"].strip(),
            "detail_href": row["detail_href"].strip(),
        }
        item.update({field: number(row.get(field)) for field in numeric_fields})
        for year in ("2024", "2025"):
            total = item[f"total_{year}_Mgal"]
            potable = item[f"potable_{year}_Mgal"]
            reclaimed = item[f"reclaimed_{year}_Mgal"]
            present = [value is not None for value in (total, potable, reclaimed)]
            if any(present) and not all(present):
                raise ValueError(f"incomplete {year} source split for {key}")
            if total is not None and abs(total - potable - reclaimed) > 0.05:
                raise ValueError(f"{year} source split does not sum to total for {key}")
        indexed[key] = item
    return indexed


def build_site_data(
    site_rows: list[dict[str, str]], evidence_rows: list[dict[str, str]]
) -> list[dict[str, Any]]:
    evidence = evidence_index(evidence_rows)
    ordered_site_keys = [
        (row["operator"].strip(), row["location"].strip()) for row in site_rows
    ]
    site_keys = set(ordered_site_keys)
    if len(site_keys) != len(ordered_site_keys):
        raise ValueError("sites.csv contains a duplicate operator and location key")
    unused = sorted(set(evidence) - site_keys)
    if unused:
        raise ValueError(f"water-source evidence has no matching seed row: {unused}")

    result: list[dict[str, Any]] = []
    for row in site_rows:
        operator = row["operator"].strip()
        location = row["location"].strip()
        tier = row["motive_tier"].strip()
        if tier not in STATUS_LABELS:
            raise ValueError(f"unknown motive_tier for {operator}, {location}: {tier}")

        withdrawal_2024 = number(row.get("W_d_ML_d"))
        ratio_2024 = number(row.get("r"))
        withdrawal_2025 = number(row.get("W_d_2025_ML_d"))
        ratio_2025 = number(row.get("r_2025"))
        peaking_factor = number(row.get("PF"))
        capacity = number(row.get("K_ML_d"))
        wue = number(row.get("WUE_L_per_kWh"))
        ewif_lo = number(row.get("EWIF_lo"))
        ewif_hi = number(row.get("EWIF_hi"))

        source = dict(UNKNOWN_SOURCE)
        source.update(evidence.get((operator, location), {}))
        source["detail_href"] = readable_link(source["detail_href"])

        result.append(
            {
                "operator": operator,
                "location": location,
                "status": tier,
                "status_label": STATUS_LABELS[tier],
                "cooling": row["cooling"].strip(),
                "grid_region": row["grid_region"].strip(),
                "hydro_coupled": row["double_coupled_candidate"].strip().upper().startswith("Y"),
                "reservoir": row["reservoir"].strip(),
                "dam": row["dam"].strip(),
                "source_tag": row["source_tag"].strip(),
                "vintage_note": row["vintage_note"].strip(),
                "range_flag": row["range_flag"].strip(),
                "reported_wci_2024": number(row.get("stated_WCI")),
                "fy2024": water_metrics(
                    withdrawal_2024, ratio_2024, peaking_factor, capacity
                ),
                "fy2025": water_metrics(
                    withdrawal_2025, ratio_2025, peaking_factor, capacity
                ),
                "offsite_share": {
                    "low": offsite_share(wue, ewif_lo),
                    "high": offsite_share(wue, ewif_hi),
                },
                "water_source": source,
            }
        )
    return result


def json_for_script(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    if "</script" in text.lower():
        raise ValueError("embedded data contains a closing script tag")
    return text


def render_html(template: str, sites: list[dict[str, Any]]) -> str:
    if not DATA_PATTERN.search(template):
        raise ValueError("index.html is missing the DATA marker pair")
    rendered = DATA_PATTERN.sub(
        lambda match: match.group("start")
        + "const DATA = "
        + json_for_script(sites)
        + ";"
        + match.group("end"),
        template,
    )
    return rendered


def question_figure(
    rows: dict[str, dict[str, str]], row_id: str, company: str, statistic: str, *scope: str
) -> str:
    """Figure and unit of one row, after checking that the row is what the words say."""
    if row_id not in rows:
        raise ValueError(f"per_question_figures.csv has no row {row_id}")
    row = rows[row_id]
    if (row["company"], row["statistic"], row["figure_status"]) != (company, statistic, "reported"):
        raise ValueError(f"row {row_id} is no longer the reported {statistic} of {company}")
    float(row["figure"])
    for words in scope:
        if words not in row["sample_and_period"]:
            raise ValueError(f"row {row_id} no longer covers: {words}")
    return html.escape(f"{row['figure']} {row['unit'].split('/')[0]}")


def question_block(question_rows: list[dict[str, str]]) -> str:
    rows = {row["row_id"]: row for row in question_rows}

    def openai(row_id: str, statistic: str, *more: str) -> str:
        return question_figure(rows, row_id, "OpenAI", statistic, "ChatGPT and Codex", "July 2026", *more)

    def google(row_id: str, statistic: str) -> str:
        return question_figure(rows, row_id, "Google", statistic, "Text prompts to Gemini Apps", "May 2025")

    mistral = question_figure(
        rows, "MIS-W-LCA", "Mistral AI", "one answer, marginal estimate", "400 tokens from Le Chat"
    )
    note = READABLE_VIEW + "AI_Water_Tracker_2026-08-08.md#company-figures-for-one-ai-question"
    return f"""  <section class="question" aria-labelledby="question-title">
    <h2 id="question-title">One AI question, in the companies' own figures</h2>
    <p>OpenAI counts questions to ChatGPT and Codex in July 2026. Google counts text questions to Gemini Apps in May 2025. Mistral AI counts one answer of 400 tokens from Le Chat.</p>
    <dl>
      <dt>Electricity</dt>
      <dd><span>OpenAI: median {openai("OAI-E-MED", "median")}, average {openai("OAI-E-MEAN", "average")}</span><span>Google: median {google("GOOG-E-MED", "median")}</span></dd>
      <dt>Water at the data centre</dt>
      <dd><span>OpenAI: median {openai("OAI-DW-MED", "median", "Sampled sites worldwide")}, average {openai("OAI-DW-MEAN", "average", "Sampled sites worldwide")}</span><span>Google: {google("GOOG-DW-MED", "worked out from the median electricity")}, worked out from its median electricity</span></dd>
      <dt>Water for making the electricity</dt>
      <dd><span>OpenAI, US sites only: median {openai("OAI-IW-MED", "median", "US sites only")}, average {openai("OAI-IW-MEAN", "average", "US sites only")}</span></dd>
      <dt>Water, not split into these two</dt>
      <dd><span>Mistral AI: {mistral}</span></dd>
    </dl>
    <p>Each company counts something different, so this is no ranking. Do not add OpenAI's two water figures together: the first covers sites worldwide, the second only US sites.</p>
    <p>OpenAI's median is its middle question. OpenAI says that a small share of long, demanding jobs raises its average electricity use. It also says that water use varies partly because its data centres are cooled in different ways. Google works out its median in another way.</p>
    <p><a href="{note}" target="_blank" rel="noopener noreferrer">All figures, with sources</a> &middot; <a href="per_question_figures.csv" download>Data file (CSV)</a></p>
  </section>
"""


def render_questions(template: str, question_rows: list[dict[str, str]]) -> str:
    if not QUESTION_PATTERN.search(template):
        raise ValueError("index.html is missing the QUESTION marker pair")
    block = question_block(question_rows)
    return QUESTION_PATTERN.sub(
        lambda match: match.group("start") + block + match.group("end"), template
    )


def run(
    sites_path: pathlib.Path,
    sources_path: pathlib.Path,
    html_path: pathlib.Path,
    check: bool,
    questions_path: pathlib.Path | None = None,
) -> int:
    sites = build_site_data(read_csv(sites_path), read_csv(sources_path))
    template = html_path.read_text(encoding="utf-8")
    rendered = render_html(template, sites)
    if questions_path is not None:
        rendered = render_questions(rendered, read_csv(questions_path))

    if check:
        if rendered != template:
            print("index.html generated blocks are stale; run python3 build_tool.py")
            return 1
        print(f"index.html is current: {len(sites)} seed rows")
        return 0

    html_path.write_text(rendered, encoding="utf-8")
    print(f"wrote {html_path.name}: {len(sites)} seed rows")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sites", type=pathlib.Path, default=DEFAULT_SITES)
    parser.add_argument("--sources", type=pathlib.Path, default=DEFAULT_SOURCES)
    parser.add_argument("--questions", type=pathlib.Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--html", type=pathlib.Path, default=DEFAULT_HTML)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        return run(args.sites, args.sources, args.html, args.check, args.questions)
    except (OSError, KeyError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
