// Pure functions that turn the selected period into the numbers views C and D show.
// They do not touch the page, so the same rules can be checked against Python in the tests.
//
// Rules (also written on the Method page):
//  * View C - a quarter is used when it overlaps the selected period. For each city the bar is the mean of
//    the quarterly ratios (median household labour income / mean city basket of the quarter).
//  * View D - mean monthly cost of each spending group over the selected months that have data.
//    Months without data (May 2023) are skipped and reported, never filled in.

import { CITIES, SPENDING_GROUPS, monthsBetween } from './config.js';

/** Quarters (rows of city_income_quarterly.csv) that overlap the period [start, end]. */
export function quartersInPeriod(cityIncome, [start, end]) {
  return cityIncome.filter((d) => d.start <= end && d3.timeMonth.offset(d.start, 2) >= start);
}

/** One summary per city for view C, sorted from highest to lowest mean ratio. */
export function cityRatios(cityIncome, period) {
  const rows = quartersInPeriod(cityIncome, period);
  // d3.rollups groups rows by a key and reduces each group to a value: [[city, summary], ...]
  const byCity = d3.rollups(rows, (v) => ({
    ratio: d3.mean(v, (d) => d.ratio),
    median: d3.mean(v, (d) => d.median),
    basket: d3.mean(v, (d) => d.basket),
    covering: d3.mean(v, (d) => d.covering),
    households: d3.sum(v, (d) => d.households),
    quarters: v.slice().sort((a, b) => a.start - b.start),
  }), (d) => d.city);
  return byCity
    .map(([city, s]) => ({ city, ...s }))
    .sort((a, b) => d3.descending(a.ratio, b.ratio));
}

/** Labels of the quarters used, e.g. ["2021-Q3", ..., "2025-Q4"]. */
export function quarterLabels(cityIncome, period) {
  return Array.from(new Set(quartersInPeriod(cityIncome, period).map((d) => d.quarter))).sort();
}

/** View D: mean cost per city and spending group over the months of the period that have data. */
export function basketByGroup(basketCity, [start, end]) {
  const rows = basketCity.filter((d) => d.date >= start && d.date <= end && d.group !== 'Total');
  const present = new Set(rows.map((d) => +d.date));
  const wanted = monthsBetween(start, end);
  const missing = wanted.filter((m) => !present.has(+m));
  const means = new Map();                          // "city|group" -> mean cost
  for (const city of CITIES) {
    for (const group of SPENDING_GROUPS) {
      const v = rows.filter((d) => d.city === city && d.group === group);
      means.set(`${city}|${group}`, v.length ? d3.mean(v, (d) => d.cost) : null);
    }
  }
  return { means, monthsUsed: present.size, missing };
}
