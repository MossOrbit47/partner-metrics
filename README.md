# Measuring European Semiconductor Import Concentration

Independent pilot study · December 2026

[Read the illustrated report](report.pdf) · [Data sources](sources.csv) · [Replication checks](test_results.py)

## When does the largest share tell a different story?

In four of fifteen year-to-year comparisons, at least one measure rose while another fell. France in 2024 illustrates why the distinction matters. The largest share rose by 0.22 percentage points, but the next two shares together fell by 1.36 points. The combined top three lost 1.14 points and HHI fell by 17.80. Germany replaced Korea, Rep. in France’s top three, so the comparison concerns ranks and their changing membership.

![Annual import concentration by country](trend.svg)

### Annual changes with opposing signs

| Reporter | Interval | CR1 (pp) | CR3 (pp) | HHI (points) |
|---|---|---:|---:|---:|
| France | 2019–20 | +1.76 | −0.30 | +51.36 |
| Germany | 2020–21 | +1.08 | −2.27 | +12.18 |
| Germany | 2022–23 | +1.35 | −1.99 | −0.61 |
| France | 2023–24 | +0.22 | −1.14 | −17.80 |

These are descriptive sign changes. The small German HHI decline in 2023 illustrates why the magnitude also matters. All five Italian transitions had consistent signs.

### How sensitive is the comparison?

| Reporter, 2024 | Largest share | Top three | HHI | HHI after two category exclusions | HHI without leading partner |
|---|---:|---:|---:|---:|---:|
| France | 31.42% | 51.56% | 1393.79 | 940.44 | 864.97 |
| Germany | 22.54% | 47.94% | 1096.42 | 980.51 | 980.51 |
| Italy | 21.44% | 50.62% | 1141.90 | 1214.12 | 1105.23 |

France ranks first under the baseline and last after excluding “Other Asia, nes” and “Unspecified” and rescaling. “Other Asia, nes” is itself France’s largest partner category. Dropping it changes the population measured. Keep both categories in the primary estimates. The exclusion test yields three mixed transitions, removing each year's leading partner yields six, and normalization alone yields four. These scenarios measure dependence on reporting choices and leading shares. They do not simulate supply disruptions.

## Replication

From the repository folder run `python analyze.py --refresh` using Python 3.10+ and curl. Then run `python test_results.py`. The source extract stays on your machine in the ignored data folder. Run `python analyze.py` for later offline calculations. The offline run regenerates metrics.csv, changes.csv and trend.svg. Run `python analyze.py --refresh` in a separate copy with curl installed to retrieve the latest data with current WITS tables. Source revisions or HTML changes can affect results. The written report describes the 19 December 2026 snapshot.

[World Bank WITS, UN Comtrade example](https://wits.worldbank.org/trade/comtrade/en/country/FRA/year/2024/tradeflow/Imports/partner/ALL/product/854211). All 18 source URLs are in sources.csv. The extract covers gross imports of monolithic integrated circuits, digital, HS 1988/92 (H0) 854211. This historical classification covers a subset of semiconductor trade. Partner labels do not identify manufacturers or fabrication sites. Prices, routing and classification conversions may influence values. Missing bilateral rows are unobserved. No missing years are imputed.

## Data dictionary

- data/imports.csv contains 2,220 observations. country is the reporter (DEU, FRA or ITA), year is the calendar year, partner is the WITS label including one World total per table, thousand_usd is current US dollars in thousands and source is the corresponding page.
- metrics.csv contains 72 rows. Each case reports the included partner count n, the original world_thousand_usd and pre-exclusion coverage_pct (partner sum divided by World, times 100). first, second and third are ranked labels. cr1_pct and cr3_pct sum the largest one or three percentage shares. hhi sums squared percentage shares on a 0–10,000 scale.
- world uses the World denominator and excludes World from partners. normalized uses the sum of listed partners. filtered removes the two labels above. omit_leader removes the top partner for each country and year. Both exclusion cases use retained totals.
- changes.csv contains 60 rows. end_year names the later year. Deltas use unrounded measures. pp denotes percentage points. mixed_signs equals one if any delta is positive and another negative.
- The script checks for duplicate labels, negative values, incomplete country-year coverage and deviations from World larger than the rounding allowance of 0.005 thousand USD per displayed value including World. The test suite checks the archived results and, when available, independently recomputes all baseline measures from the downloaded rows.

Raw WITS tables are excluded from this repository. The proposed next phase would compare mapped product codes across HS revisions.

## Research transparency

This independent project used ChatGPT and Codex for research design, code, analysis and drafting. It has not been peer reviewed. No departmental endorsement is implied. The report describes the original snapshot. A later source revision can change the results.
