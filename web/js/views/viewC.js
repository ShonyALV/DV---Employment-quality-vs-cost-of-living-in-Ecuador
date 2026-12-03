// View C (R4, R5) - can the median household's labour income buy the city basket?
// Bar = mean over the selected quarters of (median household labour income / mean city basket).
// Dots = each quarter. Reference line at 1.0 (income = basket). Click or Enter on a city -> view D.
//
// The brush in view A changes WHICH quarters are used, so the bars are recomputed (not just faded):
// this answers the instructor's feedback #1.
//
// D3 concepts used here:
//  * d3.scaleBand gives each city a horizontal band (a row); .bandwidth() is its height.
//  * Keyed data join on cities: when the order changes, each row moves (transition) instead of being
//    redrawn, so the eye can follow a city.

import { CITIES, COLORS, fmt, MOTION, chartHeight, onResize } from '../config.js';
import { state, dispatch, setCity } from '../state.js';
import { cityRatios, quarterLabels, quartersInPeriod } from '../aggregate.js';
import { showTooltip, hideTooltip } from '../ui/tooltip.js';
import { renderTable } from '../ui/table.js';
import { hBarPath, asButton } from '../ui/marks.js';

const margin = { top: 22, right: 44, bottom: 26, left: 84 };
const HEIGHT = margin.top + margin.bottom + 42 * CITIES.length;   // height when the page scrolls

// Quarters of the study period without city income, and why (docs/data_notes.md).
const NOT_PUBLISHED = 'not published by INEC';
const NO_HOUSEHOLD_ID = 'no household ID in the file';
const NO_DATA = [
  { quarter: '2020-Q4', start: new Date(2020, 9, 1), why: NOT_PUBLISHED },
  { quarter: '2021-Q1', start: new Date(2021, 0, 1), why: NO_HOUSEHOLD_ID },
  { quarter: '2021-Q2', start: new Date(2021, 3, 1), why: NOT_PUBLISHED },
  { quarter: '2026-Q1', start: new Date(2026, 0, 1), why: NOT_PUBLISHED },
];

export function createViewC(container, data) {
  const root = d3.select(container);
  const svg = root.select('.chart').append('svg').attr('role', 'img').attr('aria-labelledby', 'viewC-title viewC-summary');
  const gPlot = svg.append('g');
  const gX = gPlot.append('g').attr('class', 'axis axis-x');
  const gRef = gPlot.append('g').attr('class', 'reference');
  const gRows = gPlot.append('g');
  const empty = root.select('.empty');

  const x = d3.scaleLinear();
  const y = d3.scaleBand().paddingInner(0).paddingOuter(0);
  const xMax = Math.max(1.25, d3.max(data.cityIncome, (d) => d.ratio)) * 1.04;   // fixed across periods
  let width = 0, innerW = 0, innerH = 0;
  let ROW = 42, BAR = 20;                              // row and bar height, recomputed from the space
  const chartNode = root.select('.chart').node();

  function layout() {
    width = Math.max(280, chartNode.clientWidth);
    const height = chartHeight(chartNode, HEIGHT, 100);
    innerW = width - margin.left - margin.right;
    innerH = height - margin.top - margin.bottom;
    ROW = innerH / CITIES.length;
    BAR = Math.max(10, Math.min(20, ROW * 0.5));
    svg.attr('viewBox', `0 0 ${width} ${height}`).attr('width', width).attr('height', height);
    gPlot.attr('transform', `translate(${margin.left},${margin.top})`);
    x.domain([0, xMax]).range([0, innerW]);
    y.range([0, innerH]);
    gX.attr('transform', `translate(0,${innerH})`)
      .call(d3.axisBottom(x).ticks(Math.max(3, Math.floor(innerW / 70))).tickFormat(d3.format('.1f')).tickSizeOuter(0));
    gRef.selectAll('line').data([1]).join('line')
      .attr('x1', x).attr('x2', x).attr('y1', -6).attr('y2', innerH);
    gRef.selectAll('text').data([1]).join('text')
      .attr('x', x).attr('y', -10).attr('text-anchor', 'middle').text('1.0 = income equals basket');
    render(false);
  }

  function render(animate = true) {
    const summary = cityRatios(data.cityIncome, state.period);
    const hasData = summary.length > 0;
    svg.style('display', hasData ? null : 'none');
    empty.style('display', hasData ? 'none' : null);
    y.domain(summary.map((d) => d.city));
    const t = svg.transition().duration(animate ? 450 * MOTION : 0);

    // One <g> per city, keyed by city name.
    const rows = gRows.selectAll('g.city-row')
      .data(summary, (d) => d.city)
      .join((enter) => {
        const g = enter.append('g').attr('class', 'city-row')
          .attr('transform', (d) => `translate(0,${y(d.city)})`);
        g.append('rect').attr('class', 'row-hit');
        g.append('text').attr('class', 'row-label').attr('x', -10).attr('text-anchor', 'end');
        g.append('path').attr('class', 'bar');
        g.append('g').attr('class', 'dots');
        g.append('text').attr('class', 'bar-value');
        asButton(g, (d) => setCity(d.city));
        g.on('pointermove', (event, d) => tooltip(event, d))
          .on('pointerleave', hideTooltip)
          .on('focus', (event, d) => tooltip(event, d))
          .on('blur', hideTooltip);
        return g;
      });

    rows.transition(t).attr('transform', (d) => `translate(0,${y(d.city)})`);
    rows.classed('is-selected', (d) => d.city === state.city)
      .attr('aria-pressed', (d) => String(d.city === state.city))
      .attr('aria-label', (d) => `${d.city}: median household labour income is ${fmt.ratio(d.ratio)} times the ` +
        `basket (mean of ${d.quarters.length} quarters). Press to show its basket in view D.`);
    rows.select('.row-hit').attr('x', -margin.left).attr('y', 0).attr('width', innerW + margin.left + margin.right).attr('height', ROW);
    rows.select('.row-label').attr('y', ROW / 2).attr('dy', '0.32em').text((d) => d.city);
    const barY = (ROW - BAR) / 2;
    rows.select('.bar')
      .style('fill', (d) => (d.city === state.city ? COLORS.bar : COLORS.barMuted))
      .transition(t).attr('d', (d) => hBarPath(0, x(d.ratio), barY, BAR));
    rows.select('.bar-value')
      .attr('y', ROW / 2).attr('dy', '0.32em')
      .text((d) => fmt.ratio(d.ratio))
      // placed after the bar and after every quarter dot, so the label never covers a mark
      .transition(t).attr('x', (d) => Math.max(x(d.ratio), d3.max(d.quarters, (q) => x(q.ratio))) + 8);
    // Each quarter as a small dot on the row (shows the spread behind the mean).
    rows.select('.dots').selectAll('circle')
      .data((d) => d.quarters, (q) => q.quarter)
      .join('circle')
      .attr('r', 3.5)
      .attr('cy', ROW / 2)
      .attr('cx', (q) => x(q.ratio));
    updateText(summary);
  }

  function tooltip(event, d) {
    showTooltip(event, `${d.city} · mean of ${d.quarters.length} quarter${d.quarters.length > 1 ? 's' : ''}`, [
      { label: 'income / basket', value: fmt.ratio(d.ratio) },
      { label: 'median household income', value: fmt.usd(d.median) },
      { label: 'city basket', value: fmt.usd(d.basket) },
      { label: 'of households cover it', value: `${fmt.pct(d.covering)}%` },
      { label: 'households in sample', value: fmt.int(d.households) },
    ]);
  }

  function updateText(summary) {
    const used = quarterLabels(data.cityIncome, state.period);
    const [s, e] = state.period;
    const missing = NO_DATA.filter((q) => q.start <= e && d3.timeMonth.offset(q.start, 2) >= s);
    const usedText = used.length
      ? `Quarters used: ${used[0]}${used.length > 1 ? ` to ${used[used.length - 1]}` : ''} (${used.length}).`
      : 'No city income data for this period.';
    // Missing quarters grouped by reason: "Missing: 2020-Q4, 2021-Q2 (microdata not published by INEC)."
    const missText = missing.length
      ? ` Missing: ${d3.groups(missing, (q) => q.why).map(([why, qs]) => `${qs.map((q) => q.quarter).join(', ')} (${why})`).join('; ')}.`
      : '';
    root.select('#viewC-quarters').text(usedText + missText);
    root.select('#viewC-summary').text(summary.length
      ? `Ranking: ${summary.map((d) => `${d.city} ${fmt.ratio(d.ratio)}`).join(', ')}. ` +
        `${summary.filter((d) => d.ratio < 1).length} of ${summary.length} cities below 1.0.`
      : 'No city income data for this period.');
    renderTable(root.select('.table-view').node(), [
      { label: 'City', value: (d) => d.city },
      { label: 'Quarter', value: (d) => d.quarter },
      { label: 'Median household labour income (USD)', value: (d) => fmt.usd(d.median) },
      { label: 'City basket (USD)', value: (d) => fmt.usd2(d.basket) },
      { label: 'Income / basket', value: (d) => fmt.ratio(d.ratio) },
      { label: 'Households covering basket (%)', value: (d) => fmt.pct(d.covering) },
      { label: 'Households (n)', value: (d) => fmt.int(d.households) },
    ], quartersInPeriod(data.cityIncome, state.period)
      .slice().sort((a, b) => d3.ascending(a.city, b.city) || a.start - b.start));
  }

  dispatch.on('period.viewC', () => render(true));
  dispatch.on('city.viewC', () => render(false));
  onResize(chartNode, layout);
  layout();
}
