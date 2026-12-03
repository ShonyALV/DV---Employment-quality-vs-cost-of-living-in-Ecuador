// Load the four aggregated CSVs (built by the Python pipeline in src/) and give each column its type.
//
// D3 concept - d3.csv(url, row): downloads a CSV and calls `row` on every line. Everything arrives as
// text, so the row function converts numbers (+text) and dates (d3.timeParse). It returns a Promise.

const parseDate = d3.timeParse('%Y-%m-%d');
const num = (v) => (v === '' || v === undefined ? null : +v);
const bool = (v) => v === 'True' || v === 'true';

export async function loadData(base = 'data/') {
  const [employment, basketSbu, cityIncome, basketCity] = await Promise.all([
    // View A - employment_rates_monthly.csv
    d3.csv(base + 'employment_rates_monthly.csv', (d) => ({
      date: parseDate(d.date),
      group: d.group,
      indicator: d.indicator,
      value: num(d.value_pct),            // null where INEC's file has a blank cell
      recalculated: bool(d.inec_recalculated),
    })),
    // View B - basket_vs_sbu_monthly.csv
    d3.csv(base + 'basket_vs_sbu_monthly.csv', (d) => ({
      date: parseDate(d.date),
      basket: +d.basket_usd,
      sbu: +d.sbu_usd,
      ratio: +d.sbu_to_basket,
      source: d.basket_source,
    })),
    // View C - city_income_quarterly.csv
    d3.csv(base + 'city_income_quarterly.csv', (d) => ({
      quarter: d.quarter,
      start: parseDate(d.quarter_start),
      city: d.city,
      households: +d.households_n,
      excluded: +d.households_excluded_no_answer_n,
      median: +d.median_hh_labour_income_usd,
      basket: +d.basket_mean_usd,
      basketMonths: +d.basket_months_n,
      ratio: +d.income_to_basket,
      covering: +d.households_covering_basket_pct,
    })),
    // View D - basket_by_city_monthly.csv
    d3.csv(base + 'basket_by_city_monthly.csv', (d) => ({
      date: parseDate(d.date),
      city: d.city,
      group: d.group,
      cost: +d.cost_usd,
    })),
  ]);
  return { employment, basketSbu, cityIncome, basketCity };
}
