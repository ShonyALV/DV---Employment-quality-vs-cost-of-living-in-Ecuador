"""Each evaluation task (docs/evaluation/task_sheet.md) is performed in the dashboard, and what the page shows
must equal the expected answer in docs/evaluation/expected_answers.csv. This checks that every task has one
clear answer in the dashboard as published (run with WEB_URL=<published url>).
"""
from __future__ import annotations

import csv
import re

import pandas as pd
import pytest

from src.evaluation_answers import OUT
from tests.web.test_dashboard import number, shown_c, shown_d

ANS = {r["item"]: r for r in csv.DictReader(OUT.open(encoding="utf-8"))}


def exp(item: str) -> str:
    return ANS[item]["expected"]


@pytest.fixture
def dash(page, web_url):
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 1280, "height": 1000})
    page.goto(f"{web_url}/index.html")
    page.wait_for_selector("body.is-ready")
    yield page
    assert errors == []


def preset(page, label: str):
    page.locator("#period-controls .preset", has_text=label).click()
    page.wait_for_timeout(700)


def view_a_first_last(page) -> tuple[float, float]:
    """Adequate employment in the first and last month, from view A's text alternative."""
    text = page.locator("#viewA-summary").text_content()
    m = re.search(r"Adequate employment was ([\d.]+)% .* and ([\d.]+)% in", text)
    return float(m.group(1)), float(m.group(2))


def test_t1_composition(dash):
    first, last = view_a_first_last(dash)
    assert f"{first:.1f}%" == exp("T1a")
    assert f"{last:.1f}%" == exp("T1b")
    assert f"{'rose' if last > first else 'fell'} by {abs(last - first):.1f} pp" == exp("T1c")


def test_t2_groups(dash):
    got = {}
    for g in ["Men", "Women", "Urban", "Rural"]:
        dash.click(f"#group-chips [data-group='{g}']")
        dash.wait_for_timeout(300)
        got[g] = view_a_first_last(dash)[1]
        assert f"{got[g]:.1f}%" == exp(f"T2-{g}")
    assert f"men-women gap {got['Men'] - got['Women']:.1f} pp" == exp("T2a")
    assert f"urban-rural gap {got['Urban'] - got['Rural']:.1f} pp" == exp("T2b")


def test_t3_basket_vs_wage(dash):
    assert f"covered {exp('T3a')} of the" in dash.locator("#viewB-headline").text_content()
    dash.click("#viewB details summary")
    rows = dash.locator("#viewB details tbody tr")
    cells = {rows.nth(i).locator("td").nth(0).text_content(): [rows.nth(i).locator("td").nth(j).text_content()
                                                               for j in (1, 2)]
             for i in (0, rows.count() - 1)}
    gap0 = number(cells["Sep 2020"][0]) - number(cells["Sep 2020"][1])
    gap1 = number(cells["Apr 2026"][0]) - number(cells["Apr 2026"][1])
    assert exp("T3b").startswith(f"${gap0:,.2f}")
    assert exp("T3c").startswith(f"${gap1:,.2f}")
    assert exp("T3d") == f"larger in {'April 2026' if gap1 > gap0 else 'September 2020'}"


def test_t4_cities_and_groups(dash):
    preset(dash, "2024")
    c = shown_c(dash)
    lowest = min(c, key=c.get)
    assert f"{lowest} ({c[lowest]:.2f})" == exp("T4a")
    assert sorted(c.values()).count(c[lowest]) == 1                 # no visible tie
    # the lowest city is the last bar (bars are sorted from highest to lowest)
    last_row = dash.locator("#viewC g.city-row").nth(len(c) - 1)
    assert last_row.locator(".row-label").text_content() == lowest
    last_row.click()
    dash.wait_for_timeout(600)
    d = shown_d(dash)
    top = max(d, key=d.get)
    assert f"{top} (${d[top]:,.0f} per month)" == exp("T4b")


def test_t5_period_breaks_and_limits(dash):
    preset(dash, "2021")
    note_c = dash.locator("#viewC-quarters").text_content()
    a = re.match(r"(\d+) quarters \((\S+) to (\S+)\)", exp("T5a"))
    assert f"Quarters used: {a.group(2)} to {a.group(3)} ({a.group(1)})." in note_c
    for part in exp("T5b").split("; "):
        quarter, why = part.split(": ")
        assert f"{quarter} ({why})" in note_c
    # the shaded band of view A is labelled; at 1280 px the label names the recalculated months
    assert dash.locator("#viewA").get_by_text("INEC recalculated (Sep 2020 – May 2021)").count() == 1
    preset(dash, "2023")
    note_d = dash.locator("#viewD-months").text_content()
    n, month = re.match(r"(\d+) months; (\w+ \d{4}) is missing", exp("T5d")).groups()
    assert f"Mean of {n} months." in note_d
    assert pd.Timestamp(month).strftime("%b %Y") in note_d          # the missing month is named
