# Altair prototype (history)

Earlier prototype of the dashboard, built with Altair/Vega-Lite. It is kept as history and is **not** the
final product (the final system is the D3 dashboard in `web/`).

- `build_prototype.py`: builds `dashboard_prototype.html`. It was written for the old folder layout
  (`canasta_raw/`, `processed/` at the repository root), so it does not run as-is after the restructure.
- `notebooks/`: Colab notebooks v1–v4 of the proposal data pipeline (outputs cleared).
- `data/`: outputs of the old pipeline that the new one replaces (`employment_rates_tidy.csv`, from 2007
  onwards, and `city_income_vs_basket.csv`).

Known limits of this prototype: `city_income_vs_basket.csv` compares one month of income (May 2026) with the
August 2026 basket (new CFBC method). This is replaced in the new pipeline by quarterly city medians against
the mean city basket of the same quarter.
