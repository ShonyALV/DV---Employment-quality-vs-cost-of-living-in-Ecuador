"""View C: quarterly median household labour income by city, divided by the city basket of the same quarter.

PRIVACY: ENEMDU microdata are person-level. They are read from $ENEMDU_DIR (outside the repository) and
only aggregates are written: weighted medians, shares and sample sizes per city and quarter.

Inputs:
  * $ENEMDU_DIR/**/*.zip : quarterly ENEMDU microdata (INEC "BDD datos abiertos", CC BY 4.0). The quarter is
    read from the `periodo` column inside each file, never from the file name.
  * data/processed/basket_by_city_monthly.csv (run src.build_basket_city first).
  * data/raw/inec/labour_tabulados/quarterly/*.zip : INEC quarterly tabulados, used only for validation.
Outputs:
  * data/processed/city_income_quarterly.csv
  * data/processed/qa/city_income_qa.json          coverage, exclusions, duplicate files
  * data/processed/qa/enemdu_validation_quarterly.csv   our rates vs. INEC's published rates

Definitions (documented in docs/data_notes.md):
  * City = ENEMDU `dominio` 1-5 (Quito, Guayaquil, Cuenca, Machala, Ambato), INEC's self-representing
    city domains. Mapping checked against `ciudad` (parish code) and against INEC's city tabulados.
  * Household labour income = sum of `ingrl` (labour income) of the employed members (`condact` 1-6) of a
    household (`id_hogar`, within one `periodo`). Only households with at least one employed member count.
      - ingrl = 999999 means "no answer": the whole household is excluded (its total is unknown);
      - ingrl = -1 means "spends more than earns" (net loss): counted as 0;
      - blank ingrl of an employed person (e.g. unpaid family worker): counted as 0.
  * Household weight = expansion factor `fexp` of the household head (`p04` = 1).
  * Median = weighted median over households (src.common.weighted_median).
  * Denominator = mean of the city's monthly basket TOTAL over the months of the quarter that exist.

Run:  python -m src.build_city_income
"""
from __future__ import annotations

import hashlib
import io
import re
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.common import (CITIES, LABOUR_QUARTERLY, PROCESSED, QA, enemdu_dir, norm, read_text, weighted_median,
                        write_csv, write_json)

FIRST_QUARTER = pd.Period("2020Q4", freq="Q")
LAST_QUARTER = pd.Period("2026Q1", freq="Q")
DOMINIO_TO_CITY = dict(enumerate(CITIES, start=1))      # 1 Quito, 2 Guayaquil, 3 Cuenca, 4 Machala, 5 Ambato
NO_ANSWER, NET_LOSS = 999999, -1
MIN_HOUSEHOLDS = 100                                     # below this a city-quarter is flagged low_sample
TOLERANCE_PP = 0.15                                      # INEC tabulados are rounded to 0.1
RECALCULATED_QUARTERS = {"2021-Q1"}                      # inside INEC's Sep 2020 - May 2021 recalculation
COLUMNS = ["periodo", "dominio", "condact", "ingrl", "fexp", "id_hogar", "p04"]
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}


def num(s: pd.Series) -> pd.Series:
    """Microdata numbers: decimal comma in some years, decimal point in others; no thousands separator."""
    return pd.to_numeric(s.astype("string").str.strip().str.replace(",", ".", regex=False), errors="coerce")


# ---------------------------------------------------------------- reading
def find_person_files(folder: Path) -> list[tuple[Path, str]]:
    """(zip path, member name) for every person-level CSV inside the zips of ENEMDU_DIR."""
    found = []
    for z in sorted(folder.rglob("*.zip")):
        try:
            names = zipfile.ZipFile(z).namelist()
        except zipfile.BadZipFile:
            continue
        found += [(z, n) for n in names if re.search(r"persona.*\.csv$", n, re.I)]
    return found


def read_person_file(zpath: Path, member: str) -> tuple[pd.DataFrame, str]:
    """Read only the needed columns. Returns (data, sha256 of the CSV) - the hash detects duplicate files."""
    raw = zipfile.ZipFile(zpath).read(member)
    digest = hashlib.sha256(raw).hexdigest()
    wanted = lambda c: c.strip().lower().replace("ï»¿", "").lstrip("﻿") in COLUMNS
    df = pd.read_csv(io.BytesIO(raw), sep=";", dtype=str, encoding="latin-1", usecols=wanted)
    df.columns = [c.strip().lower().replace("ï»¿", "").lstrip("﻿") for c in df.columns]
    return df, digest


def quarter_of(df: pd.DataFrame) -> pd.Period | None:
    """The quarter covered by a file, from `periodo` (YYYYMM). None if it is not exactly one full quarter."""
    months = sorted(pd.to_datetime(df.periodo.str.strip(), format="%Y%m").unique())
    quarters = {pd.Period(m, freq="Q") for m in months}
    if len(quarters) != 1 or len(months) != 3:
        return None
    return quarters.pop()


# ---------------------------------------------------------------- statistics
def labour_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Weighted adequate-employment and unemployment rates (% of the labour force) by city and national."""
    d = pd.DataFrame({"dominio": num(df.dominio), "condact": num(df.condact), "w": num(df.fexp)})
    pea = d[d.condact.between(1, 8)]
    def rates(g):
        return pd.Series({"adequate_pct": 100 * g.w[g.condact == 1].sum() / g.w.sum(),
                          "unemployment_pct": 100 * g.w[g.condact.isin([7, 8])].sum() / g.w.sum()})
    by_city = pea.groupby("dominio").apply(rates, include_groups=False)
    by_city = by_city[by_city.index.isin(DOMINIO_TO_CITY)].rename(index=DOMINIO_TO_CITY)
    nat = rates(pea).to_frame("National").T
    return pd.concat([nat, by_city])


def household_income(df: pd.DataFrame) -> pd.DataFrame:
    """One row per household with >=1 employed member: city, weight, labour income, no-answer flag."""
    d = pd.DataFrame({"periodo": df.periodo.str.strip(), "hh": df.id_hogar.astype("string").str.strip(),
                      "dominio": num(df.dominio), "condact": num(df.condact), "ingrl": num(df.ingrl),
                      "w": num(df.fexp), "head": num(df.p04) == 1})
    d = d[d.dominio.isin(DOMINIO_TO_CITY)]
    heads = d[d["head"]].drop_duplicates(["periodo", "hh"]).set_index(["periodo", "hh"])[["dominio", "w"]]
    emp = d[d.condact.between(1, 6)].copy()
    emp["no_answer"] = emp.ingrl == NO_ANSWER
    emp["income"] = emp.ingrl.where(~emp.no_answer).replace(NET_LOSS, 0).fillna(0)
    hh = emp.groupby(["periodo", "hh"]).agg(income=("income", "sum"), no_answer=("no_answer", "any"),
                                             employed=("condact", "size"))
    hh = hh.join(heads, how="left")
    first = d.groupby(["periodo", "hh"])[["dominio", "w"]].first()       # fallback if no head is flagged
    hh["dominio"] = hh.dominio.fillna(first.dominio)
    hh["w"] = hh.w.fillna(first.w)
    hh["city"] = hh.dominio.map(DOMINIO_TO_CITY)
    return hh.reset_index()


def city_summary(hh: pd.DataFrame, basket: pd.DataFrame, quarter: pd.Period) -> pd.DataFrame:
    rows = []
    months = pd.period_range(quarter.start_time, quarter.end_time, freq="M").to_timestamp()
    for city in CITIES:
        g = hh[hh.city == city]
        valid = g[~g.no_answer]
        b = basket[(basket.city == city) & (basket.date.isin(months))].cost_usd
        basket_mean = float(b.mean()) if len(b) else np.nan
        median = weighted_median(valid.income, valid.w)
        covers = (100 * valid.w[valid.income >= basket_mean].sum() / valid.w.sum()) if len(valid) else np.nan
        rows.append({
            "quarter": f"{quarter.year}-Q{quarter.quarter}",
            "quarter_start": quarter.start_time.strftime("%Y-%m-%d"),
            "city": city,
            "households_n": int(len(valid)),
            "households_excluded_no_answer_n": int(g.no_answer.sum()),
            "median_hh_labour_income_usd": median,
            "basket_mean_usd": basket_mean,
            "basket_months_n": int(len(b)),
            "income_to_basket": median / basket_mean if basket_mean else np.nan,
            "households_covering_basket_pct": covers,
            "low_sample": bool(len(valid) < MIN_HOUSEHOLDS),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- INEC validation
def inec_quarterly_rates() -> pd.DataFrame:
    """Adequate employment and unemployment by quarter and city from INEC's quarterly tabulados.

    The most recent tabulado contains the whole quarterly series, so the latest zip is enough.
    """
    zips = sorted(LABOUR_QUARTERLY.glob("*_trimestre_Tabulados_Mercado_Laboral_CSV.zip"),
                  key=lambda p: (int(p.name[:4]), ROMAN[p.name.split("_")[1]]))
    latest = zips[-1]
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(latest).extractall(tmp)
        path = next(Path(tmp).rglob("2. Tasas.csv"))
        lines = [l.split(";") for l in read_text(path).splitlines()]
    header = next(r for r in lines if r and norm(r[0]) == "" and len(r) > 2 and norm(r[2]) == "TOTAL")
    cols = {norm(c).title(): i for i, c in enumerate(header) if c.strip()}
    keep = {"Total": "National", **{c: c for c in CITIES}}
    rows = []
    for r in lines:
        # INEC writes both "IV - 2023" and "IV- 2023" (even inside one quarter), so spaces are optional.
        m = re.fullmatch(r"(I{1,3}|IV)\s*-\s*(\d{4})", r[0].strip()) if r else None
        ind = norm(r[1]) if m else ""
        name = {"EMPLEO ADECUADO/PLENO (%)": "adequate_pct", "DESEMPLEO (%)": "unemployment_pct"}.get(ind)
        if not name:
            continue
        q = pd.Period(f"{m.group(2)}Q{ROMAN[m.group(1)]}", freq="Q")
        for label, scope in keep.items():
            v = r[cols[label]].strip().replace(",", ".")
            rows.append({"quarter": f"{q.year}-Q{q.quarter}", "scope": scope, "measure": name,
                         "inec": float(v) if v else np.nan})
    out = pd.DataFrame(rows)
    out.attrs["source"] = latest.name
    return out


# ---------------------------------------------------------------- main
def build() -> pd.DataFrame:
    print("View C - household labour income by city and quarter")
    folder = enemdu_dir()
    basket = pd.read_csv(PROCESSED / "basket_by_city_monthly.csv", parse_dates=["date"])
    basket = basket[basket.group == "Total"]

    qa = {"enemdu_dir": "$ENEMDU_DIR (outside the repository)", "files": [], "duplicates": [],
          "quarters_without_household_id": [], "skipped_not_a_quarter": []}
    seen: dict[str, str] = {}
    summaries, rates = [], []
    for zpath, member in find_person_files(folder):
        df, digest = read_person_file(zpath, member)
        q = quarter_of(df)
        label = f"{zpath.name}/{Path(member).name}"
        if q is None:
            qa["skipped_not_a_quarter"].append(label)
            continue
        key = f"{q.year}-Q{q.quarter}"
        if key in seen:
            if seen[key] != digest:
                raise SystemExit(f"Two different files for {key}: check {label}")
            qa["duplicates"].append({"quarter": key, "file": label, "identical_to_file_already_read": True})
            continue
        seen[key] = digest
        if not (FIRST_QUARTER <= q <= LAST_QUARTER):
            qa["skipped_not_a_quarter"].append(f"{label} ({key}, outside the study period)")
            continue
        qa["files"].append({"quarter": key, "file": label, "persons": int(len(df))})
        rates.append(labour_rates(df).assign(quarter=key))
        if "id_hogar" not in df.columns:
            qa["quarters_without_household_id"].append(key)
            print(f"  {key}: no household identifier in the file -> rates validated, income not computed")
            continue
        summaries.append(city_summary(household_income(df), basket, q))
        print(f"  {key}: done")

    out = pd.concat(summaries).sort_values(["quarter_start", "city"]).reset_index(drop=True)
    all_q = [f"{p.year}-Q{p.quarter}" for p in pd.period_range(FIRST_QUARTER, LAST_QUARTER, freq="Q")]
    qa["quarters_expected"] = all_q
    qa["quarters_with_income"] = sorted(out.quarter.unique())
    qa["quarters_without_microdata"] = [q for q in all_q if q not in seen]
    qa["low_sample_city_quarters"] = [f"{q} {c}" for q, c in zip(out[out.low_sample].quarter, out[out.low_sample].city)]
    qa["definitions"] = {"no_answer_code": NO_ANSWER, "net_loss_code_counted_as_zero": NET_LOSS,
                         "min_households_flag": MIN_HOUSEHOLDS}

    # Validation: our weighted rates vs. INEC's published quarterly tabulados (rounded to 0.1).
    ours = (pd.concat(rates).rename_axis("scope").reset_index()
            .melt(id_vars=["scope", "quarter"], var_name="measure", value_name="microdata"))
    inec = inec_quarterly_rates()
    val = ours.merge(inec, on=["quarter", "scope", "measure"], how="left")
    val["diff_pp"] = val.microdata - val.inec
    val = val.sort_values(["quarter", "measure", "scope"]).reset_index(drop=True)
    regular = val[~val.quarter.isin(RECALCULATED_QUARTERS)]
    qa["validation"] = {"inec_source": f"data/raw/inec/labour_tabulados/quarterly/{inec.attrs['source']}",
                        "tolerance_pp": TOLERANCE_PP,
                        "comparisons": int(val.inec.notna().sum()),
                        "max_abs_diff_pp_all": round(float(val.diff_pp.abs().max()), 3),
                        "max_abs_diff_pp_excluding_recalculated": round(float(regular.diff_pp.abs().max()), 3),
                        "recalculated_quarters": sorted(RECALCULATED_QUARTERS),
                        "note": "INEC recalculated ENEMDU indicators for Sep 2020 - May 2021. The published 2021-Q1 "
                                "microdata do not reproduce INEC's tabulados (up to ~2 pp); hypothesis, UNVERIFIED: "
                                "the public file keeps the original weights. 2021-Q1 has no household id, so it is "
                                "not used for income anyway."}
    if regular.inec.isna().any() or (regular.diff_pp.abs() > TOLERANCE_PP).any():
        write_csv(val, QA / "enemdu_validation_quarterly.csv")
        raise SystemExit("Microdata do not reproduce INEC's quarterly rates: see enemdu_validation_quarterly.csv")

    write_csv(out, PROCESSED / "city_income_quarterly.csv")
    write_csv(val, QA / "enemdu_validation_quarterly.csv")
    write_json(qa, QA / "city_income_qa.json")
    print(f"  quarters with income: {len(qa['quarters_with_income'])}; without microdata: "
          f"{qa['quarters_without_microdata']}; without household id: {qa['quarters_without_household_id']}")
    print(f"  validation vs. INEC: {qa['validation']}")
    return out


if __name__ == "__main__":
    build()
