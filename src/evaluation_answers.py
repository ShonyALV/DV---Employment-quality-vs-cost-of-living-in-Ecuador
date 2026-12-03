"""Expected answers of the evaluation tasks T1-T5, computed from the processed CSV files.

Every answer records the file and the line numbers it comes from (line 1 is the CSV header), so each number in
the evaluation documents can be traced. The script also checks that every task has one clear answer: when a
task asks "which is larger / lowest", the winner must lead the runner-up by a margin that is still visible
after the dashboard rounds the numbers. If a check fails, the script stops and nothing is written.

Run:  python -m src.evaluation_answers      ->  docs/evaluation/expected_answers.csv

The rules used for views C and D are the dashboard's rules (web/js/aggregate.js, Method page section 5).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field

import pandas as pd

from src.common import PROCESSED, ROOT

OUT = ROOT / "docs" / "evaluation" / "expected_answers.csv"

EMPLOYMENT = "employment_rates_monthly.csv"
BASKET_SBU = "basket_vs_sbu_monthly.csv"
CITY_INCOME = "city_income_quarterly.csv"
BASKET_CITY = "basket_by_city_monthly.csv"

# Quarters without city income and the reason shown in view C (docs/data_notes.md, web/js/views/viewC.js).
NO_CITY_INCOME = {
    "2020-Q4": "microdata not published by INEC",
    "2021-Q1": "file has no household identifier",
    "2021-Q2": "microdata not published by INEC",
    "2026-Q1": "microdata not published by INEC",
}


@dataclass
class Answer:
    task: str
    requirement: str
    item: str
    question: str
    expected: str          # the answer as the participant should read it in the dashboard
    value: str             # unrounded value (or the same text when it is not a number)
    view: str
    interaction: str
    source_file: str
    source_lines: str      # line numbers in source_file (header = line 1)
    rule: str
    check: str = ""        # uniqueness check that was run for this item
    _lines: list[int] = field(default_factory=list, repr=False)


def load(name: str) -> pd.DataFrame:
    df = pd.read_csv(PROCESSED / name)
    df["line"] = df.index + 2              # header is line 1, the first data row is line 2
    return df


def lines(rows: pd.DataFrame) -> str:
    """Compact list of line numbers, e.g. '2-5;9'."""
    nums = sorted(int(n) for n in rows["line"])
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ";".join(out)


def require(cond: bool, message: str) -> None:
    if not cond:
        raise SystemExit(f"Evaluation task has no single clear answer: {message}")


# ---------------------------------------------------------------- T1 (R1): composition over time
def t1(emp: pd.DataFrame) -> list[Answer]:
    q = ("View A, group National. What share of the labour force had adequate employment in September 2020 "
         "and in April 2026? Did it rise or fall, and by how many percentage points?")
    common = dict(task="T1", requirement="R1", question=q, view="A",
                  interaction="read view A (tooltip or table view)", source_file=EMPLOYMENT)
    rows = emp[(emp.group == "National") & (emp.indicator == "Adequate employment")
               & emp.date.isin(["2020-09-01", "2026-04-01"])].set_index("date")
    first, last = rows.loc["2020-09-01"], rows.loc["2026-04-01"]
    diff = last.value_pct - first.value_pct
    require(abs(diff) >= 1.0, "T1 change is smaller than 1 pp")
    direction = "rose" if diff > 0 else "fell"
    return [
        Answer(item="T1a", expected=f"{first.value_pct:.1f}%", value=f"{first.value_pct}",
               source_lines=lines(rows.loc[["2020-09-01"]]),
               rule="value_pct, group National, indicator Adequate employment, date 2020-09-01", **common),
        Answer(item="T1b", expected=f"{last.value_pct:.1f}%", value=f"{last.value_pct}",
               source_lines=lines(rows.loc[["2026-04-01"]]),
               rule="value_pct, group National, indicator Adequate employment, date 2026-04-01", **common),
        Answer(item="T1c", expected=f"{direction} by {abs(diff):.1f} pp", value=f"{diff:.4f}",
               source_lines=lines(rows), rule="T1b - T1a",
               check="|change| >= 1.0 pp", **common),
    ]


# ---------------------------------------------------------------- T2 (R2): compare sex and area
def t2(emp: pd.DataFrame) -> list[Answer]:
    q = ("Use the population group buttons. In April 2026, is the gap in adequate employment larger between "
         "men and women or between urban and rural areas? Give both gaps in percentage points.")
    common = dict(task="T2", requirement="R2", question=q, view="A",
                  interaction="group chips (Men, Women, Urban, Rural) + read view A", source_file=EMPLOYMENT)
    rows = emp[(emp.indicator == "Adequate employment") & (emp.date == "2026-04-01")
               & emp.group.isin(["Men", "Women", "Urban", "Rural"])].set_index("group")
    v = rows.value_pct
    sex_gap, area_gap = v["Men"] - v["Women"], v["Urban"] - v["Rural"]
    require(abs(area_gap - sex_gap) >= 2.0, "T2 gaps differ by less than 2 pp")
    larger = "urban-rural" if area_gap > sex_gap else "men-women"
    out = [Answer(item=f"T2-{g}", expected=f"{v[g]:.1f}%", value=f"{v[g]}", source_lines=lines(rows.loc[[g]]),
                  rule=f"value_pct, group {g}, indicator Adequate employment, date 2026-04-01", **common)
           for g in ["Men", "Women", "Urban", "Rural"]]
    out += [
        Answer(item="T2a", expected=f"men-women gap {sex_gap:.1f} pp", value=f"{sex_gap:.4f}",
               source_lines=lines(rows.loc[["Men", "Women"]]), rule="Men - Women", **common),
        Answer(item="T2b", expected=f"urban-rural gap {area_gap:.1f} pp", value=f"{area_gap:.4f}",
               source_lines=lines(rows.loc[["Urban", "Rural"]]), rule="Urban - Rural", **common),
        Answer(item="T2c", expected=f"the {larger} gap is larger", value=larger, source_lines=lines(rows),
               rule="compare T2a and T2b", check="|T2b - T2a| >= 2.0 pp", **common),
    ]
    return out


# ---------------------------------------------------------------- T3 (R3): basket vs minimum wage
def t3(bs: pd.DataFrame) -> list[Answer]:
    q = ("View B, whole period. In April 2026, what share of the basic family basket did the minimum wage "
         "cover? Was the dollar gap between the basket and the minimum wage larger in September 2020 or in "
         "April 2026?")
    common = dict(task="T3", requirement="R3", question=q, view="B",
                  interaction="read view B (headline, tooltip or table view)", source_file=BASKET_SBU)
    rows = bs[bs.date.isin(["2020-09-01", "2026-04-01"])].set_index("date")
    first, last = rows.loc["2020-09-01"], rows.loc["2026-04-01"]
    gap0, gap1 = first.basket_usd - first.sbu_usd, last.basket_usd - last.sbu_usd
    require(abs(gap1 - gap0) >= 10, "T3 dollar gaps differ by less than USD 10")
    larger = "April 2026" if gap1 > gap0 else "September 2020"
    return [
        Answer(item="T3a", expected=f"{round(100 * last.sbu_to_basket)}%", value=f"{last.sbu_to_basket}",
               source_lines=lines(rows.loc[["2026-04-01"]]), rule="sbu_to_basket, date 2026-04-01", **common),
        Answer(item="T3b", expected=f"${gap0:,.2f} (basket ${first.basket_usd:,.2f} - SBU ${first.sbu_usd:,.0f})",
               value=f"{gap0:.4f}", source_lines=lines(rows.loc[["2020-09-01"]]),
               rule="basket_usd - sbu_usd, date 2020-09-01", **common),
        Answer(item="T3c", expected=f"${gap1:,.2f} (basket ${last.basket_usd:,.2f} - SBU ${last.sbu_usd:,.0f})",
               value=f"{gap1:.4f}", source_lines=lines(rows.loc[["2026-04-01"]]),
               rule="basket_usd - sbu_usd, date 2026-04-01", **common),
        Answer(item="T3d", expected=f"larger in {larger}", value=larger, source_lines=lines(rows),
               rule="compare T3b and T3c", check="|T3c - T3b| >= USD 10", **common),
    ]


# ---------------------------------------------------------------- T4 (R4): cities and spending groups
def t4(ci: pd.DataFrame, bc: pd.DataFrame) -> list[Answer]:
    q = ("Select the year 2024. In view C, which city has the lowest ratio of household labour income to the "
         "city basket? Select that city: in view D, which spending group costs the most there, and how much "
         "per month on average?")
    start, end = pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-01")
    qs = pd.to_datetime(ci.quarter_start)
    sel = ci[(qs <= end) & (qs + pd.DateOffset(months=2) >= start)]          # quarters overlapping 2024
    ratios = sel.groupby("city").income_to_basket.mean().sort_values()
    low, runner = ratios.index[0], ratios.index[1]
    require(round(ratios.iloc[1], 2) > round(ratios.iloc[0], 2),
            "T4 lowest city and runner-up look equal after rounding to 2 decimals")
    common_c = dict(task="T4", requirement="R4", question=q, view="C",
                    interaction="period preset 2024 (or brush) + read view C", source_file=CITY_INCOME)
    d = pd.to_datetime(bc.date)
    rows_d = bc[(d >= start) & (d <= end) & (bc.city == low) & (bc.group != "Total")]
    means = rows_d.groupby("group").cost_usd.mean().sort_values(ascending=False)
    top, second = means.index[0], means.index[1]
    require(means.iloc[0] - means.iloc[1] >= 5, "T4 top spending group leads by less than USD 5")
    common_d = dict(task="T4", requirement="R4", question=q, view="D",
                    interaction=f"click or Enter on {low} in view C + read view D", source_file=BASKET_CITY)
    return [
        Answer(item="T4a", expected=f"{low} ({ratios.iloc[0]:.2f})", value=f"{ratios.iloc[0]:.6f}",
               source_lines=lines(sel[sel.city == low]),
               rule="mean of income_to_basket over quarters 2024-Q1..2024-Q4, lowest city",
               check=f"runner-up {runner} {ratios.iloc[1]:.2f} differs after rounding", **common_c),
        Answer(item="T4b", expected=f"{top} (${means.iloc[0]:,.0f} per month)", value=f"{means.iloc[0]:.4f}",
               source_lines=lines(rows_d[rows_d.group == top]),
               rule=f"mean cost_usd of {low}, group {top}, months 2024-01..2024-12",
               check=f"leads {second} (${means.iloc[1]:,.0f}) by >= USD 5", **common_d),
    ]


# ---------------------------------------------------------------- T5 (R5): period, breaks and limits
def t5(ci: pd.DataFrame, bc: pd.DataFrame, emp: pd.DataFrame) -> list[Answer]:
    q = ("Select the year 2021. How many quarters of city income does view C use, and why are the other "
         "quarters of 2021 missing? Which months of 2021 are shaded in view A, and what does the shading mean? "
         "Then select the year 2023: how many months does view D average, and which month is missing?")
    out: list[Answer] = []
    used = ci[ci.quarter.str.startswith("2021")]
    labels = sorted(used.quarter.unique())
    missing = [qq for qq in NO_CITY_INCOME if qq.startswith("2021")]
    require(len(labels) + len(missing) == 4, "T5 quarters of 2021 do not add up to four")
    out.append(Answer(task="T5", requirement="R5", item="T5a", question=q, view="C",
                      interaction="period preset 2021 (or brush) + read the note under view C title",
                      expected=f"{len(labels)} quarters ({labels[0]} to {labels[-1]})", value=str(len(labels)),
                      source_file=CITY_INCOME, source_lines=lines(used), rule="quarters of 2021 present"))
    out.append(Answer(task="T5", requirement="R5", item="T5b", question=q, view="C",
                      interaction="read the note under view C title",
                      expected="; ".join(f"{qq}: {NO_CITY_INCOME[qq]}" for qq in missing), value=";".join(missing),
                      source_file=CITY_INCOME, source_lines="(no rows)",
                      rule="quarters of 2021 absent from the file; reasons in docs/data_notes.md (View C coverage)"))
    rec = emp[(emp.inec_recalculated) & emp.date.str.startswith("2021")
              & (emp.group == "National") & (emp.indicator == "Adequate employment")]
    months = sorted(rec.date.unique())
    m0, m1 = pd.Timestamp(months[0]), pd.Timestamp(months[-1])
    out.append(Answer(task="T5", requirement="R5", item="T5c", question=q, view="A",
                      interaction="read the shaded band and its label in view A",
                      expected=f"{m0:%b}-{m1:%b %Y} ({len(months)} months): INEC recalculated these indicators",
                      value=f"{months[0]}..{months[-1]}", source_file=EMPLOYMENT, source_lines=lines(rec),
                      rule="inec_recalculated == True within 2021 (lines: group National, Adequate employment; "
                           "the flag is the same for every group and indicator)"))
    d = pd.to_datetime(bc.date)
    y23 = bc[(d.dt.year == 2023) & (bc.group != "Total")]
    present = sorted(y23.date.unique())
    absent = [m for m in pd.date_range("2023-01-01", "2023-12-01", freq="MS").strftime("%Y-%m-%d")
              if m not in present]
    require(len(absent) == 1, "T5 expected exactly one missing month in 2023")
    per_city = y23.groupby("city").date.nunique()
    require((per_city == len(present)).all(), "T5 cities do not share the same months in 2023")
    quito_total = bc[(d.dt.year == 2023) & (bc.city == "Quito") & (bc.group == "Total")]
    out.append(Answer(task="T5", requirement="R5", item="T5d", question=q, view="D",
                      interaction="period preset 2023 + read the note under view D",
                      expected=f"{len(present)} months; {pd.Timestamp(absent[0]):%B %Y} is missing",
                      value=f"{len(present)};{absent[0]}", source_file=BASKET_CITY, source_lines=lines(quito_total),
                      rule="months of 2023 with rows (lines: Quito, Total; every city has the same months, "
                           "checked)"))
    return out


def build() -> list[Answer]:
    emp, bs, ci, bc = load(EMPLOYMENT), load(BASKET_SBU), load(CITY_INCOME), load(BASKET_CITY)
    return t1(emp) + t2(emp) + t3(bs) + t4(ci, bc) + t5(ci, bc, emp)


COLUMNS = ["task", "requirement", "item", "view", "interaction", "question", "expected", "value",
           "source_file", "source_lines", "rule", "check"]


def write(answers: list[Answer]) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        for a in answers:
            w.writerow([getattr(a, c) for c in COLUMNS])


def main() -> None:
    answers = build()
    write(answers)
    print(f"Wrote {len(answers)} expected answers to {OUT.relative_to(ROOT)}")
    for a in answers:
        print(f"  {a.item:8} {a.expected}")


if __name__ == "__main__":
    main()
