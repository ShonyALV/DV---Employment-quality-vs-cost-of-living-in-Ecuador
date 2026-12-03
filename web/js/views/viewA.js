// View A (R1, R2, R5) - composition of the labour force over time: 100 % stacked area, monthly.
// The brush drawn on this view selects the period for views B, C and D.
//
// D3 concepts used here:
//  * Scales (d3.scaleTime, d3.scaleLinear) map data values to pixels: x(date) -> horizontal position,
//    y(percent) -> vertical position. .domain() is the data range, .range() the pixel range.
//  * d3.stack turns rows {Adequate: 34, Underemployment: 19, ...} into layers [y0, y1] stacked on top of
//    each other; d3.area draws each layer as a filled shape between y0 and y1.
//  * d3.brushX is a draggable horizontal selection. It reports pixel positions; x.invert() converts them
//    back to dates.

import { START, END, RECALC, GROUPS, COMPOSITION, COLORS, fmt, MOTION, chartHeight, onResize } from '../config.js';
import { state, dispatch, setPeriod } from '../state.js';
import { showTooltip, hideTooltip } from '../ui/tooltip.js';
import { renderTable } from '../ui/table.js';

const margin = { top: 26, right: 12, bottom: 26, left: 40 };
const HEIGHT = 300;                                  // height when the page scrolls (small windows)

export function createViewA(container, data) {
  const root = d3.select(container);

  // ---- reshape: one row per month with the six composition values, for each group
  const byGroup = new Map();
  for (const g of GROUPS) {
    const rows = data.employment.filter((d) => d.group === g && COMPOSITION.includes(d.indicator));
    const wide = d3.rollups(rows, (v) => Object.fromEntries(v.map((d) => [d.indicator, d.value])), (d) => +d.date)
      .map(([t, values]) => ({ date: new Date(t), ...values }))
      .sort((a, b) => a.date - b.date);
    byGroup.set(g, wide);
  }

  // ---- legend (HTML): same order as the stack, bottom layer first
  const legend = root.select('.legend');
  legend.selectAll('li').data(COMPOSITION).join('li')
    .call((li) => li.append('span').attr('class', 'swatch').style('background', (d) => COLORS[d]))
    .call((li) => li.append('span').text((d) => d));

  // ---- SVG skeleton. Elements are created once; render() only updates their attributes.
  const svg = root.select('.chart').append('svg')
    .attr('role', 'img')
    .attr('aria-labelledby', 'viewA-title viewA-summary');
  const gPlot = svg.append('g');
  const gGrid = gPlot.append('g').attr('class', 'grid');
  const gAreas = gPlot.append('g').attr('class', 'areas');
  const gRecalc = gPlot.append('g').attr('class', 'recalc');
  const gX = gPlot.append('g').attr('class', 'axis axis-x');
  const gY = gPlot.append('g').attr('class', 'axis axis-y');
  const crosshair = gPlot.append('line').attr('class', 'crosshair').style('opacity', 0);
  const gBrush = gPlot.append('g').attr('class', 'brush');

  const x = d3.scaleTime().domain([START, END]);
  const y = d3.scaleLinear().domain([0, 100]);
  // A blank cell in INEC's file (null) is stacked as 0 so the layers above keep their place; the tooltip
  // and the table say "no data" for it (see the note under the chart).
  const stack = d3.stack().keys(COMPOSITION).value((d, key) => d[key] ?? 0);
  const area = d3.area()
    .x((d) => x(d.data.date))
    .y0((d) => y(d[0]))
    .y1((d) => y(d[1]));                            // straight segments between months: no invented shape

  const brush = d3.brushX().on('brush end', brushed);
  let width = 0;
  let innerW = 0;
  let innerH = 0;
  const chartNode = root.select('.chart').node();

  function layout() {
    width = Math.max(280, chartNode.clientWidth);
    const height = chartHeight(chartNode, HEIGHT, 90);
    innerW = width - margin.left - margin.right;
    innerH = height - margin.top - margin.bottom;
    svg.attr('viewBox', `0 0 ${width} ${height}`).attr('width', width).attr('height', height);
    gPlot.attr('transform', `translate(${margin.left},${margin.top})`);
    x.range([0, innerW]);
    y.range([innerH, 0]);

    // Axes: d3.axisBottom/axisLeft draw ticks and labels from a scale.
    const yearTicks = d3.timeYears(d3.timeYear.ceil(START), END);
    gX.attr('transform', `translate(0,${innerH})`)
      .call(d3.axisBottom(x).tickValues(yearTicks).tickFormat(d3.timeFormat('%Y')).tickSizeOuter(0));
    gY.call(d3.axisLeft(y).tickValues(innerH < 160 ? [0, 50, 100] : [0, 25, 50, 75, 100]).tickFormat((d) => `${d}%`).tickSizeOuter(0));
    gGrid.selectAll('line').data(innerH < 160 ? [50] : [25, 50, 75]).join('line')
      .attr('x1', 0).attr('x2', innerW).attr('y1', y).attr('y2', y);

    // Shaded period recalculated by INEC (R5).
    const x0 = x(RECALC[0]);
    const x1 = x(d3.timeMonth.offset(RECALC[1], 1));
    gRecalc.selectAll('rect').data([0]).join('rect')
      .attr('x', x0).attr('y', 0).attr('width', x1 - x0).attr('height', innerH);
    gRecalc.selectAll('text').data([0]).join('text')
      .attr('x', x0).attr('y', -8)
      .text(innerW > 520 ? 'INEC recalculated (Sep 2020 – May 2021)' : 'INEC recalc.');

    crosshair.attr('y1', 0).attr('y2', innerH);
    brush.extent([[0, 0], [innerW, innerH]]);
    gBrush.call(brush);
    gBrush.select('.overlay')
      .on('pointermove.tip', pointerMove)
      .on('pointerleave.tip', pointerLeave);
    gBrush.select('.selection')
      .on('pointermove.tip', pointerMove)
      .on('pointerleave.tip', pointerLeave);
    render(false);
    moveBrush();
  }

  // ---- draw the layers for the selected group
  function render(animate = true) {
    const rows = byGroup.get(state.group);
    const layers = stack(rows);
    // D3 concept - data join with a key: each layer is matched to its <path> by its name (d.key), so when
    // the group changes the same path morphs to its new shape instead of being recreated.
    const paths = gAreas.selectAll('path')
      .data(layers, (d) => d.key)
      .join('path')
      .attr('class', 'layer')
      .style('fill', (d) => COLORS[d.key]);          // a CSS variable, so it follows the theme
    // D3 concept - transition: .transition().duration(ms) animates attributes from old to new values.
    (animate ? paths.transition().duration(500 * MOTION) : paths).attr('d', area);
    updateText();
  }

  // ---- brush: pixels -> months -> shared state
  function brushed(event) {
    if (!event.sourceEvent) return;                 // moved by code (moveBrush), not by the user
    if (!event.selection) {                         // a click without dragging clears the selection
      setPeriod(START, END, 'brush');
      return;
    }
    const [a, b] = event.selection.map(x.invert);
    const start = d3.timeMonth.round(a);
    const end = d3.timeMonth.round(b);
    setPeriod(start, end, 'brush');
    if (event.type === 'end') moveBrush();          // snap the rectangle to whole months
  }

  function moveBrush() {
    const [s, e] = state.period;
    if (+s === +START && +e === +END) {
      gBrush.call(brush.move, null);                // whole period = no rectangle
      return;
    }
    const pad = (x(d3.timeMonth.offset(START, 1)) - x(START)) * 0.45;   // keep single months visible
    gBrush.call(brush.move, [Math.max(0, x(s) - pad), Math.min(innerW, x(e) + pad)]);
  }

  // ---- crosshair + tooltip: snap to the nearest month
  const bisect = d3.bisector((d) => d.date).center;
  function pointerMove(event) {
    const rows = byGroup.get(state.group);
    const [px] = d3.pointer(event, gPlot.node());
    const row = rows[bisect(rows, x.invert(px))];
    crosshair.attr('x1', x(row.date)).attr('x2', x(row.date)).style('opacity', 1);
    const lines = COMPOSITION.slice().reverse().map((k) => ({
      label: k, color: COLORS[k], value: row[k] === null ? 'no data' : `${fmt.pct(row[k])}%`,
    }));
    showTooltip(event, `${fmt.month(row.date)} · ${state.group}`, lines);
  }
  function pointerLeave() {
    crosshair.style('opacity', 0);
    hideTooltip();
  }

  // ---- text alternative and table view
  function updateText() {
    const rows = byGroup.get(state.group);
    const [s, e] = state.period;
    const first = rows.find((d) => +d.date === +s);
    const last = rows.find((d) => +d.date === +e);
    root.select('#viewA-group').text(state.group);
    root.select('#viewA-summary').text(
      `${state.group}. Adequate employment was ${fmt.pct(first['Adequate employment'])}% of the labour force in ` +
      `${fmt.month(s)} and ${fmt.pct(last['Adequate employment'])}% in ${fmt.month(e)}; unemployment ` +
      `${fmt.pct(first.Unemployment)}% and ${fmt.pct(last.Unemployment)}%.`);
    const inPeriod = rows.filter((d) => d.date >= s && d.date <= e);
    renderTable(root.select('.table-view').node(),
      [{ label: 'Month', value: (d) => fmt.month(d.date) },
        ...COMPOSITION.map((k) => ({ label: `${k} (%)`, value: (d) => (d[k] === null ? 'no data' : fmt.pct(d[k])) }))],
      inPeriod);
  }

  dispatch.on('group.viewA', () => render(true));
  dispatch.on('period.viewA', (period, source) => {
    if (source !== 'brush') moveBrush();
    updateText();
  });
  onResize(chartNode, layout);
  layout();
}
