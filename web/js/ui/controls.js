// Controls in the filter row above the dashboard:
//  * group chips (R2) - a radio group: Tab to enter, arrow keys to move, Space/Enter to select;
//  * period selectors (R5) - keyboard alternative to the brush: start month, end month and presets.

import { GROUPS, START, END, fmt, monthsBetween } from '../config.js';
import { state, dispatch, setGroup, setPeriod } from '../state.js';

export function createChips(container) {
  const root = d3.select(container);
  // D3 concept - data join: .selectAll('button').data(GROUPS).join('button') creates one button per
  // group. The array is the "data"; D3 matches it to elements and creates the missing ones.
  const chips = root.selectAll('button')
    .data(GROUPS)
    .join('button')
    .attr('type', 'button')
    .attr('class', 'chip')
    .attr('role', 'radio')
    .attr('data-group', (d) => d)
    .text((d) => d)
    .on('click', (event, d) => setGroup(d))
    .on('keydown', (event, d) => {
      const i = GROUPS.indexOf(d);
      let next = null;
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = GROUPS[(i + 1) % GROUPS.length];
      if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = GROUPS[(i - 1 + GROUPS.length) % GROUPS.length];
      if (next) {
        event.preventDefault();
        setGroup(next);
        root.select(`[data-group="${next}"]`).node().focus();
      }
    });

  function update() {
    chips.attr('aria-checked', (d) => String(d === state.group))
      .attr('tabindex', (d) => (d === state.group ? 0 : -1))   // roving tabindex: one tab stop
      .classed('is-active', (d) => d === state.group);
  }
  dispatch.on('group.chips', update);
  update();
}

export function createPeriodControls(container) {
  const root = d3.select(container);
  const months = monthsBetween(START, END);
  const startSel = root.select('#period-start');
  const endSel = root.select('#period-end');
  for (const sel of [startSel, endSel]) {
    sel.selectAll('option').data(months).join('option')
      .attr('value', (d) => fmt.iso(d))
      .text((d) => fmt.month(d));
  }
  const parse = d3.timeParse('%Y-%m-%d');
  startSel.on('change', function () { setPeriod(parse(this.value), state.period[1], 'select'); });
  endSel.on('change', function () { setPeriod(state.period[0], parse(this.value), 'select'); });

  // Presets: the whole period and each full calendar year inside it.
  const presets = [{ label: 'All', range: [START, END] }];
  for (let y = 2021; y <= 2025; y++) presets.push({ label: String(y), range: [new Date(y, 0, 1), new Date(y, 11, 1)] });
  root.select('.presets').selectAll('button').data(presets).join('button')
    .attr('type', 'button')
    .attr('class', 'preset')
    .text((d) => d.label)
    .on('click', (event, d) => setPeriod(d.range[0], d.range[1], 'preset'));

  function update() {
    startSel.property('value', fmt.iso(state.period[0]));
    endSel.property('value', fmt.iso(state.period[1]));
    root.selectAll('.preset').attr('aria-pressed', (d) =>
      String(+d.range[0] === +state.period[0] && +d.range[1] === +state.period[1]));
    root.select('#period-label').text(`${fmt.month(state.period[0])} – ${fmt.month(state.period[1])}`);
  }
  dispatch.on('period.controls', update);
  update();
}
