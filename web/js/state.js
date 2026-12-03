// Shared state of the dashboard and the event bus that coordinates the views.
//
// D3 concept - d3.dispatch: a tiny event system. Each view registers a listener ("when the period
// changes, update me") and controls call the event ("the period changed"). Views never talk to each
// other directly; they only listen to the dispatcher. This is what makes them "coordinated views".

import { START, END } from './config.js';

export const state = {
  group: 'National',          // R2: which population group view A shows
  period: [START, END],       // R5: first and last month selected (both included)
  city: 'Quito',              // R4: city shown in view D
};

// Three event types. A listener is registered with dispatch.on('period.viewC', fn); the part after the
// dot is a name, so several views can listen to the same event without replacing each other.
export const dispatch = d3.dispatch('group', 'period', 'city');

const sameMonth = (a, b) => a.getTime() === b.getTime();

export function setGroup(group) {
  if (group === state.group) return;
  state.group = group;
  dispatch.call('group', null, group);
}

/** Set the selected period. `source` tells listeners who changed it (to avoid feedback loops). */
export function setPeriod(start, end, source = null) {
  if (start > end) [start, end] = [end, start];
  if (start < START) start = START;
  if (end > END) end = END;
  if (sameMonth(start, state.period[0]) && sameMonth(end, state.period[1])) return;
  state.period = [start, end];
  dispatch.call('period', null, state.period, source);
}

export function setCity(city) {
  if (city === state.city) return;
  state.city = city;
  dispatch.call('city', null, city);
}
