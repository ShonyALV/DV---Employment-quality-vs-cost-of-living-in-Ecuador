# Project status

_Last updated: 2026-12-02 (phase 1)._

## Done

- **Phase 0 – Inventory.** Files listed; duplicates, conflicts and gaps identified.
- **Phase 1 – Repository setup.**
  - ENEMDU person-level microdata moved **outside** the repository (local folder referenced by `ENEMDU_DIR`).
    This included a file named `2022_I_trimestre_Tabulados_...zip` that actually contained microdata.
  - New structure: `data/raw/` (gitignored), `data/processed/`, `paper/`, `prototypes/altair/`, `docs/`.
  - `.gitignore` with microdata patterns, raw archives, LaTeX build files and caches.
  - README skeleton, `DATA_NOTICE.md` (INEC, CC BY 4.0), MIT `LICENSE` for the code.

## In progress

- Phase 2 – data pipeline.

## Pending

- **Phase 2 – Pipeline (`src/`, tests).**
  - View D: rebuild `basket_by_city_monthly.csv`. The current file misses 13 months (Nov 2022 and all of 2023)
    because the RAR archives were not opened. Of those, only **May 2023** is truly missing in the raw files.
  - View B: trim `basket_vs_sbu_monthly.csv` to Sep 2020 – Apr 2026 (it currently includes 2 months of the
    new CFBC method); verify minimum wage (SBU) values against official sources.
  - View A: trim `employment_rates_tidy.csv` to the common period; re-check against `2. Tasas.csv`.
  - View C: quarterly weighted medians by city. `city_income_vs_basket.csv` is a **placeholder that breaks
    the data rules** (May 2026 income vs. Aug 2026 CFBC basket) and must be replaced.
- **Phase 3 – D3 dashboard (`web/`).**
- **Phase 4 – Evaluation protocol.**
- **Phase 5 – Paper and final deliverables.** Draft is `paper/paper_main.tex` (Overleaf skeleton with
  `\todo`/`\unv` markers); the submitted progress report is kept in `docs/progress_report/`.

## UNVERIFIED / open data issues

- **Quarterly ENEMDU microdata for View C are not available yet.** Locally there are only:
  May 2026 (monthly, outside the period) and I-2022 (quarterly). Needed: IV-2020 to I-2026.
- Quarterly *tabulados* (aggregates) available: 2021 I, III, IV; 2022 II–IV; 2023 I–IV; 2024 I–IV;
  2025 I–IV; 2026 I. Missing: IV-2020, II-2021, I-2022 tabulados. Whether they contain city-level income
  is UNVERIFIED (to check in phase 2).
- Minimum wage (SBU) values 2020–2026 come from press reports: UNVERIFIED.
- Whether the basket refers to a household of a given size (household vs. worker income): UNVERIFIED.
