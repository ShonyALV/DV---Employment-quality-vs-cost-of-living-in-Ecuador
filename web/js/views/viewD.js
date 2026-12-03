// View D (R4, R5) - what the basket of the selected city is made of: mean monthly cost of each spending
// group over the selected months. Ticks show the other four cities for comparison.
// The brush in view A changes WHICH months are averaged (the values change, not just the opacity).

import { CITIES, SPENDING_GROUPS, COLORS, fmt, MOTION, chartHeight, onResize } from '../config.js';
import { state, dispatch } from '../state.js';
import { basketByGroup } from '../aggregate.js';
import { showTooltip, hideTooltip } from '../ui/tooltip.js';
import { renderTable } from '../ui/table.js';
import { hBarPath } from '../ui/marks.js';

const margin = { top: 8, right: 52, bottom: 26, left: 128 };
const HEIGHT = margin.top + margin.bottom + 42 * SPENDING_GROUPS.length;   // height when the page scrolls

export function createViewD(container, data) {
  const root = d3.select(container);
  root.select('.legend').selectAll('li').data(['selected', 'others']).join('li')
    .call((li) => li.append('span').attr('class', (d) => (d === 'selected' ? 'swatch' : 'tick-key'))
      .style('background', (d) => (d === 'selected' ? COLORS.bar : COLORS.context)))
    .call((li) => li.append('span').attr('class', (d) => `legend-${d}`));

  const svg = root.select('.chart').append('svg').attr('role', 'img').attr('aria-labelledby', 'viewD-title viewD-summary');
  const gPlot = svg.append('g');
  const gGrid = gPlot.append('g').attr('class', 'grid');
  const gX = gPlot.append('g').attr('class', 'axis axis-x');
  const gRows = gPlot.append('g');
  const empty = root.select('.empty');

  const x = d3.scaleLinear();
  const y = d3.scaleBand().domain(SPENDING_GROUPS);
  let width = 0, innerW = 0, innerH = 0;
  let ROW = 42, BAR = 20;                              // row and bar height, recomputed from the space
  const chartNode = root.select('.chart').node();

  function layout() {
    width = Math.max(280, chartNode.clientWidth);
    const height = chartHeight(chartNode, HEIGHT, 90);
    innerW = width - margin.left - margin.right;
    innerH = height - margin.top - margin.bottom;
    ROW = innerH / SPENDING_GROUPS.length;
    BAR = Math.max(10, Math.min(22, ROW * 0.5));
    svg.attr('viewBox', `0 0 ${width} ${height}`).attr('width', width).attr('height', height);
    gPlot.attr('transform', `translate(${margin.left},${margin.top})`);
    x.range([0, innerW]);
    y.range([0, innerH]);
    render(false);
  }

  function render(animate = true) {
    const { means, monthsUsed, missing } = basketByGroup(data.basketCity, state.period);
    const hasData = monthsUsed > 0;
    svg.style('display', hasData ? null : 'none');
    empty.style('display', hasData ? 'none' : null);
    root.selectAll('.viewD-city').text(state.city);
    root.select('.legend-selected').text(state.city);
    root.select('.legend-others').text('Other cities');
    if (!hasData) {
      root.select('#viewD-summary').text('No basket data for this period.');
      root.select('#viewD-months').text(`No INEC basket file for ${missing.map(fmt.month).join(', ')}.`);
      return;
    }
    const max = d3.max(Array.from(means.values()));
    x.domain([0, max * 1.05]).nice();
    const t = svg.transition().duration(animate ? 450 * MOTION : 0);
    gX.attr('transform', `translate(0,${innerH})`)
      .transition(t).call(d3.axisBottom(x).ticks(Math.max(3, Math.floor(innerW / 70))).tickFormat((d) => `$${d}`).tickSizeOuter(0));
    gGrid.selectAll('line').data(x.ticks(Math.max(3, Math.floor(innerW / 70))).slice(1)).join('line')
      .attr('y1', 0).attr('y2', innerH).transition(t).attr('x1', x).attr('x2', x);

    const rowsData = SPENDING_GROUPS.map((g) => ({
      group: g,
      value: means.get(`${state.city}|${g}`),
      others: CITIES.filter((c) => c !== state.city).map((c) => ({ city: c, value: means.get(`${c}|${g}`) })),
    }));
    const rows = gRows.selectAll('g.group-row').data(rowsData, (d) => d.group)
      .join((enter) => {
        const g = enter.append('g').attr('class', 'group-row').attr('transform', (d) => `translate(0,${y(d.group)})`);
        g.append('text').attr('class', 'row-label').attr('x', -10).attr('text-anchor', 'end');
        g.append('path').attr('class', 'bar');
        g.append('g').attr('class', 'ticks');
        g.append('text').attr('class', 'bar-value');
        return g;
      });
    rows.attr('transform', (d) => `translate(0,${y(d.group)})`);   // rows move when the height changes
    const barY = (ROW - BAR) / 2;
    rows.select('.row-label').attr('y', ROW / 2).attr('dy', '0.32em').text((d) => d.group);
    rows.select('.bar').style('fill', COLORS.bar)
      .on('pointermove', (event, d) => tooltip(event, d)).on('pointerleave', hideTooltip)
      .transition(t).attr('d', (d) => hBarPath(0, x(d.value), barY, BAR));
    rows.select('.bar-value').attr('y', ROW / 2).attr('dy', '0.32em')
      .text((d) => fmt.usd(d.value))
      .transition(t).attr('x', (d) => Math.max(x(d.value), d3.max(d.others, (o) => x(o.value))) + 6);
    // Other cities: thin vertical ticks on the same row, with a wide invisible hit area for the tooltip.
    rows.select('.ticks').selectAll('g.tick-mark').data((d) => d.others.map((o) => ({ ...o, group: d.group })), (o) => o.city)
      .join((enter) => {
        const g = enter.append('g').attr('class', 'tick-mark');
        g.append('rect').attr('class', 'tick-hit').attr('width', 12).attr('x', -6);
        g.append('line');
        return g;
      })
      .on('pointermove', (event, o) => showTooltip(event, `${o.city} · ${o.group}`, [{ label: 'mean monthly cost', value: fmt.usd2(o.value) }]))
      .on('pointerleave', hideTooltip)
      .call((g) => g.select('line').attr('y1', barY - 4).attr('y2', barY + BAR + 4))
      .call((g) => g.select('.tick-hit').attr('y', barY - 6).attr('height', BAR + 12))
      .transition(t).attr('transform', (o) => `translate(${x(o.value)},0)`);
    updateText(rowsData, monthsUsed, missing);
  }

  function tooltip(event, d) {
    showTooltip(event, `${state.city} · ${d.group}`, [
      { label: 'mean monthly cost', value: fmt.usd2(d.value), color: COLORS.bar },
      ...d.others.map((o) => ({ label: o.city, value: fmt.usd2(o.value) })),
    ]);
  }

  function updateText(rowsData, monthsUsed, missing) {
    const total = d3.sum(rowsData, (d) => d.value);
    root.select('#viewD-headline').text(`Mean monthly basket: ${fmt.usd(total)}.`);
    root.select('#viewD-months').text(`Mean of ${monthsUsed} month${monthsUsed > 1 ? 's' : ''}.` +
      (missing.length ? ` Missing: ${missing.map(fmt.month).join(', ')} (no INEC file).` : ''));
    root.select('#viewD-summary').text(`${state.city}: ` +
      rowsData.map((d) => `${d.group} ${fmt.usd(d.value)}`).join(', ') + '.');
    renderTable(root.select('.table-view').node(), [
      { label: 'Spending group', value: (d) => d.group },
      ...CITIES.map((c) => ({ label: `${c} (USD)`, value: (d) => fmt.usd2(c === state.city ? d.value : d.others.find((o) => o.city === c).value) })),
    ], rowsData);
  }

  dispatch.on('period.viewD', () => render(true));
  dispatch.on('city.viewD', () => render(true));
  onResize(chartNode, layout);
  layout();
}
