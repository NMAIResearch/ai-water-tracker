# AI Data-Centre Water Tracker

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21318960.svg)](https://doi.org/10.5281/zenodo.21318960)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
![Python 3](https://img.shields.io/badge/python-3-blue.svg)
![No dependencies](https://img.shields.io/badge/dependencies-none%20(stdlib)-brightgreen.svg)

*Parts of this report were artificially generated with AI assistance. The author read and approved the accompanying article for publication on 22 December 2026. The model and harness details appear under Conflict of interest and scope.*

An open, reproducible referee for data-centre water burden: the open-artifact
version of the Akinade et al. Water Consumption Impact index (WCI), extended with the
two couplings that framework leaves open. Bands and decompositions, not single
scary numbers; every input named and motive-tagged.

    WCI = C_peak / K = (W/K) * r * PF

## Correction

The first five deposited versions, 0, 0.2, 0.3, 0.4 and 0.5, carried host utility capacity
values (K) and cited WCI values that do not match the paper they cite: the site
tables of versions 0, 0.2 and 0.5 were read, and for versions 0.3 and 0.4 this rests on the
checksum their records state, the same as version 0.5's. Against Akinade et al., arXiv
2606.21760v1, the capacity values differed from its Supplementary Table S5 in
nine of ten rows at the old sheet's one decimal and in ten of ten compared exactly
(Wisconsin's old 7.6 is the paper's 7.57 rounded), and the cited WCI from its Table
S6 in ten of ten.
Since version 0.6 both come from those two tables, transcribed by code in
`ren_tables_2606.21760v1.csv`; the withdrawal, consumptive ratio and peaking
factor inputs already equalled the paper's Table 6 and are unchanged. Sites
with a modelled WCI above 1: Council Bluffs and Botetourt before; Lebanon, a planning row on
the cited paper's analytically derived inputs, now.
Cited WCI span: 0.18 to 1.86 before, 0.002 to 1.34 now. The paper's
correction notice gives the detail.

## Interactive explorer

[Open the AI Data-Centre Water Evidence Explorer](https://nmairesearch.github.io/ai-water-tracker/).

The self-contained page compares FY2024 and FY2025 withdrawal, estimated
consumption, recomputed WCI and modelled off-site water share. Evidence-status
filters keep planning figures separate from measured rows. A conservative
water-source overlay distinguishes potable, reclaimed, surface-water and
groundwater evidence only where the source ledger supports it; all other rows
remain labelled unknown.

The page also links to the paper's section on company figures for one AI question
and to its data file.

The explorer is interactive, not live metering. The dataset remains a dated,
hand-curated snapshot of non-standardised public disclosures.

## Quick start

    python3 reproduce.py            # print the table + flags + relocation ledger

No installation, no dependencies: Python 3 standard library only. Change any input
in `sites.csv` and re-run. The exit code is non-zero if any row fails the
reproduction check or lacks its cited WCI; such a row is listed apart and never
counted as reproduced. On the seed as shipped it is non-zero: one of Akinade
et al.'s ten rows, Henderson, does not reproduce within
tolerance, at 21%, because the paper prints its WCI as
0.002, to one significant figure, and the recomputed value
is 0.0016.

    python3 reproduce.py --tol 0.03 # tighter reproduction tolerance

## Files
- The working note (paper), v0.7, 2026-12-22. On Zenodo as
  `AI-Water-Tracker-v0.7.pdf`, in this repository as the matching `.md`.
  [DOI 10.5281/zenodo.21318960](https://doi.org/10.5281/zenodo.21318960).
- `sites.csv`: per-site inputs (operator, location, W, r, PF, K, grid, reservoir,
  dam, cooling, WUE, EWIF band), FY2024 and FY2025.
- `reproduce.py`: stdlib. Recomputes WCI, checks it against the cited value,
  flags mismatches, marks reservoir-coupled sites, and prints the off-site
  relocation ledger. No dependencies.
- `SOURCES.md`: the source ledger. Per-row sources for all ten sites, the inputs
  that are estimates rather than site measurements, the Layer 2 and Layer 3 sources,
  the tier scheme carried in `sites.csv`, and the known limits.
- `per_question_figures.csv`: what OpenAI, Google and Mistral AI publish for answering
  one AI question. Each figure has its place in the source and the source's own words.
  `reproduce.py` does not read it.
- `index.html`: dependency-free GitHub Pages explorer with the data embedded.
- `build_tool.py`: regenerates the embedded data from `sites.csv` and
  `water_source_evidence.csv`, or checks that the page is current with `--check`.
- `water_source_evidence.csv`: explicit source classifications only; omission
  means unknown rather than inferred.

## Status (2026-12-22, v0.7)
- Layer 1 (WCI reproduced + opened): working. 10 Akinade et al. seed sites load; 9/10
  reproduce within 5%. Flagged: Google/Henderson (21% off; the paper prints
  its WCI as 0.002, to one significant figure).
- Primary verification: 6/10 clean primary (all six Google sites, on
  withdrawal and consumptive ratio alike, across two reporting years).
  3/10 carried as `planning_not_measured`, across three different operators.
  The tracker treats all three as planning inputs. For Meta/Lebanon IN the
  paper uses an analytical recomputation and gives a phased buildout to 8 MGD
  by 2031. For Botetourt VA it uses a 2 MGD permitted reservation as a
  current-phase proxy for a facility still ramping. For Microsoft/Wisconsin it
  uses a reported operating envelope. The City of Racine's release letter for
  records request PR2025-343, 17 September 2025, concerns estimated water use
  at a data center then under construction. No construction or in-service
  report for these sites is retained with this version.
  1/10 carried as a range (xAI/Memphis: the paper's 1 MGD, 3.79 ML/d, at
  current operations; no other Memphis quantity has a retained record; stays
  framework_secondary).
- Layer 1b (second reporting year): NEW in v0.2. Layer 1 stays on FY2024
  because that is what reproduces Akinade et al.; Layer 1b recomputes the same index
  on the operators' FY2025 reports with K and PF held constant, so only withdrawal
  and consumptive ratio move. Of the six sites with primary operator inputs,
  five rise 15.6% to 33.3% in one reporting year; over the non-planning set of
  seven rows the range widens from 0.0016-0.60 to 0.0018-0.80.
  Because the denominator is held constant, that is growth in draw against the
  same utility, not a re-estimate of the utility.
- **Douglas Co. GA carries the method point.** Its total withdrawal is nearly flat,
  down 0.8%, and its WCI is 0.314 in both years at three decimals; before
  rounding it rises 0.2% (N = 1 site). Underneath the flat total the
  potable municipal draw rose from 7.4 to 46.3 million gallons, up 526%, while
  reclaimed wastewater fell 9.7%. An index built on total withdrawal cannot see a
  sixfold rise in draw on drinking-water supply. Where an operator publishes the
  split it belongs in its own column. Eemshaven is the candidate second instance.
- Layer 2 (hydropower coupling). Henderson's reservoir and generation projections
  rest on the retained USBR records. The Dalles is a qualitative candidate with a
  bound gauge identity and location. Henderson = STRONG by the tracker's own classification
  (USBR Aug-2026 24-Month Study: Lake Mead ~1,035 ft end-2026; 2027 shortage
  condition under the 2027-2028 Operating Guidelines; Hoover's estimated
  effective generating capacity based on projected Lake Mead elevations). The
  Dalles = REAL but WEAKER by the same classification (USGS 14105700 gauges the
  Columbia at The Dalles; no record retained with this version gives its flow
  against normal or the dam's rating, so the coupling stays qualitative). Correction banked: Glen Canyon is NOT projected to
  breach min-power-pool in 2026 Most Probable (Powell ~3,514 ft > 3,490).
- Layer 3 (on-site vs off-site relocation ledger): BUILT. Off-site share =
  PUE*EWIF / (WUE + PUE*EWIF), with EWIF as Siddik et al. 2021 define it; the
  numerical grid-average bands are this tracker's class assumptions.
  Finding: evaporative sites relocate ~35-91% of the footprint off-site;
  closed-loop sites relocate ~92-95%, rounded from a computed 91.5-94.7.
  "Closed-loop = near-zero water" MOVES the water to the grid, it does not
  remove it. The direction holds and the band does not: raising the
  closed-loop WUE from 0.2 to 0.3 L/kWh gives 88-92%, and even at five times
  the assumed WUE the off-site share is still 68-78%. Bands + mechanism,
  never a metered per-site litre count.
- Layer 4 (water quality): qualitative flag only, n=1, not an index term. In July
  2026 Meta's construction entity in Cheyenne, Wyoming discharged *Cupriavidus
  gilardii* into the city's reclaimed-water system during a cooling-loop
  fill-and-flush; the bacterium's origin is unconfirmed. A second case would be
  required before it became a layer.
- Company figures for one AI question: NEW in v0.7. A separate section of the paper,
  kept apart from the site index. The figures do not make a like-for-like ranking.

## Honest ceilings
- **Altitude is explicit per layer.** *Per-site* applies to the direct WCI (Layer 1,
  on primary operator inputs for 6/10 rows); the off-site relocated footprint
  (Layer 3) is a grid-average bound, not a per-DC meter; the hydropower coupling
  (Layer 2) is a cluster/reservoir-level flag. This is not, and does not claim to
  be, a metered per-site off-site footprint.
- **The non-planning set is small and concentrated.** With the three planning
  rows excluded, seven rows remain and six of them are Google's. That set is
  close to a single-operator dataset, and its behaviour across two reporting years
  reflects one company's disclosure practice as much as it reflects the sector.
- **"Reproducible" = open recomputation, not automated scraping.** `sites.csv` is
  hand-curated from cited primaries (operator env reports are non-standardised
  and shift boundaries year on year); `reproduce.py` recomputes and self-checks
  against Akinade et al.'s cited values. Change an input, re-run. Every estimate is named
  in `SOURCES.md` and tagged in the `motive_tier` column of `sites.csv`.
- The 3 planning rows are flagged, not trusted; the reproduction check catches
  self-inconsistency only.
- The hydropower coupling flags a possible regional power-price mechanism.
  No price record is used and the tracker supplies no price forecast.

## Conflict of interest and scope

The research question, method, source selection and analytical judgements are the author’s. AI tools assisted with data transcription, calculations, drafting and source checks. The providers have commercial interests in data-centre infrastructure. Google also operates sites in this study.

For version 0.7, the author chose the three companies and decided which figures the tables hold. A Google model built the first table of figures. Anthropic models checked it against the sources, made the data file from it and wrote the new section. An OpenAI model assessed an earlier set of statements against source passages. A separate run of that model reviewed the revised statements, the changed text, the data file and Mistral’s two pictures. Both readings assessed the published material. They did not verify the companies’ own measurements. A further OpenAI run reviewed the passages changed after those readings, together with the revised data file and the earlier findings.

OpenAI’s model reviewed figures published by its maker and by competitors. Google’s model helped to prepare a table with Google’s own figures. Google also supplied data for OpenAI’s report. Anthropic competes with all three companies in the tables.

| Provider, version 0.7 | Model versions | Harness | Harness version |
| --- | --- | --- | --- |
| Anthropic | Claude Opus 5.6 (new section, data file) | Claude Code | 2.1.355 (project decision record) |
| Anthropic | Claude Opus 5.5 (checks of the table) | Claude Code | Unrecorded |
| Google | Gemini 4 Neon (first table) | Antigravity | 1.5.31 (project decision record) |
| OpenAI | GPT-6.3-Astra (the three outside readings) | Codex | 0.179.0 (run records) |

The rest of the report was prepared for version 0.6 with the tools below.

| Provider | Model versions | Harness | Documented workstation build |
| --- | --- | --- | --- |
| Anthropic | Claude Opus 5.5 and Claude Fable 5.2 (coordination) | Claude Code | 2.1.332 to 2.1.336 |
| OpenAI | GPT-6.2 Sol and GPT-6.2 Astra | Codex | 0.174.0 |
| Google | Gemini 4 Neon | Antigravity | 1.5.24 |

Workstation snapshots from 2026-11-25 to 2026-12-05.

The Claude Code range starts with a retained November installation. Codex and Antigravity were checked in the active sessions. Some earlier runs did not record their harness version.

Earlier editions credit Anthropic Opus 4.8 to 5.0 for v0 through v0.4 and OpenAI GPT-5.6 Sol for v0.5.

The Verification section identifies the source of each input. The script checks the reconstructed index against Akinade et al.’s cited values. The FY2025 estimates, off-site shares and hydropower flags depend on the inputs and assumptions described in the report. Errors may remain in the text or code. This independent research carries no warranty under CC BY 4.0 and offers no investment advice.

## Citation
NMAI Research (2026). *AI Data-Centre Water Tracker: an open, reproducible referee
for data-centre water burden.* Zenodo. https://doi.org/10.5281/zenodo.21318960

## License
CC BY 4.0. See `LICENSE`.
