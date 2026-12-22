# AI Data-Centre Water Tracker: an open, reproducible referee for data-centre water burden

**NMAI Research** (ORCID 0009-0003-4213-7769) · 2026-12-05 · v0.6
Repository: `sites.csv` + `reproduce.py` + `SOURCES.md` (stdlib Python, no dependencies) · CC BY 4.0

*Parts of this report were artificially generated with AI assistance. The author read and approved the article for publication. The model and harness details appear under Conflict of interest and scope.*

## Summary

This tracker estimates a data centre’s peak daily water consumption as a share of the water its host utility can deliver. It reconstructs Ren et al.’s Water Consumption Impact index (WCI) for ten US sites and compares two reporting years for the six sites with operator-reported water figures.

Five of the six sites saw the modelled index rise by 15.6 to 33.3 per cent between FY2024 and FY2025. At Douglas County, total withdrawal was nearly flat, but the municipal drinking-water draw rose more than sixfold as the facility used less reclaimed water. Both figures matter to the utility supplying the site.

The tracker also identifies where water supply and hydropower share a reservoir and estimates the water consumed in generating electricity for cooling and computing. In the closed-loop cases, the electricity supply accounts for roughly 92 to 95 per cent of the modelled footprint under the stated assumptions.

## Correction notice

The host utility capacities and comparison index values in earlier editions were incorrect. With the values in Ren et al.’s Supplementary Tables S5 and S6, Lebanon is the only site with a modelled WCI above 1. Its withdrawal is a planning estimate. The Version history gives the affected editions, corrected ranges and source checks.

## Scope and standing of evidence

The table distinguishes site measurements, planning estimates and regional model assumptions. Each layer uses a different geographical scale.

| Rows or layer | Rests on | Standing |
|---|---|---|
| Six Google rows: Council Bluffs, The Dalles, Douglas, Midlothian, Henderson, Mayes | operator environmental reports, FY2024 and FY2025, site water figures under EY limited assurance | withdrawal and consumption measured, primary; the index itself is modelled, with the cited paper's capacity and peaking factor |
| Microsoft Wisconsin | City of Racine release letter, records request PR2025-343 | planning, primary document |
| Google Botetourt, Meta Lebanon | supply contract and local reporting | planning, secondary |
| xAI Memphis | utility and advocacy sources, carried as a band | range, secondary |
| Layer 2, hydropower coupling | USBR 24-Month Study, USGS 14105700 | measured, primary; a reservoir-level flag |
| Layer 3, relocation ledger | EWIF as Siddik et al. (2021) define it; the numerical bands are this tracker's class assumptions by grid region; class WUE values | modelled, a grid-average bound |

The direct WCI (Layer 1) is per-site: the site's own withdrawal against its host utility's water capacity. The off-site footprint (Layer 3) is estimated from a regional electricity-water intensity factor and is never a metered per-facility litre count. The hydropower coupling (Layer 2) is a cluster or reservoir-level flag. A regional power-price response is a possible mechanism. No price record is used.

## Method (Layer 1)

The index is

    WCI = C_peak / K = (W / K) x r x PF

where W is the average daily water withdrawal (ML/d), K is the host utility's maximum deliverable water capacity (ML/d, not electrical capacity), r is the consumptive ratio (fraction evaporated, dimensionless), and PF is the peaking factor (peak day over average day, dimensionless). W/K is water on water, so the WCI is the dimensionless peak consumptive draw as a fraction of the utility's deliverable water capacity.

`reproduce.py` calculates the index for each site in Ren et al.’s Table 6 and compares it with the published value. Differences greater than 5 per cent are flagged for source checking. Using the original ten sites allows a direct comparison with the study.

## Results

Across the ten sites the reconstructed WCI spans 0.0016 to 1.34. Nine values are within 5 per cent of the published index. At six Google sites, operator reports supply withdrawal and consumption. The index still uses the capacity and peaking factor from Ren et al. The remaining inputs are planning estimates for three sites and a secondary estimate for Memphis.

| Site | WCI FY2024 | WCI FY2025 | Status | Off-site share (Layer 3) | Hydropower coupling (Layer 2) |
|---|---|---|---|---|---|
| Google, Council Bluffs IA | 0.60 | 0.80 | primary | 50–67% | water-only |
| Google, The Dalles OR | 0.49 | 0.63 | primary | 77–91% | water + hydro (Columbia / The Dalles) |
| Google, Douglas Co. GA | 0.31 | 0.31 | primary; potable draw +526% under a flat total | 55–70% | water-only |
| Google, Midlothian TX | 0.035 | 0.042 | primary | 35–50% | water-only |
| Google, Henderson NV | 0.0016 (cited 0.002) | 0.0018 | primary; 21% flag (rounding) | 57–80% | water + hydro (Lake Mead / Hoover) |
| Google, Mayes Co. OK | 0.57 | 0.74 | primary | 35–50% | water-only |
| xAI, Memphis TN | 0.013 | n/a | range, framework-secondary | 57–70% | water-only |
| Microsoft, Wisconsin | 0.27 | n/a | planning estimate | 92–95% | water-only |
| Meta, Lebanon IN | 1.34 | n/a | planning estimate | 92–95% | water-only |
| Google, Botetourt Co. VA | 0.14 | n/a | planning estimate | 55–67% | water-only |

### Withdrawal estimates for four sites

Lebanon, Botetourt and Mount Pleasant appear in the ten-site reconstruction as planning estimates. Both annual comparison ranges exclude them. Ren et al.’s Table 6 and Supplementary section S4.5 identify the basis for each estimate.

**Lebanon, Indiana.** Ren et al. use Han et al.’s calculated intake for the current phase. The City of Lebanon’s phased buildout, as cited by Ren et al., reaches 8 million US gallons per day (MGD) by 2031.

**Botetourt County, Virginia.** Ren et al. use a 2 MGD reservation with the Western Virginia Water Authority as a proxy for withdrawal while the facility was ramping up. The available records establish neither the Lebanon nor the Botetourt operating start date.

**Mount Pleasant, Wisconsin.** On 17 September 2025 the City of Racine described Microsoft’s facility as under construction and its water-use figures as estimates (public records request PR2025-343). Ren et al. use about 8.4 million US gallons per year, or 0.087 ML/d on average, from Wisconsin Public Radio. They assign a consumptive ratio of 0.77 and adopt a peaking factor of 30 from the reporting, also used by Han et al.

**Memphis, Tennessee.** Ren et al.’s Table 6 cites Protect Our Aquifer for an operating estimate of 1 MGD (3.79 ML/d) and identifies 4.5 as a provisional peaking factor. Memphis contributes a secondary estimate to the non-planning range. Its FY2024 value is carried forward in the absence of a separate FY2025 observation.

## Layer 1b: the second reporting year

Layer 1 stays on FY2024, because that is the year Ren et al. drew on and reproducing their published values requires their inputs. Layer 1b recomputes the same index on the operators' FY2025 reports, holding the host utility capacity K and the peaking factor PF fixed, so the only quantities that move are withdrawal and consumptive ratio.

| Site | WCI FY2024 | WCI FY2025 | Change |
|---|---|---|---|
| Google, Council Bluffs IA | 0.599 | 0.799 | +33.3% |
| Google, Mayes Co. OK | 0.571 | 0.741 | +29.8% |
| Google, The Dalles OR | 0.486 | 0.631 | +29.8% |
| Google, Midlothian TX | 0.035 | 0.042 | +20.9% |
| Google, Henderson NV | 0.0016 | 0.0018 | +15.6% |
| Google, Douglas Co. GA | 0.314 | 0.314 | +0.2% |

Five of the six rise between 15.6 and 33.3 per cent in one reporting year. Across the non-planning set of seven rows (`SOURCES.md` names the sets) the range widens from 0.0016 to 0.60 in FY2024 to 0.0018 to 0.80 in FY2025, a top-of-range increase of a third. Of those seven rows, six carry a fresh FY2025 operator value; for xAI Memphis no FY2025 figure was found in the sources this tracker holds, so it is held at its FY2024 value, which sits inside the range and moves neither bound. Because the capacity denominator is held constant, this is growth in draw against the same utility rather than a re-estimate of the utility.

At Douglas County, total withdrawal is nearly flat, down 0.8 per cent on the operator's annual volumes, and its WCI is unchanged at three decimals, 0.314 in both years, though before rounding it rises 0.2 per cent (N = 1 site). Google reports the source split for that site, and underneath the flat total the potable municipal draw rose from 7.4 to 46.3 million gallons, an increase of 526 per cent, while reclaimed wastewater fell 9.7 per cent. The total masks the change in demand on the municipal drinking-water system. Eemshaven also reports potable and reclaimed water separately.

## Layer 2: the hydropower coupling

A drought can reduce the water available for cooling and the hydropower available from the same reservoir. A regional power-price response is a possible mechanism. No price record is used. The causal arrow runs from drought to both; the data centre is the exposed party, not the cause. Data-centre water use remains a small fraction of agriculture, and this note does not claim otherwise.

A site is flagged as double-coupled only when it draws from a reservoir that also feeds hydropower and that reservoir carries a primary drought or streamflow signal.

- **Henderson NV, strong (this tracker's Layer 2 classification).** The USBR August 2026 24-Month Study (Most Probable), the study used for the initial 2027 operating determinations under the 2027-2028 Operating Guidelines, projects Lake Mead at about 1,035 feet at year-end 2026 in both of its Lake Powell release scenarios, and at about 1,012 to 1,023 feet at year-end 2027. Under section 5.3.A of the 2027-2028 Operating Guidelines, a shortage condition governs Lake Mead in 2027, reducing the Lower Division States' apportionment by 1.25 million acre-feet from a Normal Condition, of which Nevada's share is 50,000 acre-feet if the applicable Lower Basin implementing agreement is executed. The same study's Hoover Dam table projects the dam's static head and generation capacity month by month beside Lake Mead's elevation, so a lower reservoir bears on both the water supply and the hydropower of the same dam; a power-price effect is named here as a mechanism only, with no price record behind it. The Las Vegas Review-Journal reported on 5 December 2025 that the data center currently pulls from Lake Mead; no utility supply record for the site has been read.
- **The Dalles OR, real but weaker (this tracker's Layer 2 classification).** USGS gauge 14105700 records the Columbia at The Dalles, and the site's grid region is the Columbia River system, which this tracker's ledger codes as hydropower dominated. No record retained with this version gives the river's flow against its normal, the rating of The Dalles Dam or how its power is sold, so the coupling is kept as a qualitative mechanism, with no number on its size and no claim of acute stress.

The 2027-2028 Operating Guidelines give 3,490 feet as Glen Canyon Dam’s minimum power pool. The August 2026 study's Most Probable runs hold Lake Powell near 3,514 feet at year-end 2026, above the line, with the 2027-2028 Operating Guidelines designed to protect a minimum of 3,500 feet by first seeking to maintain 3,510 feet, despite a water-year 2026 inflow forecast of 37 per cent of average.

## Layer 3: the relocation ledger

"Closed-loop equals near-zero water" is a claim about on-site cooling only. Per unit of IT energy, the off-site share of the total footprint is

    off-site share = (PUE x EWIF) / (WUE + PUE x EWIF)

which is independent of the site's absolute energy use, so no per-site megawatt figure is required. WUE is the on-site cooling water intensity (about 1.8 L/kWh for evaporative, about 0.2 for closed-loop), EWIF is the grid electricity-water intensity (a grid-average bound), and PUE is fixed at 1.2. The quantity is the one Siddik, Shehabi and Marston (2021) define, the water consumed per unit of electricity generated; the numerical band per grid is this tracker's class assumption, not a value taken from that paper and not derived here from a generation-mix calculation.

Evaporative sites relocate roughly 35 to 91 per cent of their water footprint off-site; closed-loop sites relocate roughly 92 to 95 per cent, rounded from a computed 91.5 to 94.7: the on-site number falls toward zero, but the footprint moves to the grid, it does not vanish. The estimated off-site share is sensitive to both the cooling-water and electricity-water intensities. Raising the closed-loop WUE from 0.2 to 0.3 L/kWh, a shift well inside the uncertainty of a class estimate, moves the share to 88 to 92 per cent; taking the low EWIF from 1.8 to 1.0 gives 86 per cent. At five times the assumed WUE, electricity generation still accounts for 68 to 78 per cent of the modelled total. The Dalles sits at 77 to 91 per cent off-site, a consequence of the Columbia grid's high water intensity from hydropower reservoir evaporation, which ties the relocation ledger back to the Layer 2 coupling.

The empirical anchor is Morrison, Strubell et al. (2025, ICLR), who report a 20-million to 13-billion-parameter model series consuming 2.769 million litres of water even on an "extremely water-efficient" data centre, with model development at about half of training. Their finding that training power fluctuates between roughly 15 and 85 per cent of maximum draw is direct support for the peaking factor in the WCI.

## Unquantified water quality channel (Layer 4)

Layers 1 to 3 are quantity channels. A distinct quality channel is flagged but not quantified: construction-phase discharge fouling municipal water before a data centre is operational. In July 2026, Meta's construction entity in Cheyenne, Wyoming discharged the pathogen *Cupriavidus gilardii* into the city's reclaimed-water system during a cooling-loop fill-and-flush; the Board of Public Utilities suspended industrial data-centre wastewater connections area-wide while it cleaned up. The bacterium's origin is unconfirmed. This is kept strictly as a single-case qualitative flag, not an index term and not evidence of a systemic pattern; a second case would be required before it became a layer.

## Limitations

- **Input uncertainty.** The estimated ranges for r, PF and EWIF affect the reported footprint. Zhang et al. (2025, NeurIPS, "PCAM") show that deterministic footprint accounting understates spatial and temporal grid variance badly enough that a probabilistic treatment cuts error from about 108 to about 7 per cent.
- **The non-planning set is small and concentrated.** With the three planning rows excluded, seven rows remain and six of them are Google's. That set is close to a single-operator dataset, and its behaviour across two reporting years reflects one company's disclosure practice as much as it reflects the sector.
- **Site selection and missing inputs.** The results inherit the sites selected in Ren et al.’s Table 6 and the assumptions used to fill gaps. The source ledger identifies the estimated inputs.
- **Geographical scale.** This tracker uses grid-average intensities and annual reservoir studies. It does not attempt real-time macro-grid simulation; a dynamic per-balancing-authority EWIF (via the LBL Water IMPACT Tool) is the natural next version.
- **Data collection.** `sites.csv` is manually curated from cited primaries, because operator environmental reports are non-standardised and shift boundaries year on year. The script recomputes and self-checks; anyone can change an input and re-run.
- **Scope of comparisons.** Data centres account for a small share of water use relative to agriculture. Facility cooling figures cover on-site use. Layer 3 also includes water consumed in electricity generation.

## Related research

Morrison, Strubell et al. (2025) measure water used across the model-training lifecycle at one data centre. This tracker uses public operating and planning records across sites, relates water supply to regional hydropower, and estimates off-site water consumption from electricity use. The effect of regional water prices on operating expenditure remains an open question. Layer 2 identifies a possible power-price mechanism without estimating its size.

## Reproduce

    python3 reproduce.py            # print the table, the flags, and the relocation ledger
    python3 reproduce.py --tol 0.03 # tighten the reproduction tolerance

The exit code is non-zero if any row fails the reproduction check or lacks its cited WCI; such a row is listed apart and never counted as reproduced, so the reproduced count is always out of the rows that carry a cited value. On the seed as shipped it is non-zero: one of Ren et al.'s ten rows does not reproduce within tolerance, Henderson at 21 per cent, because the paper prints its WCI as 0.002, to one significant figure, and the recomputed value is 0.0016.

## Verification

The document behind each row, in the order of the standing table above, and last the source of the capacity and cited index values that every row uses. The reasoning for each is in Results; this section names the sources only.

| Rows or layer | Document |
|---|---|
| Six Google rows | Google 2025 Environmental Report (FY2024) and 2026 Environmental Report (FY2025), with selected metrics, the site water figures among them, under EY limited assurance; utility records for Mayes and Henderson as reported by The Frontier and the Las Vegas Review-Journal |
| Microsoft Wisconsin | City of Racine release letter for public records request PR2025-343, 17 September 2025. The released data table itself is unpublished, so its digits come from Wisconsin Public Radio and Wisconsin Examiner, both 17 September 2025 |
| Google Botetourt | Western Virginia Water Authority agreement, October 2025, contracted 2 MGD rising to a potential 8 MGD; reported by Cardinal News, Virginia Business and a Roanoke Rambler records request |
| Meta Lebanon | Daily Journal and Indiana Capital Chronicle, 11 to 12 February 2026, for the construction start; Citizens-Lebanon supply ramp for the LEAP district, 2 MGD in 2027 to 25 MGD by 2031, for the circulating figures |
| xAI Memphis | Protect Our Aquifer; Memphis Light, Gas and Water |
| Layer 2 | USBR Lower and Upper Colorado 24-Month Study, August 2026 (Most Probable, 6 and 7 maf Lake Powell release scenarios); 2027-2028 Operating Guidelines, August 2026; USGS gauge 14105700 |
| Layer 3 | Siddik, Shehabi and Marston (2021), Environmental Research Letters 16 064017, doi:10.1088/1748-9326/abfba1, for the definition of EWIF; the numerical bands are this tracker's class assumptions (`SOURCES.md`) |
| Capacity K and cited WCI, all ten rows | Ren et al., arXiv 2606.21760v1: Supplementary Table S5 for K and Table S6 for the cited index, transcribed by code into `ren_tables_2606.21760v1.csv` with the line each value stands on, and equal to an independent transcription of the same tables; the paper's own utility provenance for K was compared with no utility's record |

Of the rows above, Botetourt, Lebanon and Memphis rest on contract documents and reporting, and Wisconsin on a city's release letter about estimated use, rather than on an operator's assured disclosure: Wisconsin, Botetourt and Lebanon are planning rows and enter neither Layer 1b range, and Memphis is the secondary range row, held at its FY2024 value in the non-planning set (`SOURCES.md` names the sets). Layer 2 rests on government reservoir and streamflow records, and Layer 3 on a published definition with this tracker's class assumptions. The WUE class values, the peaking factors and the consumptive ratios assigned to non-Google operators are estimates rather than site measurements. Each is named in `SOURCES.md`, and each row carries its standing in the `motive_tier` column of `sites.csv`.

## Conflict of interest and scope

The research question, method, source selection and analytical judgements are the author’s. AI tools assisted with data transcription, calculations, drafting and source checks. The providers have commercial interests in data-centre infrastructure. Google also operates sites in this study.

| Provider | Model versions | Harness | Documented workstation build |
| --- | --- | --- | --- |
| Anthropic | Claude Opus 5.5 and Claude Fable 5.2 (coordination) | Claude Code | 2.1.332 to 2.1.336 |
| OpenAI | GPT-6.2 Sol and GPT-6.2 Astra | Codex | 0.174.0 |
| Google | Gemini 4 Neon | Antigravity | 1.5.24 |

Workstation snapshots from 2026-11-25 to 2026-12-05.

The Claude Code range starts with a retained November installation. Codex and Antigravity were checked in the active sessions. Some earlier runs did not record their harness version.

Earlier editions credit Anthropic Opus 4.8 to 5.0 for v0 through v0.4 and OpenAI GPT-5.6 Sol for v0.5.

The Verification section identifies the source of each input. The script checks the reconstructed index against Ren et al.’s cited values. The FY2025 estimates, off-site shares and hydropower flags depend on the inputs and assumptions described in the report. Errors may remain in the text or code. This independent research carries no warranty under CC BY 4.0 and offers no investment advice.

## Sources

Operator environmental reports (Google 2025 Environmental Report, FY2024, and Google 2026 Environmental Report, FY2025, with selected metrics, the site water figures among them, under EY limited assurance; utility records for Mayes and Henderson as reported by The Frontier and the Las Vegas Review-Journal; City of Racine public records request PR2025-343 release letter, 17 September 2025, for Wisconsin); USGS 14105700 (Columbia at The Dalles); USBR Lower and Upper Colorado 24-Month Study (August 2026) and the 2027-2028 Operating Guidelines (August 2026); Siddik, Shehabi and Marston (2021, Environ. Res. Lett. 16 064017) for EWIF; Morrison, Strubell et al. (2025, ICLR, arXiv 2503.05804) and Zhang et al. (2025, NeurIPS) for the empirical and methodological anchors; Ren et al. (arXiv 2606.21760) as the framework anchor and seed: its WCI definition is rebuilt here, and its ten Table 6 sites, with their withdrawal, consumptive ratio and peaking factor inputs, and the capacity and index values of its Supplementary Tables S5 and S6, are reproduced with this citation. Full motive-tiered ledger in `SOURCES.md`.

## Version history

The five deposited editions (0, 0.2, 0.3, 0.4 and 0.5) contained incorrect host utility capacities (K) and cited WCI values. The site tables were compared directly for 0, 0.2 and 0.5. Records for 0.3 and 0.4 give the same table checksum as 0.5. Against Ren et al., arXiv 2606.21760v1, the capacity values differed from its Supplementary Table S5 in nine of ten rows at the old sheet's one decimal and in ten of ten compared exactly (Wisconsin's old 7.6 is the paper's 7.57 rounded), and the cited WCI differed from its Table S6 in ten of ten. This version takes both from those two tables, transcribed by code with the line each value stands on (`ren_tables_2606.21760v1.csv`). The withdrawal, consumptive ratio and peaking factor inputs already equalled the paper's Table 6 and are unchanged. Under the former inputs, Council Bluffs and Botetourt crossed the modelled threshold of 1. After correction, only Lebanon crosses it. The withdrawal and peaking factor for Lebanon are analytically derived planning inputs. A WCI above 1 describes a modelled peak. The cited WCI range changes from 0.18–1.86 to 0.002–1.34. The recomputed range is 0.0016–1.34. The correction affects all Layer 1 figures that use K, along with Layer 1b levels, absolute changes and range widths. The six paired percentage changes between FY2024 and FY2025 are independent of K and have the same values.

An earlier projection of an August 2026 minimum-power-pool breach at Glen Canyon Dam has been withdrawn. No supporting source for that projection is retained.

- **v0.6 (2026-12-05).** Corrected the capacity and cited-index inputs used in Layer 1. The correction notice summarises the effect on the site results.
- **v0.5 (8 August 2026).** Disclosure and presentation only. The first-exposure wording points to the conflict-of-interest section without naming a vendor. The full disclosure names both assisting labs and links each infrastructure interest to the lab's own announcement. `reproduce.py` names both assisting labs. No figure, table, finding, input or code behaviour changed.
- **v0.4 (8 August 2026).** No figure, table, finding or input changed. The AI-assistance disclosure moves to the front of the note, the repository README and the source ledger, and states that parts of the text were artificially generated, which is the wording the EU AI Act Article 50(4) transparency duty uses. The full note at the end is unchanged in substance. One wording change in Layer 3: the sensitivity result is now stated directly rather than summarised in a single adjective.
- **v0.3 (7 August 2026).** Bundle alignment. No figure, table or finding changed. The README was rebuilt against this note, the evidence standing of every row is now stated once in a single table, and the Layer 3 band is reported with its sensitivity rather than as a result that holds regardless of its inputs.
- **v0.2 (7 August 2026).** Added Layer 1b, the FY2025 re-base with capacity and peaking held constant. Re-tagged Microsoft Wisconsin as planning rather than measured, taking the planning rows to three across three operators.
- **v0 (published 12 July 2026, note dated 11 July, record 10.5281/zenodo.21318961).** First public version: the WCI reproduced and opened, the hydropower coupling, and the relocation ledger.
