# SQL analysis layer for the AI Data-Centre Water Tracker

This guide accompanies an AI-assisted research article. The article records the models and harnesses used.

The shaping half of a small BI project over the tracker's site data: filter, group,
rank and split the sites in SQL, then present the same splits in a dashboard. This
folder holds the SQL layer; it runs locally with no server. A Power BI presentation
layer is built on the same table separately.

## Data

`ai_water_sites.csv` contains 10 data-centre sites derived from the tracker's [site table](../sites.csv),
with the Water Consumption Impact index (`WCI`), cooling type, grid region, a
`Status` flag for the standing of each figure, and the hydropower-coupling fields. Figures come
from operator environmental reports and public reservoir data; see [source ledger](../SOURCES.md).

## Run it

```
python3 -m pip install --user duckdb
python3 run_queries.py
```

Or open the queries directly in the DuckDB CLI:

```
duckdb
.read queries.sql
```

Each query reads the CSV in place, so there is no import step.

## What the queries show (`queries.sql`)

1. Average WCI per operator without the planning rows, for operators with two or more sites (`GROUP BY` / `HAVING`).
2. Primary-verified sites ranked by WCI (filtering + sort).
3. Each site ranked within its operator, top two per operator, with its status (`RANK() OVER (PARTITION BY ...)`).
4. Water demand in three groups: primary-verified, secondary estimate and planning only (`CASE` bucketing).
5. Hydro-coupled sites: water use that also draws on a dammed reservoir.

## Method note

For ten rows a single flat table is correct; a growing dataset would split operator and
site into dimension tables (a star schema). Queries 1 and 2 and the dashboard's
average and total leave the planning rows out. Queries 3 and 4 show them, marked as such.

Licensed CC BY 4.0, consistent with the rest of the tracker.

## Verification

The companion dataset can be checked against `../sites.csv` and the source ledger. The bundled tests compare every figure and label of the ten rows with the tracker, and run queries 1 and 4 in SQLite.

## AI assistance, conflicts and limitations

The accompanying article was prepared with AI assistance from Anthropic, OpenAI and Google. The providers have commercial interests in data-centre infrastructure. The dashboard uses the article’s reported inputs and modelling assumptions. Errors may remain in the data or code.
