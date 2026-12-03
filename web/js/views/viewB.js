// View B (R3) - national basket cost vs. the unified basic wage (SBU), monthly step lines, y-axis from 0.
// Focus + context: view A shows the whole period (context); the brush there sets the x-range here (focus).
//
// D3 concepts used here:
//  * d3.line with d3.curveStepAfter: the value holds flat until the next month, which is how a monthly
//    price or a yearly wage really behaves (no invented slope between months).
//  * The y-domain is fixed from 0 to the maximum of the whole period, so zooming in time never
//    exaggerates a change (CLAUDE.md: y-axis from 0).

import { COLORS, fmt, MOTION, chartHeight, onResize } from '../config.js';
import { state, dispatch } from '../state.js';
import { showTooltip, hideTooltip } from '../ui/tooltip.js';
import { renderTable } from '../ui/table.js';

const margin = { top: 14, right: 52, bottom: 26, left: 46 };
const HEIGHT = 260;                                  // height when the page scrolls (small windows)
const SERIES = [
  { key: 'basket', label: 'Basket (national)', color: COLORS.basket },
  { key: 'sbu', label: 'Minimum wage (SBU)', color: COLORS.sbu },
];

export function createViewB(container, data) {
  const root = d3.select(container);
  const rows = data.basketSbu;

  root.select('.legend').selectAll('li').data(SERIES).join('li')
    .call((li) => li.append('span').attr('class', 'line-key').style('background', (d) => d.color))
    .call((li) => li.append('span').text((d) => d.label));

  const svg = root.select('.chart').append('svg').attr('role', 'img').attr('aria-labelledby', 'viewB-title viewB-summary');
  const gPlot = svg.append('g');
  const gGrid = gPlot.append('g').attr('class', 'grid');
  const gX = gPlot.append('g').attr('class', 'axis axis-x');
  const gY = gPlot.append('g').attr('class', 'axis axis-y');
  const gLines = gPlot.append('g');
  const gEnd = gPlot.append('g').attr('class', 'end-labels');
  const crosshair = gPlot.append('line').attr('class', 'crosshair').style('opacity', 0);
  const hit = gPlot.append('rect').attr('class', 'hit');

  const x = d3.scaleTime();
  const yMax = Math.ceil(d3.max(rows, (d) => d.basket) / 100) * 100;
  const y = d3.scaleLinear().domain([0, yMax]);
  let width = 0, innerW = 0, innerH = 0;
  const chartNode = root.select('.chart').node();

  function visibleRows() {
    const [s, e] = state.period;
    const v = rows.filter((d) => d.date >= s && d.date <= e);
    // Repeat the last month at the start of the next one so its step has a visible width.
    const last = v[v.length - 1];
    return [...v, { ...last, date: d3.timeMonth.offset(last.date, 1), ghost: true }];
  }

  function layout() {
    width = Math.max(280, chartNode.clientWidth);
    const height = chartHeight(chartNode, HEIGHT, 90);
    innerW = width - margin.left - margin.right;
    innerH = height - margin.top - margin.bottom;
    svg.attr('viewBox', `0 0 ${width} ${height}`).attr('width', width).attr('height', height);
    gPlot.attr('transform', `translate(${margin.left},${margin.top})`);
    x.range([0, innerW]);
    y.range([innerH, 0]);
    const yTicks = innerH < 170 ? 3 : 5;
    gY.call(d3.axisLeft(y).ticks(yTicks).tickFormat((d) => `$${d}`).tickSizeOuter(0));
    gGrid.selectAll('line').data(y.ticks(yTicks).slice(1)).join('line')
      .attr('x1', 0).attr('x2', innerW).attr('y1', y).attr('y2', y);
    crosshair.attr('y1', 0).attr('y2', innerH);
    hit.attr('width', innerW).attr('height', innerH)
      .on('pointermove', pointerMove).on('pointerleave', pointerLeave);
    render(false);
  }

  function render(animate = true) {
    const v = visibleRows();
    x.domain([v[0].date, v[v.length - 1].date]);
    const months = (v.length - 1);
    const axis = d3.axisBottom(x).tickSizeOuter(0);
    if (months > 24) axis.ticks(d3.timeYear).tickFormat(d3.timeFormat('%Y'));
    else axis.ticks(Math.min(6, Math.max(2, Math.floor(innerW / 80)))).tickFormat(d3.timeFormat('%b %Y'));
    (animate ? gX.transition().duration(400 * MOTION) : gX).attr('transform', `translate(0,${innerH})`).call(axis);

    const line = (key) => d3.line().x((d) => x(d.date)).y((d) => y(d[key])).curve(d3.curveStepAfter);
    const paths = gLines.selectAll('path').data(SERIES, (d) => d.key).join('path')
      .attr('class', 'series-line').style('stroke', (d) => d.color);
    (animate ? paths.transition().duration(400 * MOTION) : paths).attr('d', (d) => line(d.key)(v));

    // Direct labels at the right end: the value of the last selected month (labels in text colour).
    const last = v[v.length - 2];
    let yb = y(last.basket), ys = y(last.sbu);
    if (Math.abs(yb - ys) < 14) ys = yb + 14;
    gEnd.selectAll('text').data([['basket', yb, last.basket], ['sbu', ys, last.sbu]]).join('text')
      .attr('x', innerW + 6).attr('y', (d) => d[1]).attr('dy', '0.32em')
      .text((d) => fmt.usd(d[2]));
    updateText();
  }

  const bisect = d3.bisector((d) => d.date).left;
  function pointerMove(event) {
    const v = visibleRows().filter((d) => !d.ghost);
    const [px] = d3.pointer(event);
    const i = Math.max(0, Math.min(v.length - 1, bisect(v, x.invert(px)) - 1));
    const row = v[i];
    crosshair.attr('x1', x(row.date)).attr('x2', x(row.date)).style('opacity', 1);
    showTooltip(event, fmt.month(row.date), [
      { label: 'Basket', value: fmt.usd2(row.basket), color: COLORS.basket },
      { label: 'SBU', value: fmt.usd(row.sbu), color: COLORS.sbu },
      { label: 'SBU covers of the basket', value: fmt.pct0(row.ratio) },
    ]);
  }
  function pointerLeave() { crosshair.style('opacity', 0); hideTooltip(); }

  function updateText() {
    const [s, e] = state.period;
    const v = rows.filter((d) => d.date >= s && d.date <= e);
    const last = v[v.length - 1];
    const mean = d3.mean(v, (d) => d.ratio);
    root.select('#viewB-headline').text(
      `${fmt.month(last.date)}: the minimum wage (${fmt.usd(last.sbu)}) covered ${fmt.pct0(last.ratio)} of the ` +
      `basket (${fmt.usd2(last.basket)}) · period mean ${fmt.pct0(mean)}`);
    root.select('#viewB-summary').text(
      `Basket from ${fmt.usd2(v[0].basket)} in ${fmt.month(v[0].date)} to ${fmt.usd2(last.basket)} in ` +
      `${fmt.month(last.date)}; SBU from ${fmt.usd(v[0].sbu)} to ${fmt.usd(last.sbu)}.`);
    renderTable(root.select('.table-view').node(), [
      { label: 'Month', value: (d) => fmt.month(d.date) },
      { label: 'Basket (USD)', value: (d) => fmt.usd2(d.basket) },
      { label: 'SBU (USD)', value: (d) => fmt.usd(d.sbu) },
      { label: 'SBU / basket', value: (d) => fmt.pct0(d.ratio) },
    ], v);
  }

  dispatch.on('period.viewB', () => render(true));
  onResize(chartNode, layout);
  layout();
}
