# Sources: AI Data-Centre Water Tracker

*Parts of this report were artificially generated with AI assistance. The author read and approved the accompanying article for publication on 22 December 2026. The model and harness details appear under Conflict of interest and scope.*

Every input in `sites.csv` is named here and tagged by the standing of its source, so a
reader can change an input, re-run `reproduce.py`, and see the index move. The point is
open recomputation rather than author trust.

## Tier key

- **primary**, operator environmental report, utility filing or open-records release, or
  government data (USGS, USBR, EIA).
- **framework_secondary**, taken from Akinade et al.'s tables pending primary verification.
- **planning_not_measured**, a contracted, projected or full-buildout figure, not
  a measurement. The records held do not establish that the site is operating. Excluded
  from any measured reading of the index.

Each row of `sites.csv` carries these tags in two columns. `motive_tier` holds the standing
above and is the only tag `reproduce.py` reads, because it drives the planning exclusions.
`source_tag` is a short label for the document the row rests on, for example
`google_fy2024_verified`, `google_fy2024_reclaimed_verified` or
`contracted_2MGD_NOT_operational`.

## The sets, named once

`reproduce.py` decides which rows enter each set, from the `motive_tier` column and the
FY2025 columns of `sites.csv`; these words follow the program, and every file of this
repository uses these names.

- **The planning rows**: the three rows tagged `planning_not_measured`
  (Lebanon, Wisconsin and Botetourt). They enter neither Layer 1b range.
- **The secondary range row**: Memphis, tagged `framework_secondary`. Despite the
  name it holds a single secondary estimate (1 MGD), indicative only. No FY2025 figure for
  it was found in the sources this tracker holds.
- **The operator-updated rows**: the six rows with a fresh FY2025 operator value
  (Council Bluffs, Mayes, The Dalles, Douglas, Midlothian and Henderson), all tagged `primary`.
- **The non-planning set**: every row that is not a planning row, seven rows, the
  six operator-updated rows and the secondary range row. Both Layer 1b ranges are
  taken over this set; in FY2025 the secondary range row is held at its FY2024 value.

## Seed

All ten rows originate in Akinade et al., "AI Data Centers and the Water Use Feedback Loop",
arXiv 2606.21760, 19 June 2026, Table 6 with capacity values from Supplementary Table S5.
The seed set is inherited from that paper rather than author-selected, which removes site
selection as a bias vector. Figures below are the verification of that seed, not a copy of it.

## Per-row sources

| Site | Withdrawal and consumptive ratio | Tier |
|---|---|---|
| Google, Council Bluffs IA | Google 2025 Environmental Report (FY2024), 1,410.3 M gal/yr withdrawn and 1,010.2 M consumed, r 0.7163; 2026 report (FY2025) 1,746.4 M gal/yr, r 0.7707 | primary |
| Google, The Dalles OR | Google 2025 Environmental Report (FY2024), 461.1 M gal/yr withdrawn, 361.4 M consumed, r 0.784; 2026 report (FY2025) 654.3 M gal/yr, r 0.7168 | primary |
| Google, Douglas Co. GA | Google 2025 Environmental Report (FY2024), 366 M gal evaporated on roughly 440 M withdrawn, r 0.826; 2026 report (FY2025) 440.6 M gal/yr, r 0.8332. Kind of water: the reports split the withdrawal into 7.4 M gal potable and 436.7 M reclaimed wastewater in FY2024, and 46.3 M potable and 394.3 M reclaimed in FY2025 | primary |
| Google, Midlothian TX | Google 2025 Environmental Report (FY2024), 182.3 M gal consumed on 221 M withdrawn, r 0.825; 2026 report (FY2025) 263.6 M gal/yr withdrawn, 220.2 M consumed, r 0.8354 | primary |
| Google, Henderson NV | Google 2025 Environmental Report (FY2024), 359.9 M gal withdrawn, 152.5 discharged, 207.4 consumed, r 0.5763; 2026 report (FY2025) 401.7 / 162.3 / 239.4 M gal, r 0.5960. The Las Vegas Review-Journal reported 352 million gallons for 2024 "according to data obtained from the city of Henderson through a public records request" (5 December 2025); its report of 18 July 2025 calls the figure "estimated water use". The Desert Research Institute's report (Henzl and McKenna, January 2026, updated November 2026) gives about 636 acre-feet consumed in 2024, citing (Google, 2025; Cleanview, 2026); that is Google's 207.4 M gal of consumption in acre-feet (207.4 million US gallons at 325,851.43 gallons per acre-foot is 636.5 acre-feet), not an independent observation | primary |
| Google, Mayes Co. OK | Google 2025 Environmental Report (FY2024) and 2026 report (FY2025), whose site water schedules give this row's withdrawal and consumptive ratio. The Frontier, 23 February 2026, which says it "obtained Google's water usage from July 1, 2024, to June 30, 2025, through an open records request" and that "water utility records show" more than 1.1 billion gallons used in one year, with about 253 million gallons discharged to the Neosho River; kind of water: the same article says “Google gets its water from the Neosho River through the state-owned MidAmerica Industrial Park”; the operator's two reports give r 0.7518 for FY2024 (833.2 of 1,108.3 M gal) and 0.7743 for FY2025 (1,081.4 of 1,396.7 M gal) | primary |
| Microsoft, Wisconsin | City of Racine, Office of the City Attorney, release letter for public records request PR2025-343, 17 September 2025, describing "estimated water use data" for a campus "currently under construction". The released data table is unpublished; the figures come from Wisconsin Public Radio and Wisconsin Examiner, both 17 September 2025 | planning_not_measured |
| Meta, Lebanon IN | The 4.81 ML/d is the average intake that Han et al. calculated for the current phase, as used in Akinade et al., Table 6. Daily Journal and Indiana Capital Chronicle, 11 to 12 February 2026, for a February 2026 construction start. Circulating water figures are the Citizens-Lebanon supply ramp for the whole LEAP district, 2 MGD in 2027 to 25 MGD by 2031, not a Meta requirement | planning_not_measured |
| Google, Botetourt Co. VA | Western Virginia Water Authority agreement, October 2025, a contracted 2 MGD reservation rising to a potential 8 MGD for a campus reported as not operating until roughly 2028. No copy of that report is kept, and the records held do not establish a start date. Reported by Cardinal News, Virginia Business and a Roanoke Rambler records request | planning_not_measured |
| xAI, Memphis TN | The cited paper's 1 MGD (3.79 ML/d) at current operations, which its Table 6 attributes to Protect Our Aquifer. The Verification table also names Memphis Light, Gas and Water. No record of the site's other reported quantities is retained with this version, so none is carried. The tag `ren_seed_W_in_primary_range_multisite` identifies this row. Carried as a single secondary estimate, indicative only. No record of the kind of water is held | framework_secondary |

## Inputs that are not site measurements

- **Consumptive ratio on every non-Google row.** r = 0.77 is an assigned default, from Akinade
  et al.'s footnote b and a weighted mean in Han et al., not a measurement at Meta,
  Microsoft, xAI or Botetourt.
- **Peaking factors.** None is a site measurement. The values carried in `sites.csv` are
  2.21 at The Dalles; 2.5 at Mayes, Douglas, Midlothian, Henderson and Botetourt; 4.5 at
  Memphis, a warm-climate default; 6.3 at Lebanon; 6.5 at Council Bluffs; and 30 at
  Microsoft Wisconsin, from Han et al.
- **WUE, on-site cooling water intensity.** Class estimates by cooling type, roughly
  1.8 L/kWh evaporative and 0.2 closed-loop, assigned from the cooling type established per
  site. Not metered.
- **EWIF, grid electricity-water intensity.** A grid-average bound, never a per-facility
  meter. The definition is Siddik et al.'s (Layer 3 below); the low and high bands are this
  tracker's class assumptions, one per grid class, labelled by the generation type in the
  Basis column, and are the values carried in `sites.csv`; no generation-mix calculation
  behind them is bound:

  | Grid region | EWIF band, L/kWh | Basis |
  |---|---|---|
  | SPP Oklahoma, ERCOT Texas | 0.8 to 1.5 | wind and solar heavy |
  | MISO Iowa | 1.5 to 3.0 | mixed thermal |
  | MISO Indiana, MISO Wisconsin, PJM Dominion Virginia | 1.8 to 3.0 | thermal |
  | Southern Company Georgia | 1.8 to 3.5 | thermal |
  | TVA Tennessee | 2.0 to 3.5 | thermal |
  | Colorado River, Nevada | 2.0 to 6.0 | mixed, some reservoir evaporation |
  | Columbia River | 5.0 to 15.0 | hydropower dominated, reservoir evaporation |

## Layer 2, the hydropower coupling

A site is flagged only where it draws from a reservoir that also feeds hydropower and that
reservoir carries a primary drought or streamflow signal.

- **Henderson NV.** USBR 24-Month Study, August 2026, Most Probable (Lake Powell release
  scenarios of 6 and 7 maf), projects Lake Mead at about 1,035 feet on 31 December 2026
  and at about 1,012 (6 maf) or 1,023 feet (7 maf) on 31 December 2027. Reclamation's
  Upper Colorado 24-Month Study page, read on 26 November 2026, also lists reports for
  September, October and November in the same two release scenarios; they are not used
  here, because the August study is the one used for the initial 2027 operating
  determinations under the 2027-2028 Operating Guidelines. Under section 5.3.A of the
  2027-2028 Operating Guidelines (August 2026), a shortage condition governs Lake Mead in
  2027: 6.25 maf is apportioned to the Lower Division States, 1.25 maf below a Normal
  Condition, with Nevada at 250,000 af, 50,000 af less, if the applicable Lower Basin
  implementing agreement is executed. The same study's Hoover Dam table
  projects static head and generation capacity beside Lake Mead's elevation, so the same
  drought bears on water supply and hydropower at one dam; a power-price effect is named
  here as a mechanism only, with no price record behind it.
- **The Dalles OR.** USGS gauge 14105700 records the Columbia at The Dalles, and the site's
  grid region is the Columbia River system, coded in the EWIF table above as hydropower
  dominated. No record retained with this version gives the river's flow against its
  normal, the rating of The Dalles Dam or how its power is sold, so the coupling is kept as
  a qualitative mechanism, with no number on its size and no claim of acute stress.
- **Superseded figure.** An earlier projection that Glen Canyon Dam would breach its
  3,490-foot minimum power pool by about August 2026 is withdrawn; no source for it is
  retained, so only its withdrawal is stated, and the 3,490-foot line is the minimum power
  pool that the 2027-2028 Operating Guidelines name. The August 2026 Upper
  Colorado 24-Month Study Most Probable runs hold Lake Powell near 3,514 feet at year-end
  2026, with the 2027-2028 Operating Guidelines designed to protect a minimum of 3,500
  feet by first seeking to maintain 3,510 feet, despite a water-year 2026 inflow forecast
  of 37 per cent of average.

## Layer 3, the relocation ledger

Off-site share = PUE x EWIF / (WUE + PUE x EWIF), with PUE fixed at 1.2. The share is
independent of a site's absolute energy use, so no per-site megawatt figure is required.

EWIF is anchored on Siddik, Shehabi and Marston (2021), Environmental Research Letters 16
064017, doi:10.1088/1748-9326/abfba1, for its definition: the water consumed per unit of
electricity generated. The numerical bands carried here are this tracker's class
assumptions, set out above; they are not taken from that paper.

**The direction holds and the band does not.** Evaporative sites relocate roughly 35 to 91
per cent off-site and closed-loop sites roughly 92 to 95 per cent, rounded from a computed
91.5 to 94.7. Raising the closed-loop WUE from 0.2 to 0.3 L/kWh gives 88 to 92 per cent, and
taking the low EWIF from 1.8 to 1.0 gives 86 per cent. What survives every perturbation is
the conclusion rather than the band: even at five times the assumed WUE the off-site share
is still 68 to 78 per cent. Withdrawn 2026-08-07: the earlier claim that the finding is
robust to the exact numbers.

Three caveats sit on this layer. Allocating hydropower reservoir evaporation to power is
contested for multi-use reservoirs, which is why The Dalles' high EWIF is a band rather than
a point. PUE is fixed at 1.2 in the code. And WUE is a class estimate per cooling type, not
a site measurement, and it is the input the band is most sensitive to.

## Company figures for one AI question

These figures stand apart from the index. `reproduce.py` does not read them. Each row of
`per_question_figures.csv` names its place in the source and quotes the source. Where a company
prints two values, the row has both. The files were saved on 15 and 22 December 2026, and each
row has the SHA-256 of its file. Microsoft is named in the paper and is not in the data file.

- Chun, Donnelly, Mohammad and Gaubert (OpenAI, 9 December 2026), [Inference Water and Energy Use](https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf).
- OpenAI (9 December 2026), [post on water and electricity](https://openai.com/index/how-much-water-and-electricity-does-ai-use/).
- Elsworth et al. (Google, 2025), [Measuring the environmental impact of delivering AI at Google Scale](https://arxiv.org/abs/2508.15734v1), arXiv 2508.15734v1.
- Mistral AI (22 July 2025), [Our contribution to a global environmental standard for AI](https://mistral.ai/news/our-contribution-to-a-global-environmental-standard-for-ai/).
- Microsoft (15 June 2026), [Scaling AI with 8 to 20x energy efficiency](https://www.microsoft.com/en-us/microsoft-cloud/blog/2026/06/15/scaling-ai-with-8-to-20x-energy-efficiency/).
- The study behind Microsoft’s post: Oviedo et al. (2026), Joule, read here as [arXiv 2509.20241v2](https://arxiv.org/abs/2509.20241v2) of 9 June 2026.

## Empirical and methodological anchors

- Morrison, Na, Fernandez, Dettmers, Strubell and Dodge (2025), "Holistically Evaluating the
  Environmental Impact of Creating Language Models", ICLR 2025, arXiv 2503.05804. Reports a
  20-million to 13-billion-parameter model series consuming 2.769 million litres of water on
  an "extremely water-efficient" data centre, with model development at about half of
  training, and training power fluctuating between roughly 15 and 85 per cent of maximum
  draw, which is empirical support for the peaking factor.
- Zhang, Fang, Deng and Wang (2025), "Unveiling the Uncertainty in Embodied and Operational
  Carbon of Large AI Models through a Probabilistic Carbon Accounting Model", NeurIPS 2025.
  Deterministic footprint accounting understates spatial and temporal grid variance badly
  enough that a probabilistic treatment cuts error from about 108 to about 7 per cent. The
  argument is made on carbon and transfers to the water and EWIF bands here.

## Known limits

- The three planning rows and the secondary range row are flagged, not trusted.
  The planning rows enter neither Layer 1b range; the secondary range row enters the
  non-planning set at its FY2024 value.
- The non-planning set is seven rows, six of them Google's and all six of those
  with a fresh FY2025 operator value, so its behaviour across two reporting years reflects
  one company's disclosure practice as much as the sector's.
- EWIF is a class band per grid. A per-balancing-authority value would be a stronger basis;
  the LBL Water IMPACT Tool and the eGRID-region dataset (doi:10.1088/1748-9326/ab2daa)
  publish factors and code at that resolution.
- The Microsoft Wisconsin data table released to the City of Racine has not been published,
  so its digits rest on two outlets reporting the same release on the same day.
- Henderson's consumptive ratio is confirmed against Google's reported consumption figure;
  the ratios on non-Google rows are not.
- Layer 4, the Cheyenne contamination episode, is a single-case qualitative flag and not an
  index term.

## Verification

Every per-site withdrawal and consumptive ratio for the six Google rows is traced to
Google's own environmental reports, FY2024 in the 2025 report and FY2025 in the 2026 report,
whose site water figures EY reviewed under limited assurance. The Microsoft Wisconsin row is traced to the City of
Racine release letter for public records request PR2025-343. Botetourt, Lebanon and Memphis
rest on contract documents and reporting rather than an operator's assured disclosure.
Botetourt and Lebanon, with Wisconsin, are the planning rows and enter neither Layer 1b
range; Memphis is the secondary range row and enters the non-planning set at its FY2024
value. Reservoir and streamflow figures come
from the USBR 24-Month Study and USGS gauge 14105700. The EWIF bands, the WUE class values,
the peaking factors and the consumptive ratios assigned to non-Google operators are
estimates rather than site measurements, and are tagged as such in `sites.csv`.

## Version history

- **v0.7 (2026-12-22).** Added the section on company figures for one AI question, with its data file. The paper cited as “Ren et al.” in version 0.6 is now cited as Akinade et al., after its first author. The figures and findings of version 0.6 are unchanged.
- **v0.6 (2026-12-05).** Corrected the capacity and cited-index columns. See the working note's correction notice for the scope and its sources.
- **v0.5 (8 August 2026).** Disclosure and presentation only. The first-exposure
  wording points to the conflict-of-interest section without naming a vendor. The
  full disclosure names both assisting labs and links each infrastructure interest
  to the lab's own announcement. `reproduce.py` names both assisting labs. No
  figure, table, finding, input or code behaviour changed.
- **v0.4 (8 August 2026).** Disclosure only. No figure, table, finding or input changed. The
  AI-assistance disclosure moves to the front of this ledger and uses the wording of the EU
  AI Act Article 50(4) transparency duty.
- **v0.3 (7 August 2026).** No figure, table or finding changed. This ledger was rebuilt as a
  per-row source table; the round-by-round working trail behind it is kept separately and is
  available on request. The claim that the Layer 3 finding is robust to the exact numbers was
  withdrawn and replaced by the sensitivity above.
- **v0.2 (7 August 2026).** Added Layer 1b, the FY2025 re-base with capacity and peaking held
  constant. Re-tagged Microsoft Wisconsin as planning rather than measured, taking the
  planning rows to three across three operators.
- **v0 (12 July 2026, record 10.5281/zenodo.21318961).** First public version.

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

Provider statements on infrastructure interests. [Anthropic’s compute agreement](https://www.anthropic.com/news/higher-limits-spacex) and [OpenAI’s Stargate announcement](https://openai.com/index/stargate-advances-with-partnership-with-oracle/).
