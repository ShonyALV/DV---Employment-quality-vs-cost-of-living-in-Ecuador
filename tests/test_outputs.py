"""Checks on the committed aggregated outputs in data/processed/ (what the dashboard reads)."""
import json

import pandas as pd
import pytest

from src.common import CITIES, MONTHS, PROCESSED, QA

PERIOD = set(MONTHS.strftime("%Y-%m-%d"))


def load(name, **kw):
    path = PROCESSED / name
    if not path.exists():
        pytest.skip(f"{name} not built yet")
    return pd.read_csv(path, **kw)


# ---------------------------------------------------------------- View A
def test_employment_period_and_groups():
    df = load("employment_rates_monthly.csv")
    assert set(df.date) == PERIOD
    assert set(df.group) == {"National", "Urban", "Rural", "Men", "Women"}
    assert not df.duplicated(["date", "group", "indicator"]).any()
    assert df.value_pct.dropna().between(0, 100).all()


def test_employment_composition_sums_to_100():
    df = load("employment_rates_monthly.csv")
    w = df.pivot_table(index=["date", "group"], columns="indicator", values="value_pct")
    parts = ["Adequate employment", "Underemployment", "Other non-full employment", "Unpaid employment",
             "Unclassified employment", "Unemployment"]
    total = w[parts].sum(axis=1, min_count=len(parts)).dropna()
    assert (total - 100).abs().max() <= 0.3
    blanks = df[df.value_pct.isna()]
    assert len(blanks) <= 1, "only the documented blank cell of INEC's file (Jul 2025, rural, unclassified)"


def test_recalculation_flag():
    df = load("employment_rates_monthly.csv")
    flagged = sorted(df[df.inec_recalculated].date.unique())
    assert flagged[0] == "2020-09-01" and flagged[-1] == "2021-05-01" and len(flagged) == 9


# ---------------------------------------------------------------- View B
def test_basket_vs_sbu():
    df = load("basket_vs_sbu_monthly.csv")
    assert set(df.date) == PERIOD                              # every month, May 2023 included
    assert df.basket_usd.between(600, 1000).all()
    expected = {2020: 400, 2021: 400, 2022: 425, 2023: 450, 2024: 460, 2025: 470, 2026: 482}
    years = pd.to_datetime(df.date).dt.year
    assert (df.sbu_usd == years.map(expected)).all()
    assert ((df.sbu_usd / df.basket_usd - df.sbu_to_basket).abs() < 1e-3).all()


# ---------------------------------------------------------------- View D
def test_basket_city_groups_add_up_and_only_may_2023_missing():
    df = load("basket_by_city_monthly.csv")
    assert set(df.city) == set(CITIES)
    assert set(df.date) == PERIOD - {"2023-05-01"}
    w = df.pivot_table(index=["date", "city"], columns="group", values="cost_usd")
    parts = ["Food and beverages", "Housing", "Clothing", "Miscellaneous"]
    assert (w[parts].sum(axis=1) - w["Total"]).abs().max() <= 0.05
    assert not df.duplicated(["date", "city", "group"]).any()


# ---------------------------------------------------------------- View C
def test_city_income_is_aggregate_only():
    df = load("city_income_quarterly.csv")
    forbidden = {"id_hogar", "id_persona", "id_vivienda", "conglomerado", "ingrl", "fexp", "p02", "p03"}
    assert not forbidden & set(df.columns)
    assert (df.households_n >= 100).all()
    assert set(df.city) == set(CITIES)
    assert not df.duplicated(["quarter", "city"]).any()


def test_city_income_consistency():
    df = load("city_income_quarterly.csv")
    assert df.quarter_start.min() >= "2020-10-01" and df.quarter_start.max() <= "2026-01-01"
    assert ((df.median_hh_labour_income_usd / df.basket_mean_usd - df.income_to_basket).abs() < 1e-3).all()
    assert df.households_covering_basket_pct.between(0, 100).all()
    assert df.basket_months_n.between(1, 3).all()
    # May 2023 is missing in the city basket files, so 2023-Q2 averages two months
    assert (df[df.quarter == "2023-Q2"].basket_months_n == 2).all()


def test_city_income_validated_against_inec():
    path = QA / "city_income_qa.json"
    if not path.exists():
        pytest.skip("view C not built")
    qa = json.loads(path.read_text(encoding="utf-8"))
    assert qa["validation"]["max_abs_diff_pp_excluding_recalculated"] <= 0.15


# ---------------------------------------------------------------- web copies
def test_web_data_copies_are_identical():
    from src.export_web import FILES, WEB_DATA
    for src in FILES:
        copy = WEB_DATA / src.name
        if not copy.exists():
            pytest.skip("web/data not exported yet")
        assert copy.read_bytes() == src.read_bytes(), f"{copy.name} is stale: run python -m src.export_web"
