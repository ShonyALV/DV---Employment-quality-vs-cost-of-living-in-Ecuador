// Entry point: load the data, build the controls and the four coordinated views, fill the key figures.

import { END, fmt } from './config.js';
import { loadData } from './data.js';
import { createChips, createPeriodControls } from './ui/controls.js';
import { createViewA } from './views/viewA.js';
import { createViewB } from './views/viewB.js';
import { createViewC } from './views/viewC.js';
import { createViewD } from './views/viewD.js';

/** Key figures of the overview, computed from the same CSVs (each one names its source row). */
function keyFigures(data) {
  const last = data.basketSbu.find((d) => +d.date === +END);
  const adequate = data.employment.filter((d) => d.group === 'National' && d.indicator === 'Adequate employment');
  const latestQ = d3.max(data.cityIncome, (d) => d.quarter);
  const qRows = data.cityIncome.filter((d) => d.quarter === latestQ);
  const below = qRows.filter((d) => d.ratio < 1);
  const totals = data.basketCity.filter((d) => d.group === 'Total' && +d.date === +END)
    .sort((a, b) => d3.descending(a.cost, b.cost));

  return [
    { value: fmt.pct0(last.ratio),
      label: `of the national basket (${fmt.usd2(last.basket)}) was covered by the minimum wage (${fmt.usd(last.sbu)}) in ${fmt.month(last.date)}`,
      source: 'basket_vs_sbu_monthly.csv, row 2026-04-01' },
    { value: `${fmt.pct(adequate[0].value)}% → ${fmt.pct(adequate[adequate.length - 1].value)}%`,
      label: `of the labour force had adequate employment, ${fmt.month(adequate[0].date)} → ${fmt.month(adequate[adequate.length - 1].date)} (national)`,
      source: 'employment_rates_monthly.csv, National / Adequate employment' },
    { value: `${below.length} of ${qRows.length}`,
      label: `cities where the median household's labour income was below the city basket in ${latestQ} (${below.map((d) => d.city).join(', ')})`,
      source: `city_income_quarterly.csv, rows ${latestQ}` },
    { value: `${fmt.usd(totals[0].cost - totals[totals.length - 1].cost)}`,
      label: `monthly difference between the most expensive basket (${totals[0].city}, ${fmt.usd2(totals[0].cost)}) and the cheapest (${totals[totals.length - 1].city}, ${fmt.usd2(totals[totals.length - 1].cost)}) in ${fmt.month(END)}`,
      source: 'basket_by_city_monthly.csv, Total, 2026-04-01' },
  ];
}

function renderFigures(container, figures) {
  const items = d3.select(container).selectAll('li').data(figures).join('li').attr('class', 'stat');
  items.append('span').attr('class', 'stat-value').text((d) => d.value);
  items.append('span').attr('class', 'stat-label').text((d) => d.label);
  items.append('span').attr('class', 'stat-source').text((d) => `Source: ${d.source}`);
}

async function main() {
  let data;
  try {
    data = await loadData();
  } catch (err) {
    d3.select('#load-error').style('display', null)
      .text('The data could not be loaded. If you opened this file directly, serve the folder instead: ' +
            'run "python -m http.server" inside web/ and open http://localhost:8000.');
    console.error(err);
    return;
  }
  renderFigures('#key-figures', keyFigures(data));
  createChips(document.querySelector('#group-chips'));
  createPeriodControls(document.querySelector('#period-controls'));
  createViewA(document.querySelector('#viewA'), data);
  createViewB(document.querySelector('#viewB'), data);
  createViewC(document.querySelector('#viewC'), data);
  createViewD(document.querySelector('#viewD'), data);
  document.body.classList.add('is-ready');      // used by the browser tests
}

main();
