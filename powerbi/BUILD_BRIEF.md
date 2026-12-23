# Power BI dashboard guide

This guide accompanies an AI-assisted research article. The article records the models and harnesses used.

Import `ai_water_sites.csv` into Power BI Desktop. Set WaterDemand_ML_d, Capacity_ML_d, WCI, WUE_L_per_kWh, EWIF_lo and EWIF_hi to decimal numbers. Keep the site, location and classification fields as text.

## Measures

Create the following measures in the imported table. Display the proportion of primary-verified sites as a percentage.

```dax
Total Sites = COUNTROWS('ai_water_sites')
Operators = DISTINCTCOUNT('ai_water_sites'[Operator])
Primary Verified = CALCULATE([Total Sites], 'ai_water_sites'[Status] = "Primary-verified")
Planning Only = CALCULATE([Total Sites], 'ai_water_sites'[Status] = "Planning, not measured")
% Primary Verified = DIVIDE([Primary Verified], [Total Sites])
Avg WCI = CALCULATE(AVERAGE('ai_water_sites'[WCI]), KEEPFILTERS('ai_water_sites'[Status] <> "Planning, not measured"))
Total Water Demand (ML/d) = CALCULATE(SUM('ai_water_sites'[WaterDemand_ML_d]), KEEPFILTERS('ai_water_sites'[Status] <> "Planning, not measured"))
Hydro-Coupled Sites = CALCULATE([Total Sites], 'ai_water_sites'[HydroCoupled] = "Yes")
```

The average and the total leave out the three planning rows, so in a table by Status the planning group stays blank. They keep Memphis, which is a secondary estimate and not a measurement.

## Dashboard

A site map and a table by operator show the distribution of WCI values. Use the evidence status to distinguish operator-reported water use from estimates. A separate view of hydro-coupled sites links observed water supply to the regional hydropower discussion in the article.

## Verification

Compare the site counts and evidence-status groups with the shipped CSV and the companion SQL queries. The Power BI visuals are a guide for reproducing a view of the data. The paper’s index is calculated in the main Python script.

## AI assistance, conflicts and limitations

The accompanying article was prepared with AI assistance from Anthropic, OpenAI and Google. The providers have commercial interests in data-centre infrastructure. The dashboard uses the article’s reported inputs and modelling assumptions. Errors may remain in the data or code.
