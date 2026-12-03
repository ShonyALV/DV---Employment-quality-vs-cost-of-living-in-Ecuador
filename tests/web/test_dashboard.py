"""Browser tests of the D3 dashboard (headless Chromium via Playwright).

The expected numbers are computed here in Python, directly from the CSV files, with the same rules written on
the Method page. The test then reads what the page shows and compares. Run:

    python -m pytest tests/web
"""
from __future__ import annotations

import re

import pandas as pd
import pytest
from playwright.sync_api import expect

from src.common import PROCESSED

CITIES = ["Quito", "Guayaquil", "Cuenca", "Machala", "Ambato"]
GROUPS = ["Food and beverages", "Housing", "Clothing", "Miscellaneous"]


# ---------------------------------------------------------------- expected values (pandas)
def expected_c(start: str, end: str) -> dict[str, float]:
    """Mean of the quarterly ratios of the quarters that overlap [start, end] (month starts)."""
    df = pd.read_csv(PROCESSED / "city_income_quarterly.csv", parse_dates=["quarter_start"])
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    q_end = df.quarter_start + pd.DateOffset(months=2)
    sel = df[(df.quarter_start <= e) & (q_end >= s)]
    return sel.groupby("city").income_to_basket.mean().to_dict()


def expected_d(start: str, end: str, city: str) -> dict[str, float]:
    """Mean monthly cost per spending group over the months of [start, end] that have data."""
    df = pd.read_csv(PROCESSED / "basket_by_city_monthly.csv", parse_dates=["date"])
    sel = df[(df.date >= start) & (df.date <= end) & (df.city == city) & (df.group != "Total")]
    return sel.groupby("group").cost_usd.mean().to_dict()


def number(text: str) -> float:
    return float(re.sub(r"[^0-9.\-]", "", text))


# ---------------------------------------------------------------- page helpers
@pytest.fixture
def dash(page, web_url):
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.set_viewport_size({"width": 1280, "height": 1000})
    page.goto(f"{web_url}/index.html")
    page.wait_for_selector("body.is-ready")
    page.errors = errors
    return page


def set_period(page, start: str, end: str):
    page.select_option("#period-end", end)
    page.select_option("#period-start", start)
    page.wait_for_timeout(700)                    # let transitions finish


def shown_c(page) -> dict[str, float]:
    rows = page.locator("#viewC g.city-row")
    return {rows.nth(i).locator(".row-label").text_content(): number(rows.nth(i).locator(".bar-value").text_content())
            for i in range(rows.count())}


def shown_d(page) -> dict[str, float]:
    rows = page.locator("#viewD g.group-row")
    return {rows.nth(i).locator(".row-label").text_content(): number(rows.nth(i).locator(".bar-value").text_content())
            for i in range(rows.count())}


def assert_c(page, start, end):
    exp, got = expected_c(start, end), shown_c(page)
    assert set(got) == set(exp)
    for city, v in exp.items():
        assert abs(got[city] - v) <= 0.005 + 1e-9, (city, got[city], v)
    order = [page.locator("#viewC g.city-row").nth(i) for i in range(len(got))]
    ys = [float(re.search(r"translate\(0,\s*([\d.]+)\)", r.get_attribute("transform")).group(1)) for r in order]
    ranked = sorted(got, key=lambda c: ys[list(got).index(c)])
    assert ranked == sorted(exp, key=lambda c: -exp[c]), "bars must be sorted from highest to lowest"


def assert_d(page, start, end, city):
    exp, got = expected_d(start, end, city), shown_d(page)
    assert set(got) == set(GROUPS)
    for g, v in exp.items():
        assert abs(got[g] - v) <= 0.5, (g, got[g], v)
    assert page.locator("#viewD .viewD-city").first.text_content() == city


# ---------------------------------------------------------------- tests
def test_loads_without_errors(dash):
    assert dash.errors == []
    assert dash.locator(".chart svg").count() == 4
    assert dash.locator("#key-figures li").count() == 4


def test_key_figures_match_data(dash):
    b = pd.read_csv(PROCESSED / "basket_vs_sbu_monthly.csv")
    last = b[b.date == "2026-04-01"].iloc[0]
    assert dash.locator("#key-figures .stat-value").first.text_content() == f"{round(100 * last.sbu_to_basket)}%"
    c = pd.read_csv(PROCESSED / "city_income_quarterly.csv")
    q = c[c.quarter == c.quarter.max()]
    assert dash.locator("#key-figures .stat-value").nth(2).text_content() == f"{(q.income_to_basket < 1).sum()} of {len(q)}"


def test_initial_state_full_period_quito(dash):
    assert_c(dash, "2020-09-01", "2026-04-01")
    assert_d(dash, "2020-09-01", "2026-04-01", "Quito")


def test_chips_change_view_a_only(dash):
    before = dash.locator("#viewA path.layer").first.get_attribute("d")
    c_before = shown_c(dash)
    dash.click("#group-chips [data-group='Women']")
    dash.wait_for_timeout(700)
    assert dash.locator("#viewA-group").text_content() == "Women"
    assert dash.locator("#group-chips [data-group='Women']").get_attribute("aria-checked") == "true"
    assert dash.locator("#viewA path.layer").first.get_attribute("d") != before
    assert shown_c(dash) == c_before


def test_chips_keyboard(dash):
    dash.focus("#group-chips [data-group='National']")
    dash.keyboard.press("ArrowRight")
    assert dash.locator("#viewA-group").text_content() == "Urban"
    assert dash.evaluate("document.activeElement.dataset.group") == "Urban"


def test_period_selectors_recompute_c_and_d(dash):
    set_period(dash, "2023-01-01", "2023-12-01")
    assert_c(dash, "2023-01-01", "2023-12-01")
    assert_d(dash, "2023-01-01", "2023-12-01", "Quito")
    assert "May 2023" in dash.locator("#viewD-months").text_content()   # the gap is named
    assert "Mean of 11 months" in dash.locator("#viewD-months").text_content()


def test_brush_drag_recomputes_c_and_d(dash):
    svg = dash.locator("#viewA .chart svg")
    box = svg.bounding_box()
    left, inner_w = box["x"] + 40, box["width"] - 40 - 12        # margins of view A
    y = box["y"] + box["height"] / 2
    dash.mouse.move(left + inner_w * 0.40, y)
    dash.mouse.down()
    dash.mouse.move(left + inner_w * 0.70, y, steps=8)
    dash.mouse.up()
    dash.wait_for_timeout(700)
    start = dash.input_value("#period-start")
    end = dash.input_value("#period-end")
    assert (start, end) != ("2020-09-01", "2026-04-01")
    assert_c(dash, start, end)
    assert_d(dash, start, end, "Quito")
    # view B now shows only the brushed months
    rows = dash.locator("#viewB details tbody tr").count()
    months = len(pd.date_range(start, end, freq="MS"))
    assert rows == months


def test_city_click_and_keyboard_update_d(dash):
    dash.locator("#viewC g.city-row", has_text="Guayaquil").click()
    dash.wait_for_timeout(600)
    assert_d(dash, "2020-09-01", "2026-04-01", "Guayaquil")
    assert dash.locator("#viewC g.city-row", has_text="Guayaquil").get_attribute("aria-pressed") == "true"
    dash.locator("#viewC g.city-row", has_text="Machala").focus()
    dash.keyboard.press("Enter")
    dash.wait_for_timeout(600)
    assert_d(dash, "2020-09-01", "2026-04-01", "Machala")


def test_empty_state_when_no_city_income(dash):
    set_period(dash, "2020-10-01", "2021-06-01")
    assert dash.locator("#viewC .empty").is_visible()
    assert not dash.locator("#viewC .chart svg").is_visible()
    assert "No city income data" in dash.locator("#viewC-quarters").text_content()
    assert "2021-Q1 (no household ID in the file)" in dash.locator("#viewC-quarters").text_content()
    assert dash.locator("#viewD .chart svg").is_visible()                # D still has months


def test_single_missing_month_in_d(dash):
    set_period(dash, "2023-05-01", "2023-05-01")
    assert dash.locator("#viewD .empty").is_visible()
    assert "May 2023" in dash.locator("#viewD-months").text_content()
    assert dash.locator("#viewB .chart svg").is_visible()                # B has May 2023
    assert_c(dash, "2023-05-01", "2023-05-01")                           # 2023-Q2 overlaps


def test_table_views_follow_the_period(dash):
    set_period(dash, "2024-01-01", "2024-06-01")
    dash.click("#viewA details summary")
    assert dash.locator("#viewA details tbody tr").count() == 6


def test_no_horizontal_scroll_at_390(page, web_url):
    page.set_viewport_size({"width": 390, "height": 844})
    for name in ("index.html", "method.html", "data.html", "about.html"):
        page.goto(f"{web_url}/{name}")
        page.wait_for_load_state("networkidle")
        assert page.evaluate("document.documentElement.scrollWidth") <= 390, name


def test_data_page_fills_counts_and_sbu_table(page, web_url):
    page.goto(f"{web_url}/data.html")
    page.wait_for_function("document.querySelectorAll('#sbu-table tbody tr').length > 0")
    assert page.locator("#sbu-table tbody tr").count() == 7
    page.wait_for_function("![...document.querySelectorAll('#files .rows')].some(td => td.textContent === '…')")
    counts = {r.get_attribute("data-file"): number(r.locator(".rows").text_content())
              for r in page.locator("#files tr").all()}
    assert counts["city_income_quarterly.csv"] == len(pd.read_csv(PROCESSED / "city_income_quarterly.csv"))


# ---------------------------------------------------------------- one screen and theme
@pytest.mark.parametrize("size", [(1920, 950), (1536, 730), (1366, 650)])
def test_dashboard_fits_one_screen(page, web_url, size):
    """Desktop windows (monitor 1080 px, laptop 864 and 768 px minus the browser bar): no scrolling."""
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(f"{web_url}/index.html")
    page.wait_for_selector("body.is-ready")
    page.wait_for_timeout(500)
    assert page.evaluate("document.documentElement.scrollHeight") <= size[1]
    assert page.evaluate("document.documentElement.scrollWidth") <= size[0]
    # every chart is inside its card (nothing clipped by the window)
    for v in "ABCD":
        card = page.locator(f"#view{v}").bounding_box()
        svg = page.locator(f"#view{v} .chart svg").bounding_box()
        assert svg["y"] + svg["height"] <= card["y"] + card["height"] + 1, v
        assert card["y"] + card["height"] <= size[1], v


def test_theme_toggle_and_persistence(page, web_url):
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.emulate_media(color_scheme="light")
    page.goto(f"{web_url}/index.html")
    page.wait_for_selector("body.is-ready")
    html = page.locator("html")
    assert html.get_attribute("data-theme") == "light"
    surface = page.evaluate("getComputedStyle(document.querySelector('.card')).backgroundColor")
    page.click("#theme-toggle")
    assert html.get_attribute("data-theme") == "dark"
    assert page.locator("#theme-toggle").get_attribute("aria-pressed") == "true"
    assert page.evaluate("getComputedStyle(document.querySelector('.card')).backgroundColor") != surface
    # the charts follow the theme without being redrawn (fills are CSS variables)
    fill = page.evaluate("getComputedStyle(document.querySelector('#viewA path.layer')).fill")
    assert fill == "rgb(15, 119, 184)"                      # dark step of Okabe-Ito blue (#0F77B8)
    # the choice is remembered on other pages and after a reload
    page.goto(f"{web_url}/method.html")
    assert page.locator("html").get_attribute("data-theme") == "dark"
    page.keyboard.press("Tab")                              # keyboard: the toggle is a normal button
    page.focus("#theme-toggle")
    page.keyboard.press("Enter")
    assert page.locator("html").get_attribute("data-theme") == "light"
    assert errors == []


def test_follows_system_dark_mode(page, web_url):
    page.emulate_media(color_scheme="dark")
    page.goto(f"{web_url}/index.html")
    page.wait_for_selector("body.is-ready")
    assert page.locator("html").get_attribute("data-theme") == "dark"


def test_info_panel_opens_and_escape_closes(dash):
    dash.click("#viewC details summary")
    assert dash.locator("#viewC .info-panel").is_visible()
    assert dash.locator("#viewC .info-panel tbody tr").count() > 0
    dash.click("#viewD details summary")                    # only one panel open at a time
    expect(dash.locator("#viewC .info-panel")).to_be_hidden()
    dash.keyboard.press("Escape")
    expect(dash.locator("#viewD .info-panel")).to_be_hidden()
