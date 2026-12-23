#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reproduce.py - open, reproducible referee for data-centre water burden.

Rebuilds Akinade et al.'s Water Consumption Impact index (WCI) from public per-site
inputs and ships the code the framework paper (arXiv 2606.21760) does not.

    WCI = C_peak / K = (W/K) * r * PF

    W  = average daily withdrawal            (ML/d)
    K  = host utility max deliverable capacity (ML/d)
    r  = consumptive ratio (fraction evaporated)
    PF = peaking factor (peak-day / average-day)

Layer 1  recompute WCI from components and CHECK it against the value the
         source reported (stated_WCI). A row whose recomputed WCI disagrees
         with the stated value beyond tolerance is FLAGGED: it is the first
         thing to verify against a primary source, not a number to trust.
Layer 2  flag sites double-coupled to a reservoir-fed grid (water + hydropower),
         where the same drought that lowers the reservoir also cuts hydropower.
         A possible regional price mechanism. No price record is used.
Layer 3  the relocation ledger: split each site's water footprint into ON-SITE
         (cooling) and OFF-SITE (the water the grid electricity carries), to show
         that "closed-loop = near-zero water" RELOCATES water off-site, it does
         not remove it. Per unit of IT energy:
             on-site  = WUE               (L/kWh, ~1.8 evaporative, ~0.2 closed-loop)
             off-site = PUE * EWIF         (L/kWh, EWIF = grid electricity-water factor)
             off-site share = off / (on + off)      [independent of absolute energy]
         EWIF is a grid-average BAND, not a per-DC meter (EWIF as Siddik et al. 2021
         define it; the numerical bands are this tracker's class assumptions per grid
         region, SOURCES.md).
         WUE by cooling class is an estimate. So Layer 3
         is a reproducible band + mechanism, never a metered per-site litre count.

Bands, not point numbers: r and PF are ranges in reality; a single figure is a
convenience, the decomposition is the honest output. Stdlib only.

Usage:
    python3 reproduce.py                 # read sites.csv, print the table
    python3 reproduce.py --tol 0.03      # tighten the reproduction tolerance (rel.)
    python3 reproduce.py --csv other.csv

Exit code is 1 whenever a row is flagged, and whenever a row lacks its cited WCI or an
input: such a row is listed apart, is not compared and never counts as reproduced. On the
seed as shipped one row is flagged: Henderson, at 21 per cent, because Akinade et al.
print its WCI as 0.002, to one significant figure, and the recomputed value is 0.0016.

AI assistance for the current release includes OpenAI Codex. Earlier editions credit
Anthropic Opus 4.8 to 5.0 and OpenAI GPT-5.6 Sol. The accompanying article gives
the model and harness versions, data sources and limits of the calculations.
"""
import argparse
import csv
from pathlib import Path
import sys

DEFAULT_TOL = 0.05  # 5% relative: within here we call the row "reproduced"
PUE_DEFAULT = 1.2   # power usage effectiveness: total facility energy / IT energy


def wci(W, K, r, PF):
    """WCI = (W/K) * r * PF. Returns None if an input is missing or capacity is zero."""
    if None in (W, K, r, PF) or K == 0:
        return None
    return (W / K) * r * PF


def show(value):
    """Three decimals, or two significant figures below 0.1, so that 0.0016 does not read 0.002."""
    return "%.2g" % value if 0 < value < 0.1 else "%.3f" % value


def rounds_to(calc, printed):
    """True if calc, rounded to the decimals the source prints, is the printed value."""
    decimals = len(printed.partition(".")[2])
    return round(calc, decimals) == float(printed)


def offsite_share(WUE, EWIF, PUE=PUE_DEFAULT):
    """Layer 3: fraction of the water footprint that sits OFF-SITE (carried by
    the grid electricity), per unit of IT energy. Independent of absolute energy:
        on-site  = WUE            (L/kWh)
        off-site = PUE * EWIF     (L/kWh)
        share    = off-site / (on-site + off-site)
    Returns None if inputs are missing."""
    if WUE is None or EWIF is None:
        return None
    off = PUE * EWIF
    total = WUE + off
    if total == 0:
        return None
    return off / total


def rel_gap(a, b):
    """Relative gap of a vs reference b; None if b missing/zero."""
    if b in (None, 0):
        return None
    return abs(a - b) / b


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(row, key):
    v = (row.get(key) or "").strip()
    if v == "":
        return None
    return float(v)


def print_source_splits(site_table, sites):
    """Report changes in potable and reclaimed withdrawals where both years are supplied."""
    evidence_path = Path(site_table).with_name("water_source_evidence.csv")
    if not evidence_path.is_file():
        return
    selected = {(row.get("operator"), row.get("location")) for row in sites}
    for row in load(evidence_path):
        identity = (row.get("operator"), row.get("location"))
        if identity not in selected:
            continue
        for label, decimals in (("potable", 0), ("reclaimed", 1)):
            before = num(row, label + "_2024_Mgal")
            after = num(row, label + "_2025_Mgal")
            if before is None or before <= 0 or after is None or after < 0:
                continue
            change = (after / before - 1) * 100
            print(f"{identity[0]}, {identity[1]}: {label} withdrawal "
                  f"{before:g} to {after:g} million gallons ({change:+.{decimals}f}%)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reproduce Akinade et al. WCI, open.")
    ap.add_argument("--csv", default="sites.csv")
    ap.add_argument("--tol", type=float, default=DEFAULT_TOL,
                    help="relative tolerance for the reproduction check")
    args = ap.parse_args(argv)

    rows = load(args.csv)
    flagged, coupled, computed, compared, no_cite, no_input = [], [], [], [], [], []

    hdr = ("operator", "location", "W/K", "r", "PF",
           "WCI(calc)", "WCI(cited)", "gap", "check", "coupling")
    widths = (10, 20, 6, 6, 5, 9, 9, 6, 7, 22)
    line = "  ".join(h.ljust(w) for h, w in zip(hdr, widths))
    print(line)
    print("-" * len(line))

    for row in rows:
        W, K = num(row, "W_d_ML_d"), num(row, "K_ML_d")
        r, PF = num(row, "r"), num(row, "PF")
        stated = num(row, "stated_WCI")

        calc = wci(W, K, r, PF)
        if calc is None:
            # Listed apart like a row without its cited value: the run did not check it.
            check = "NO-INPUT"
            no_input.append(row)
        else:
            computed.append(calc)
            gap = rel_gap(calc, stated)
            if stated is None:
                # No cited value: listed apart, never compared and never counted as
                # reproduced, and the run exits non-zero (a seed row carries its cited WCI).
                check = "no-cite"
                no_cite.append(row)
            elif gap is not None and gap <= args.tol:
                check = "ok"
                compared.append(row)
            else:
                check = "FLAG"
                compared.append(row)
                flagged.append((row, calc, stated, gap))

        # Planning/non-operational rows: WCI is a reserved-capacity figure, not
        # a measurement. Mark it so it is never read as a measured value.
        tier = (row.get("motive_tier") or "").strip().lower()
        if tier.startswith("planning") and calc is not None:
            check = "PLANNING"

        # Layer 2: reservoir-fed grid double-coupling
        dc = (row.get("double_coupled_candidate") or "").strip()
        if dc.upper().startswith("Y"):
            res = (row.get("reservoir") or "?").strip()
            dam = (row.get("dam") or "?").strip()
            coupling = "water+hydro:%s/%s" % (res, dam)
            coupled.append(row)
        else:
            coupling = "water-only"

        gap = rel_gap(calc, stated) if calc is not None else None
        cells = (
            (row.get("operator") or "")[:10],
            (row.get("location") or "")[:20],
            "%.3f" % (W / K) if (W and K) else "-",
            "%.3f" % r if r is not None else "-",
            "%.2f" % PF if PF is not None else "-",
            show(calc) if calc is not None else "-",
            show(stated) if stated is not None else "-",
            "%.1f%%" % (gap * 100) if gap is not None else "-",
            check,
            coupling,
        )
        print("  ".join(str(c).ljust(w) for c, w in zip(cells, widths)))

    print("-" * len(line))
    if computed:
        print("WCI range across %d computed sites: %s - %s"
              % (len(computed), show(min(computed)), show(max(computed))))
    print("Reproduced within %.0f%%: %d of %d compared rows (a compared row carries "
          "a cited WCI)" % (args.tol * 100, len(compared) - len(flagged), len(compared)))
    print("Rows with no cited WCI, not compared: %s"
          % (", ".join("%s %s" % (row.get("operator"), row.get("location"))
                       for row in no_cite) or "none"))
    if no_input:
        print("Rows with a missing input, not checked: %s"
              % ", ".join("%s %s" % (row.get("operator"), row.get("location"))
                          for row in no_input))

    # Layer 1b: vintage movement. Layer 1 above reproduces Akinade et al. against the FY2024
    # inputs they used, and stays on FY2024 for that reason. This layer recomputes the same
    # index on FY2025 inputs from the operator's own report and reports the change. Only
    # rows carrying W_d_2025_ML_d participate. Rows tagged planning_not_measured are
    # excluded from both ranges, which are taken over the non-planning set (SOURCES.md,
    # "The sets, named once").
    #
    # A non-planning row with no FY2025 figure is held at its FY2024 value in the FY2025
    # range rather than dropped, so both ranges cover the same set of sites. Only the
    # six Google rows are actually re-based; for xAI Memphis no FY2025 figure was found in
    # the sources this tracker holds, and it is carried forward. The count of re-based rows
    # is printed below so the FY2025 range is not read as seven fresh values.
    moved, meas_24, meas_25 = [], [], []
    for row in rows:
        K, PF = num(row, "K_ML_d"), num(row, "PF")
        w24, r24 = num(row, "W_d_ML_d"), num(row, "r")
        c24 = wci(w24, K, r24, PF)
        planning = (row.get("motive_tier") or "").strip().lower().startswith("planning")
        w25, r25 = num(row, "W_d_2025_ML_d"), num(row, "r_2025")
        c25 = wci(w25, K, r25, PF) if w25 and r25 else None
        if c24 is not None and not planning:
            meas_24.append(c24)
            meas_25.append(c25 if c25 is not None else c24)
        if c25 is not None and c24:
            moved.append((row, c24, c25, c25 / c24 - 1))

    if moved:
        print("\nLAYER 1b - VINTAGE MOVEMENT (FY2024 -> FY2025, operator reports; K and PF "
              "held constant, so the change is withdrawal and consumptive ratio only):")
        print("  %-9s %-18s %8s %8s %8s" % ("operator", "location", "WCI'24", "WCI'25", "change"))
        for row, a, b, d in moved:
            print("  %-9s %-18s %8s %8s %+7.1f%%"
                  % (row.get("operator"), row.get("location"), show(a), show(b), d * 100))
        print("  non-planning set, %d rows (planning rows excluded from both years; "
              "SOURCES.md names the sets):" % len(meas_24))
        print("    FY2024 range %s - %s" % (show(min(meas_24)), show(max(meas_24))))
        print("    FY2025 range %s - %s  (%d of %d rows re-based on FY2025 reports; "
              "the rest are held at FY2024)"
              % (show(min(meas_25)), show(max(meas_25)), len(moved), len(meas_24)))
        print("  -> the index is recomputed on the operator's own later report, not on a "
              "revised estimate; this movement is computed from the FY2025 inputs as "
              "printed and is not checked against any source.")

    if flagged:
        print("\nFLAGGED (recomputed WCI disagrees with cited value -> verify "
              "against a PRIMARY source before trusting):")
        for row, calc, stated, gap in flagged:
            note = ("; the cited value is rounded, and %s rounds to it" % show(calc)
                    if rounds_to(calc, row["stated_WCI"].strip()) else "")
            print("  - %-9s %-18s calc=%s cited=%s (%.0f%% off%s)"
                  % (row.get("operator"), row.get("location"),
                     show(calc), show(stated), (gap or 0) * 100, note))

    if coupled:
        print("\nDOUBLE-COUPLED (water + hydropower; same drought lowers reservoir "
              "and cuts hydropower). A regional power-price response is a possible "
              "mechanism. No price record is used. Henderson reservoir and capacity projections use "
              "retained USBR records. The Dalles has a bound gauge identity and "
              "location. See SOURCES.md.")
        for row in coupled:
            dc = (row.get("double_coupled_candidate") or "").strip()
            tag = "ASSERTED (primary)" if dc.upper().startswith(
                ("Y_PRIMARY", "Y_SOURCE")) else "candidate [verify]"
            print("  - %-9s %-18s reservoir=%s dam=%s  %s"
                  % (row.get("operator"), row.get("location"),
                     row.get("reservoir") or "?", row.get("dam") or "?", tag))

    # Layer 3: the relocation ledger. Off-site share = PUE*EWIF / (WUE + PUE*EWIF),
    # reported as a band across the per-grid EWIF low/high. The finding is the
    # POINT: even evaporative sites relocate much of the footprint off-site, and
    # "closed-loop = near-zero water" relocates almost all of it, it does not
    # remove it. Bands, not metered litres.
    l3 = []
    for row in rows:
        WUE = num(row, "WUE_L_per_kWh")
        elo, ehi = num(row, "EWIF_lo"), num(row, "EWIF_hi")
        if None in (WUE, elo, ehi):
            continue
        s_lo = offsite_share(WUE, elo)
        s_hi = offsite_share(WUE, ehi)
        l3.append((row, WUE, elo, ehi, min(s_lo, s_hi), max(s_lo, s_hi)))

    if l3:
        print("\nLAYER 3 - RELOCATION LEDGER (water RELOCATED off-site, not removed; "
              "off-site share = PUE*EWIF / (WUE + PUE*EWIF), PUE=%.1f; EWIF as Siddik "
              "et al. 2021 define it; the bands are this tracker's class assumptions, a "
              "GRID-AVERAGE BOUND, not a per-DC meter):"
              % PUE_DEFAULT)
        hdr3 = ("operator", "location", "cooling", "WUE", "EWIF band",
                "off-site share")
        w3 = (10, 20, 12, 5, 12, 16)
        print("  " + "  ".join(h.ljust(w) for h, w in zip(hdr3, w3)))
        for row, WUE, elo, ehi, s_lo, s_hi in l3:
            cells = (
                (row.get("operator") or "")[:10],
                (row.get("location") or "")[:20],
                (row.get("cooling") or "?")[:12],
                "%.1f" % WUE,
                "%.1f-%.1f" % (elo, ehi),
                "%.0f-%.0f%%" % (s_lo * 100, s_hi * 100),
            )
            print("  " + "  ".join(str(c).ljust(w) for c, w in zip(cells, w3)))
        ev = [x for x in l3 if (x[0].get("cooling") or "").startswith("evap")]
        cl = [x for x in l3 if (x[0].get("cooling") or "").startswith("closed")]
        if ev:
            print("  -> evaporative sites relocate %.0f-%.0f%% of the footprint "
                  "off-site (to the grid's water)."
                  % (min(x[4] for x in ev) * 100, max(x[5] for x in ev) * 100))
        if cl:
            print("  -> closed-loop sites relocate %.0f-%.0f%% off-site: on-site "
                  "water drops toward zero, the footprint MOVES, it does not vanish."
                  % (min(x[4] for x in cl) * 100, max(x[5] for x in cl) * 100))

    if no_cite:
        print()
        print("NO CITED WCI (not compared; the run fails until each row carries its "
              "cited value):")
        for row in no_cite:
            print("  - %-9s %-18s" % (row.get("operator"), row.get("location")))

    print_source_splits(args.csv, rows)
    return 1 if (flagged or no_cite or no_input) else 0


if __name__ == "__main__":
    sys.exit(main())
