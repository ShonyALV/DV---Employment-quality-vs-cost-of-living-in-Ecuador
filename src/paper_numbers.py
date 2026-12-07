"""Numbers quoted in the paper's findings (Section 6.1), computed from the processed CSV files.

Every number records the file and the line numbers it comes from (line 1 is the CSV header), so the paper
can say where each value comes from. Descriptive statistics only: no tests, no causal claims.

Run:  python -m src.paper_numbers      ->  paper/paper_numbers.csv
"""
from __future__ import annotations

import csv

import pandas as pd

from src.common import PROCESSED, ROOT
from src.evaluation_answers import lines, load

OUT = ROOT / "paper" / "paper_numbers.csv"
EMP, BS, CI, BC = ("employment_rates_monthly.csv", "basket_vs_sbu_monthly.csv",
                   "city_income_quarterly.csv", "basket_by_city_monthly.csv")

rows: list[dict] = []


def add(key: str, value, text: str, file: str, src: pd.DataFrame, rule: str) -> None:
    rows.append({"key": key, "value": value, "text": text, "source_file": f"data/processed/{file}",
                 "source_lines": lines(src), "rule": rule})


def employment() -> None:
    e = load(EMP)
    nat = e[(e.group == "National")]
    ade = nat[nat.indicator == "Adequate employment"]
    lo, hi = ade.loc[ade.value_pct.idxmin()], ade.loc[ade.value_pct.idxmax()]
    add("adequate_min", lo.value_pct, f"lowest adequate employment, National, {lo.date}", EMP, ade.loc[[lo.name]],
        "min value_pct, group National, indicator Adequate employment")
    add("adequate_max", hi.value_pct, f"highest adequate employment, National, {hi.date}", EMP, ade.loc[[hi.name]],
        "max value_pct, group National, indicator Adequate employment")
    for ind, key in [("Underemployment", "underemployment"), ("Open unemployment", "open_unemployment"),
                     ("Unemployment", "unemployment")]:
        r = nat[(nat.indicator == ind) & (nat.date == "2026-04-01")]
        add(f"{key}_2026_04", float(r.value_pct.iloc[0]), f"{ind}, National, Apr 2026", EMP, r,
            f"value_pct, group National, indicator {ind}, date 2026-04-01")
    a = e[e.indicator == "Adequate employment"]
    p = a.pivot(index="date", columns="group", values="value_pct")
    ur, mw = (p.Urban - p.Rural), (p.Men - p.Women)
    src = a[a.group.isin(["Urban", "Rural", "Men", "Women"])]
    add("months_ur_gap_larger", int((ur > mw).sum()), f"months where urban-rural gap > men-women gap, of {len(p)}",
        EMP, src, "count of months with (Urban - Rural) > (Men - Women), Adequate employment")
    add("ur_gap_min", round(ur.min(), 1), f"min urban-rural gap ({ur.idxmin()})", EMP, src, "min of Urban - Rural")
    add("ur_gap_max", round(ur.max(), 1), f"max urban-rural gap ({ur.idxmax()})", EMP, src, "max of Urban - Rural")
    add("mw_gap_min", round(mw.min(), 1), f"min men-women gap ({mw.idxmin()})", EMP, src, "min of Men - Women")
    add("mw_gap_max", round(mw.max(), 1), f"max men-women gap ({mw.idxmax()})", EMP, src, "max of Men - Women")


def basket_sbu() -> None:
    b = load(BS)
    lo, hi = b.loc[b.sbu_to_basket.idxmin()], b.loc[b.sbu_to_basket.idxmax()]
    add("cover_min", lo.sbu_to_basket, f"lowest SBU/basket ({lo.date})", BS, b.loc[[lo.name]], "min sbu_to_basket")
    add("cover_max", hi.sbu_to_basket, f"highest SBU/basket ({hi.date})", BS, b.loc[[hi.name]], "max sbu_to_basket")
    add("months_below_60pct", int((b.sbu_to_basket < 0.60).sum()), f"months with SBU/basket < 0.60, of {len(b)}",
        BS, b, "count of sbu_to_basket < 0.60")
    gap = b.basket_usd - b.sbu_usd
    g_lo, g_hi = b.loc[gap.idxmin()], b.loc[gap.idxmax()]
    add("gap_min", round(gap.min(), 2), f"smallest basket - SBU gap ({g_lo.date})", BS, b.loc[[g_lo.name]],
        "min basket_usd - sbu_usd")
    add("gap_max", round(gap.max(), 2), f"largest basket - SBU gap ({g_hi.date})", BS, b.loc[[g_hi.name]],
        "max basket_usd - sbu_usd")
    first, last = b.iloc[0], b.iloc[-1]
    add("basket_growth_pct", round(100 * (last.basket_usd / first.basket_usd - 1), 1),
        "basket change Sep 2020 -> Apr 2026 (%)", BS, b.iloc[[0, -1]], "100 * (basket Apr 2026 / Sep 2020 - 1)")
    add("sbu_growth_pct", round(100 * (last.sbu_usd / first.sbu_usd - 1), 1),
        "SBU change Sep 2020 -> Apr 2026 (%)", BS, b.iloc[[0, -1]], "100 * (SBU Apr 2026 / Sep 2020 - 1)")


def city_income() -> None:
    c = load(CI)
    means = c.groupby("city").agg(ratio=("income_to_basket", "mean"),
                                  covering=("households_covering_basket_pct", "mean")).sort_values("ratio")
    for city, r in means.iterrows():
        src = c[c.city == city]
        add(f"ratio_mean_{city}", round(r.ratio, 3), f"{city}: mean income/basket over {len(src)} quarters",
            CI, src, "mean income_to_basket, all quarters")
        add(f"covering_mean_{city}", round(r.covering, 1), f"{city}: mean % households covering the basket",
            CI, src, "mean households_covering_basket_pct, all quarters")
    low = c.loc[c.groupby("quarter").income_to_basket.idxmin()]
    for city, n in low.city.value_counts().items():
        add(f"lowest_quarters_{city}", int(n), f"quarters where {city} has the lowest ratio, of {len(low)}", CI,
            low[low.city == city], "per quarter, city with min income_to_basket")
    above = c[c.income_to_basket >= 1]
    for city in ["Cuenca", "Guayaquil", "Machala"]:
        add(f"quarters_ge1_{city}", int((above.city == city).sum()), f"quarters where {city} ratio >= 1.0",
            CI, c[c.city == city], "count income_to_basket >= 1")
    add("households_n_min", int(c.households_n.min()), "smallest city-quarter sample (households)", CI,
        c.loc[[c.households_n.idxmin()]], "min households_n")
    add("households_n_max", int(c.households_n.max()), "largest city-quarter sample (households)", CI,
        c.loc[[c.households_n.idxmax()]], "max households_n")
    add("households_excluded", int(c.households_excluded_no_answer_n.sum()),
        "households excluded for income non-response (999999), all city-quarters", CI, c,
        "sum households_excluded_no_answer_n")
    add("households_used", int(c.households_n.sum()), "households used, all city-quarters", CI, c, "sum households_n")
    add("low_sample_rows", int(c.low_sample.sum()), "city-quarters flagged low_sample", CI, c, "sum low_sample")


def basket_city() -> None:
    d = load(BC)
    groups = d[d.group != "Total"]
    tot = d[d.group == "Total"][["date", "city", "cost_usd"]].rename(columns={"cost_usd": "total"})
    s = groups.merge(tot, on=["date", "city"])
    s["share"] = s.cost_usd / s.total
    g = s[s.city == "Guayaquil"].groupby("group").share.mean()
    src = d[d.city == "Guayaquil"]
    add("gye_misc_share_pct", round(100 * g["Miscellaneous"], 1),
        "Guayaquil: mean share of Miscellaneous in the basket, all months", BC, src,
        "mean of cost_usd(Miscellaneous) / cost_usd(Total), Guayaquil")
    add("gye_top_group", g.idxmax(), "Guayaquil: spending group with the largest mean share", BC, src, "argmax share")
    t = d[d.group == "Total"].groupby("city").cost_usd.mean()
    for city in [t.idxmin(), t.idxmax()]:
        add(f"basket_mean_{city}", round(t[city], 2), f"{city}: mean monthly basket, all months with data", BC,
            d[(d.city == city) & (d.group == "Total")], "mean cost_usd, group Total")


def main() -> None:
    employment()
    basket_sbu()
    city_income()
    basket_city()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} numbers)")
    for r in rows:
        print(f"  {r['key']:<28} {r['value']!s:<10} {r['text']}")


if __name__ == "__main__":
    main()
