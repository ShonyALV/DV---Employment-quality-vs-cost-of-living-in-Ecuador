"""View B: national basket cost vs. the unified basic wage (Salario Básico Unificado, SBU), monthly.

Inputs:
  * data/raw/canasta/Tabulados_Canastas_CSV.zip -> 2.Ipc_serie_historicacanasta_basica_mar_2026.zip
    -> 'SERIE BÁSICA.csv': INEC's official national series of the old basket (CFB), up to Mar 2026.
  * Apr 2026, which is after that series ends: '1. NACIONAL.csv' (row TOTAL) of the monthly city archive
    4.Ipc_canastabasica_nacional_ciudades_abr_2026.
  * data/reference/minimum_wage_sbu.csv: SBU by year, with legal basis and source.
Output:
  data/processed/basket_vs_sbu_monthly.csv   date, basket_usd, sbu_usd, sbu_to_basket,
                                             inec_family_income_usd, basket_source
  data/processed/qa/basket_sbu_qa.json

Only the old basket (CFB) is used: the new CFBC (from Jul 2026) is a different method (CLAUDE.md §5).
inec_family_income_usd is INEC's *theoretical* income of the reference household (four members with
1.60 earners of the SBU, as stated in the header of every basket file). It is context, not observed income.

Run:  python -m src.build_basket_sbu
"""
from __future__ import annotations

import csv
import io
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

from src.build_basket_city import parse_all
from src.common import (BASKET_RAW, END, MONTHS, PROCESSED, QA, REFERENCE, SPANISH_MONTHS, START, norm,
                        write_csv, write_json)

SERIES_OUTER = "Tabulados_Canastas_CSV.zip"
SERIES_INNER = "2.Ipc_serie_historicacanasta_basica_mar_2026.zip"


def read_national_series() -> pd.DataFrame:
    """Read INEC's historical national basket series (monthly rows: month name, year, cost, income)."""
    with zipfile.ZipFile(BASKET_RAW / SERIES_OUTER) as outer:
        inner = zipfile.ZipFile(io.BytesIO(outer.read(SERIES_INNER)))
        name = next(n for n in inner.namelist() if n.lower().endswith(".csv"))
        raw = inner.read(name)
    text = raw.decode("cp1252") if b"\xc1" in raw or b"\xd3" in raw else raw.decode("utf-8-sig", "replace")
    rows = []
    for cells in csv.reader(io.StringIO(text)):
        if len(cells) < 5:
            continue
        month, year = norm(cells[1]), cells[2].strip()
        if month in SPANISH_MONTHS and year.isdigit():
            rows.append({"date": pd.Timestamp(year=int(year), month=SPANISH_MONTHS[month], day=1),
                         "basket_usd": float(cells[3].replace(",", "")),
                         "inec_family_income_usd": float(cells[4].replace(",", ""))})
    return pd.DataFrame(rows)


def build() -> pd.DataFrame:
    print("View B - national basket vs. minimum wage (SBU)")
    series = read_national_series()
    series["basket_source"] = f"INEC {SERIES_INNER} (SERIE BÁSICA)"

    # National TOTAL from the monthly city archives, used to fill months after the series and to cross-check.
    cityfiles = parse_all()
    nat = cityfiles[(cityfiles.place == "NACIONAL") & (cityfiles.group == "Total")][["date", "cost_usd", "archive"]]

    qa: dict = {}
    both = series.merge(nat, on="date")
    diff = (both.basket_usd - both.cost_usd).abs()
    qa["cross_check_series_vs_city_files"] = {"months_compared": int(len(both)),
                                              "max_abs_diff_usd": round(float(diff.max()), 4)}

    after = nat[(nat.date > series.date.max()) & (nat.date <= END)]
    extra = pd.DataFrame({"date": after.date, "basket_usd": after.cost_usd, "inec_family_income_usd": pd.NA,
                          "basket_source": "INEC " + after.archive + " (1. NACIONAL, TOTAL)"})
    df = pd.concat([series, extra], ignore_index=True)
    df = df[(df.date >= START) & (df.date <= END)].sort_values("date")

    sbu = pd.read_csv(REFERENCE / "minimum_wage_sbu.csv")
    df["sbu_usd"] = df.date.dt.year.map(dict(zip(sbu.year, sbu.sbu_usd)))
    df["sbu_to_basket"] = df.sbu_usd / df.basket_usd

    qa["months_missing"] = [m.strftime("%Y-%m") for m in MONTHS if m not in set(df.date)]
    qa["months_without_sbu"] = df[df.sbu_usd.isna()].date.dt.strftime("%Y-%m").tolist()
    qa["sources"] = df.basket_source.value_counts().to_dict()

    out = df[["date", "basket_usd", "sbu_usd", "sbu_to_basket", "inec_family_income_usd", "basket_source"]].copy()
    out["date"] = out.date.dt.strftime("%Y-%m-%d")
    write_csv(out, PROCESSED / "basket_vs_sbu_monthly.csv")
    write_json(qa, QA / "basket_sbu_qa.json")
    print(f"  months {len(out)}/{len(MONTHS)}; series vs. city files: "
          f"{qa['cross_check_series_vs_city_files']}")
    if qa["months_missing"] or qa["months_without_sbu"] or diff.max() > 0.01:
        raise SystemExit("Basket vs. SBU checks failed: see data/processed/qa/basket_sbu_qa.json")
    return out


if __name__ == "__main__":
    build()
