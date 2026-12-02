"""View A: labour-market indicators by month and group (sex and area), Sep 2020 - Apr 2026.

Input : data/raw/inec/labour_tabulados/monthly_2026_04/202604_Tabulados_Mercado_Laboral_CSV/2. Tasas.csv
        (INEC ENEMDU tabulados, CC BY 4.0). Long format: Encuesta; Periodo; Indicador; Total; Urbana; Rural;
        Hombre; Mujer. Numbers use a decimal comma.
Output: data/processed/employment_rates_monthly.csv   date, group, indicator, value_pct, inec_recalculated
        data/processed/qa/employment_qa.json

Composition of the labour force (PEA) used in the 100% stacked area:
  Adequate + Underemployment + Other non-full + Unpaid + Unclassified = Global employment rate
  Global employment rate + Unemployment = 100
Both identities are checked within rounding (±0.3 percentage points).

Run:  python -m src.build_employment
"""
from __future__ import annotations

import re

import pandas as pd

from src.common import (END, LABOUR_MONTHLY, MONTHS, PROCESSED, QA, RECALC_END, RECALC_START,
                        SPANISH_MONTH_ABBR, START, norm, to_number, write_csv, write_json)

SOURCE = LABOUR_MONTHLY / "2. Tasas.csv"

INDICATORS = {
    "EMPLEO BRUTO (%)": "Gross employment rate",
    "EMPLEO GLOBAL (%)": "Global employment rate",
    "EMPLEO ADECUADO/PLENO (%)": "Adequate employment",
    "SUBEMPLEO (%)": "Underemployment",
    "SUBEMPLEO POR INSUFICIENCIA DE TIEMPO DE TRABAJO (%)": "Underemployment (insufficient hours)",
    "SUBEMPLEO POR INSUFICIENCIA DE INGRESOS (%)": "Underemployment (insufficient income)",
    "EMPLEO NO REMUNERADO (%)": "Unpaid employment",
    "OTRO EMPLEO NO PLENO(%)": "Other non-full employment",
    "EMPLEO NO CLASIFICADO (%)": "Unclassified employment",
    "DESEMPLEO (%)": "Unemployment",
    "DESEMPLEO ABIERTO (%)": "Open unemployment",
    "DESEMPLEO OCULTO (%)": "Hidden unemployment",
    "PARTICIPACION GLOBAL (%)": "Global participation rate",
    "PARTICIPACION BRUTA (%)": "Gross participation rate",
}
GROUP_COLUMNS = {3: "National", 4: "Urban", 5: "Rural", 6: "Men", 7: "Women"}
COMPOSITION = ["Adequate employment", "Underemployment", "Other non-full employment",
               "Unpaid employment", "Unclassified employment"]
TOLERANCE = 0.3


def parse_period(text: str) -> pd.Timestamp:
    """'sep-20', 'sept-20', 'mar15', 'dic-07' -> first day of the month."""
    m = re.fullmatch(r"([a-z]+)\.?-?(\d{2})", text.strip().lower())
    if not m:
        raise ValueError(f"Unexpected period: {text!r}")
    return pd.Timestamp(year=2000 + int(m.group(2)), month=SPANISH_MONTH_ABBR[m.group(1)], day=1)


def build() -> pd.DataFrame:
    print("View A - employment composition")
    raw = pd.read_csv(SOURCE, sep=";", encoding="cp1252", header=None, dtype=str, skiprows=3)
    raw = raw[raw[0].fillna("").str.startswith("ENEMDU")]
    raw["date"] = raw[1].map(parse_period)
    raw["indicator"] = raw[2].map(lambda s: INDICATORS.get(norm(s)))
    unknown = sorted(raw.loc[raw.indicator.isna(), 2].unique())
    if unknown:
        raise SystemExit(f"Unknown indicators in {SOURCE.name}: {unknown}")
    raw = raw[(raw.date >= START) & (raw.date <= END)]

    long = (raw.melt(id_vars=["date", "indicator"], value_vars=list(GROUP_COLUMNS), var_name="col",
                     value_name="raw_value")
            .assign(group=lambda d: d.col.map(GROUP_COLUMNS),
                    value_pct=lambda d: to_number(d.raw_value, decimal=",")))
    long["inec_recalculated"] = long.date.between(RECALC_START, RECALC_END)

    qa: dict = {"source": str(SOURCE.relative_to(SOURCE.parents[5])).replace("\\", "/")}
    qa["months_missing"] = [m.strftime("%Y-%m") for m in MONTHS if m not in set(long.date)]
    # Blank cells in INEC's file are kept as missing (never filled) and listed here.
    blanks = long[long.value_pct.isna()]
    qa["blank_cells_in_source"] = [f"{d:%Y-%m} {g} {i}" for d, g, i in zip(blanks.date, blanks.group, blanks.indicator)]
    wide = long.pivot_table(index=["date", "group"], columns="indicator", values="value_pct")
    comp = wide[COMPOSITION].sum(axis=1, min_count=len(COMPOSITION))   # NaN if a component is blank
    d1 = (comp - wide["Global employment rate"]).abs()
    d2 = (wide["Global employment rate"] + wide["Unemployment"] - 100).abs()
    qa["composition_check"] = {"tolerance_pp": TOLERANCE,
                               "max_abs_diff_components_vs_global_employment": round(float(d1.max()), 3),
                               "max_abs_diff_employment_plus_unemployment_vs_100": round(float(d2.max()), 3)}

    out = (long[["date", "group", "indicator", "value_pct", "inec_recalculated"]]
           .sort_values(["date", "group", "indicator"]).reset_index(drop=True))
    out["date"] = out.date.dt.strftime("%Y-%m-%d")
    write_csv(out, PROCESSED / "employment_rates_monthly.csv")
    write_json(qa, QA / "employment_qa.json")
    print(f"  months missing: {qa['months_missing'] or 'none'}; composition check: {qa['composition_check']}")
    print(f"  blank cells in source (kept missing): {qa['blank_cells_in_source'] or 'none'}")
    if qa["months_missing"] or d1.max() > TOLERANCE or d2.max() > TOLERANCE:
        raise SystemExit("Employment checks failed: see data/processed/qa/employment_qa.json")
    return out


if __name__ == "__main__":
    build()
