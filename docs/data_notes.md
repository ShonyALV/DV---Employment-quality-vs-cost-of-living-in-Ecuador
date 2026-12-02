# Data notes

How each file in `data/processed/` is built, where every number comes from, and what is known to be missing.
All sources are INEC open data (CC BY 4.0) unless stated otherwise. Study period: **Sep 2020 – Apr 2026**.

Rebuild everything with `python -m src.build_all` (View C needs `ENEMDU_DIR`; see the README).
Quality reports are written to `data/processed/qa/`.

## View A – `employment_rates_monthly.csv`

| Column | Meaning |
|---|---|
| `date` | first day of the month |
| `group` | National, Urban, Rural, Men, Women |
| `indicator` | 14 ENEMDU indicators, translated from INEC labels (see `src/build_employment.py`) |
| `value_pct` | % of the labour force (PEA), as published by INEC (one decimal) |
| `inec_recalculated` | `true` for Sep 2020 – May 2021, the months INEC recalculated |

- **Source:** `202604_Tabulados_Mercado_Laboral_CSV/2. Tasas.csv` (ENEMDU tabulados, up to Apr 2026).
- **Composition used in the stacked area:** Adequate + Underemployment + Other non-full + Unpaid +
  Unclassified + Unemployment = 100 % of the labour force. Checked for every month and group: the components
  add up to the global employment rate within 0.2 pp, and employment + unemployment = 100 exactly
  (`qa/employment_qa.json`).
- **Blank cell:** INEC's file leaves *Unclassified employment, Rural, Jul 2025* empty. It is kept missing,
  not filled. By the identity above it would be 0.0.
- **Recalculation:** INEC recalculated labour indicators from Sep 2020 to May 2021 to restore comparability
  after the pandemic changes to sample and weights (INEC, ecuadorencifras.gob.ec; checked by web search on
  2026-12-02). INEC also states that Sep 2021 is the first month allowing a year-on-year comparison.
- The label `ENEMDU*` that INEC puts on every month since Sep 2020 is not explained in the CSV or Excel files:
  its exact meaning is **UNVERIFIED**, so it is not used.

## View B – `basket_vs_sbu_monthly.csv`

| Column | Meaning |
|---|---|
| `basket_usd` | national cost of the basic family basket (Canasta Familiar Básica, old CFB method) |
| `sbu_usd` | unified basic wage (Salario Básico Unificado) of that year |
| `sbu_to_basket` | `sbu_usd / basket_usd` |
| `inec_family_income_usd` | INEC's theoretical income of the reference household (context only; blank for Apr 2026) |
| `basket_source` | file each value comes from |

- **Basket, Sep 2020 – Mar 2026:** `Tabulados_Canastas_CSV.zip → 2.Ipc_serie_historicacanasta_basica_mar_2026
  → SERIE BÁSICA.csv`, column "COSTO CANASTA BÁSICA (dólares)".
- **Basket, Apr 2026:** `4.Ipc_canastabasica_nacional_ciudades_abr_2026 → 1. NACIONAL.csv`, row TOTAL,
  column "Costo Actual en Dólares".
- **Cross-check:** for the 66 months present in both sources the values are identical (`qa/basket_sbu_qa.json`).
- **Reference household:** the header of every basket file says the basket is for "a household of four members
  with 1.60 earners of the unified basic wage" (*Hogar tipo de cuatro miembros con 1,60 perceptores*).
- **SBU:** `data/reference/minimum_wage_sbu.csv` lists each year's value with its legal basis and source URL.
  2022–2026 are backed by Ministry of Labour agreements; 2020 and 2021 amounts are confirmed by press
  reports, but the agreement numbers are **UNVERIFIED**.

## View D – `basket_by_city_monthly.csv`

| Column | Meaning |
|---|---|
| `city` | Quito, Guayaquil, Cuenca, Machala, Ambato |
| `group` | Food and beverages, Housing, Clothing, Miscellaneous, Total |
| `cost_usd` | column "Costo Actual en Dólares" of each city file |

- **Source:** `data/raw/canasta/4.Ipc_canastabasica_nacional_ciudades_<mes>_<año>` (one archive per month;
  38 of them are RAR, detected by magic bytes).
- **Checks** (`qa/basket_city_qa.json`): the four groups add up to TOTAL in every city and month (max
  difference 0.02 USD, tolerance 0.05); the month written inside every CSV matches the archive name.
- **Missing month:** **May 2023** — there is no archive for it. It is not interpolated; the dashboard must
  show it as a gap. (View B is not affected: the national series has May 2023.)
- Group names are our English translations of INEC's labels (ALIMENTOS Y BEBIDAS, VIVIENDA, INDUMENTARIA,
  MISCELÁNEOS).

## View C – `city_income_quarterly.csv`

| Column | Meaning |
|---|---|
| `quarter`, `quarter_start` | e.g. `2025-Q4`, `2025-10-01` |
| `households_n` | households used (unweighted sample size) |
| `households_excluded_no_answer_n` | households dropped because a worker did not report income |
| `median_hh_labour_income_usd` | weighted median of household labour income |
| `basket_mean_usd`, `basket_months_n` | mean city basket TOTAL over the months of the quarter that exist |
| `income_to_basket` | median income / basket (1.0 = the median household covers the basket) |
| `households_covering_basket_pct` | weighted % of households whose labour income ≥ the basket |
| `low_sample` | `true` if fewer than 100 households (none so far) |

- **Source:** ENEMDU quarterly microdata ("BDD datos abiertos", person file), read from `ENEMDU_DIR` outside
  the repository. Only these aggregates are published.
- **City:** variable `dominio` 1–5 (INEC's self-representing city domains). The mapping was checked against
  the parish code `ciudad` and, quarter by quarter, against INEC's city tabulados.
- **Household labour income:** sum of `ingrl` of the employed members (`condact` 1–6) of each household
  (`id_hogar` within one `periodo`); households with no employed member are not included.
  `999999` = no answer → household excluded; `-1` = "spends more than earns" → counted as 0 (code meaning
  from the IHSN catalogue of ENEMDU, not from an INEC document: **UNVERIFIED**); blank → 0 (e.g. unpaid
  family workers). Weight: `fexp` of the household head (`p04` = 1).
- **Validation** (`qa/enemdu_validation_quarterly.csv`): adequate employment and unemployment rates computed
  from the microdata, national and by city, against INEC's quarterly tabulados
  (`2026_I_trimestre_Tabulados_Mercado_Laboral_CSV.zip`). 216 of 228 comparisons agree within 0.05 pp.
  The 12 comparisons for 2021-Q1 differ by up to 1.96 pp; this quarter lies inside INEC's recalculation period
  (hypothesis, **UNVERIFIED**: the public 2021-Q1 file keeps the original weights).
- **Coverage:** 18 quarters, 2021-Q3 to 2025-Q4. Not available:
  - 2020-Q4, 2021-Q2 and 2026-Q1: microdata not published on INEC's site (checked by the author);
  - 2021-Q1: the file has no household identifier (`id_hogar`, `vivienda`, `hogar`), so household income
    cannot be built. It is still used for the validation above.
- **2023-Q2** uses two basket months (Apr and Jun 2023) because May 2023 is missing.
- **Caveat for interpretation:** INEC's basket is for a four-member household with 1.60 earners; our income is
  the observed labour income of each household, whatever its size. The ratio compares a real household with a
  reference household, not like with like. The basket column "Distribución del ingreso actual" (theoretical
  income) is never used for this view.
