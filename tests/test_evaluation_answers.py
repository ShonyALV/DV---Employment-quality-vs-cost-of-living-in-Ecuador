"""The committed expected answers must equal a fresh run of src/evaluation_answers.py, and every cited line
must hold the value the answer reports."""
from __future__ import annotations

import csv

import pandas as pd

from src import evaluation_answers as ev
from src.common import PROCESSED


def committed() -> list[dict]:
    with ev.OUT.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_committed_answers_are_up_to_date():
    fresh = [{c: str(getattr(a, c)) for c in ev.COLUMNS} for a in ev.build()]
    assert committed() == fresh, "run: python -m src.evaluation_answers"


def test_every_task_and_requirement_is_covered():
    rows = committed()
    assert {r["task"] for r in rows} == {"T1", "T2", "T3", "T4", "T5"}
    assert {r["requirement"] for r in rows} == {"R1", "R2", "R3", "R4", "R5"}
    assert all(r["source_file"] and r["source_lines"] for r in rows)


def test_cited_lines_hold_the_values():
    rows = {r["item"]: r for r in committed()}
    raw = {}

    def line(file: str, n: int) -> list[str]:
        if file not in raw:
            raw[file] = (PROCESSED / file).read_text(encoding="utf-8").splitlines()
        return next(csv.reader([raw[file][n - 1]]))

    # T1a: a single line holding the value
    f = line(ev.EMPLOYMENT, int(rows["T1a"]["source_lines"]))
    assert f[:3] == ["2020-09-01", "National", "Adequate employment"]
    assert float(f[3]) == float(rows["T1a"]["value"])
    # T3a: sbu_to_basket of April 2026
    f = line(ev.BASKET_SBU, int(rows["T3a"]["source_lines"]))
    assert f[0] == "2026-04-01" and float(f[3]) == float(rows["T3a"]["value"])
    # T4b: the mean of the cited lines is the reported value
    nums = [int(n) for n in rows["T4b"]["source_lines"].split(";")]
    vals = [float(line(ev.BASKET_CITY, n)[3]) for n in nums]
    assert len(vals) == 12
    assert abs(sum(vals) / len(vals) - float(rows["T4b"]["value"])) < 1e-3


def test_t4_matches_dashboard_rule():
    # same rule as tests/web/test_dashboard.py::expected_c (quarters overlapping the period)
    df = pd.read_csv(PROCESSED / ev.CITY_INCOME)
    r = df[df.quarter.str.startswith("2024")].groupby("city").income_to_basket.mean()
    t4a = next(x for x in committed() if x["item"] == "T4a")
    assert t4a["expected"].startswith(r.idxmin())


def test_task_sheet_uses_the_same_questions():
    sheet = (ev.OUT.parent / "task_sheet.md").read_text(encoding="utf-8").replace("**", "")
    sheet = " ".join(sheet.split())
    for q in {r["question"] for r in committed()}:
        assert q in sheet, q[:60]
