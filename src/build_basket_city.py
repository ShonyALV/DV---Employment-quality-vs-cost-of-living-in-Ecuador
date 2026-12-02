"""View D: monthly cost of the basic family basket (Canasta Familiar Básica, CFB) by city and spending group.

Input : data/raw/canasta/4.Ipc_canastabasica_nacional_ciudades_<mes>_<año>.(zip|rar)   (INEC, CC BY 4.0)
        Each archive holds one CSV per city/region with the column "Costo Actual en Dólares".
Output: data/processed/basket_by_city_monthly.csv   date, city, group, cost_usd
            group = Food and beverages | Housing | Clothing | Miscellaneous | Total
        data/processed/qa/basket_city_qa.json        checks and missing months

Checks (CLAUDE.md §5):
  * the four groups add up to TOTAL (±0.05 USD) in every city and month;
  * the month written inside each CSV matches the month in the archive name;
  * missing months are reported, never interpolated.

Run:  python -m src.build_basket_city
"""
from __future__ import annotations

import csv
import io
import re
import tempfile
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.common import (BASKET_RAW, CITIES, END, MONTHS, PROCESSED, QA, SPANISH_MONTH_ABBR, SPANISH_MONTHS,
                        START, extract, norm, read_text, write_csv, write_json)

ARCHIVE_RE = re.compile(r"4\.Ipc_canastabasica_nacional_ciudades_([a-z]+)_(\d{4})", re.I)

# INEC group label (normalised) -> English label used in the dashboard
GROUPS = {
    "TOTAL": "Total",
    "ALIMENTOS Y BEBIDAS": "Food and beverages",
    "VIVIENDA": "Housing",
    "INDUMENTARIA": "Clothing",
    "MISCELANEOS": "Miscellaneous",
}
PARTS = ["Food and beverages", "Housing", "Clothing", "Miscellaneous"]
SUM_TOLERANCE = 0.05
COST_COLUMN = "COSTO ACTUAL EN DOLARES"


def archive_month(path: Path) -> pd.Timestamp:
    """'..._ciudades_abr_2026.zip' -> 2026-04-01."""
    m = ARCHIVE_RE.search(path.name)
    if not m:
        raise ValueError(f"Unexpected archive name: {path.name}")
    return pd.Timestamp(year=int(m.group(2)), month=SPANISH_MONTH_ABBR[m.group(1).lower()], day=1)


def parse_city_csv(text: str) -> dict:
    """Parse one INEC city CSV.

    Returns {'place': 'QUITO', 'month': Timestamp or None, 'costs': {'Total': 865.22, ...}}.
    The file has a free-text header (city name, title, month such as 'ABRIL 2026'), then a table whose
    column 'Costo Actual en Dólares' holds the cost of each group and subgroup.
    """
    rows = list(csv.reader(io.StringIO(text)))
    place, month, cost_col, costs = None, None, None, {}
    for row in rows:
        cells = [c.strip() for c in row]
        first = norm(cells[0]) if cells else ""
        if place is None and first and not first.startswith("CANASTA"):
            place = first                                   # first non-empty cell = place name
        m = re.fullmatch(r"([A-Z]+) (\d{4})", first)
        if month is None and m and m.group(1) in SPANISH_MONTHS:
            month = pd.Timestamp(year=int(m.group(2)), month=SPANISH_MONTHS[m.group(1)], day=1)
        normed = [norm(c) for c in cells]
        if cost_col is None and COST_COLUMN in normed:
            cost_col = normed.index(COST_COLUMN)
            continue
        if cost_col is not None and len(cells) > cost_col and len(cells) > 1:
            label = norm(cells[1])
            if label in GROUPS and GROUPS[label] not in costs:
                costs[GROUPS[label]] = float(cells[cost_col].replace(",", ""))
    if cost_col is None:
        raise ValueError(f"Column 'Costo Actual en Dólares' not found ({place})")
    return {"place": place, "month": month, "costs": costs}


@lru_cache(maxsize=1)
def parse_all() -> pd.DataFrame:
    """Parse every monthly archive. Returns long data for all places (cities, regions, NACIONAL).

    Columns: date, place, group, cost_usd, archive, month_in_file.
    """
    records = []
    archives = sorted(p for p in BASKET_RAW.iterdir() if ARCHIVE_RE.search(p.name))
    for archive in archives:
        month = archive_month(archive)
        with tempfile.TemporaryDirectory() as tmp:
            extract(archive, Path(tmp))
            csvs = [p for p in Path(tmp).rglob("*.csv") if norm(p.stem) != "CONTENIDO"]
            for path in csvs:
                parsed = parse_city_csv(read_text(path))
                for group, cost in parsed["costs"].items():
                    records.append({"date": month, "place": parsed["place"], "group": group, "cost_usd": cost,
                                    "archive": archive.name, "month_in_file": parsed["month"]})
    return pd.DataFrame(records)


def build() -> pd.DataFrame:
    print("View D - basket by city and spending group")
    allp = parse_all()
    qa: dict = {"source": "data/raw/canasta/4.Ipc_canastabasica_nacional_ciudades_<mes>_<año>",
                "archives_read": int(allp.archive.nunique())}

    # Check 1: the month written inside each CSV equals the month of the archive name.
    mism = allp[allp.month_in_file != allp.date][["archive", "place", "month_in_file"]].drop_duplicates()
    qa["month_mismatches"] = mism.astype(str).to_dict("records")

    city_names = {norm(c): c for c in CITIES}
    df = allp[allp.place.isin(city_names)].copy()
    df["city"] = df.place.map(city_names)
    df = df[(df.date >= START) & (df.date <= END)]

    # Check 2: the four groups add up to TOTAL.
    wide = df.pivot_table(index=["date", "city"], columns="group", values="cost_usd", aggfunc="first")
    missing_groups = wide[wide[PARTS + ["Total"]].isna().any(axis=1)]
    diff = (wide[PARTS].sum(axis=1) - wide["Total"]).abs()
    qa["sum_check"] = {"tolerance_usd": SUM_TOLERANCE, "max_abs_diff_usd": round(float(diff.max()), 4),
                       "failures": [{"date": str(d.date()), "city": c, "diff": round(float(v), 4)}
                                    for (d, c), v in diff[diff > SUM_TOLERANCE].items()],
                       "rows_with_missing_groups": [f"{d.date()} {c}" for d, c in missing_groups.index]}

    # Check 3: months of the study period without data (reported, never interpolated).
    found = set(df.date.unique())
    qa["months_expected"] = len(MONTHS)
    qa["months_found"] = len(found)
    qa["months_missing"] = [m.strftime("%Y-%m") for m in MONTHS if m not in found]
    per_month = df.groupby("date").city.nunique()
    qa["months_with_fewer_than_5_cities"] = [d.strftime("%Y-%m") for d, n in per_month.items() if n < len(CITIES)]

    out = (df[["date", "city", "group", "cost_usd"]]
           .sort_values(["date", "city", "group"]).reset_index(drop=True))
    out["date"] = out.date.dt.strftime("%Y-%m-%d")
    write_csv(out, PROCESSED / "basket_by_city_monthly.csv")
    write_json(qa, QA / "basket_city_qa.json")

    print(f"  months found {qa['months_found']}/{qa['months_expected']}; missing: {qa['months_missing'] or 'none'}")
    print(f"  sum check max |diff| = {qa['sum_check']['max_abs_diff_usd']} USD; "
          f"failures: {len(qa['sum_check']['failures'])}; month mismatches: {len(qa['month_mismatches'])}")
    if qa["sum_check"]["failures"] or qa["month_mismatches"] or qa["sum_check"]["rows_with_missing_groups"]:
        raise SystemExit("Basket checks failed: see data/processed/qa/basket_city_qa.json")
    return out


if __name__ == "__main__":
    build()
