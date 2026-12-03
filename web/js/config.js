// Shared constants: study period, categories, colours and number formats.
// `d3` is a global loaded from web/vendor/d3.v7.min.js (see index.html).

// ---------------------------------------------------------------- period
// Months are represented by the Date of their first day (local time).
export const START = new Date(2020, 8, 1);   // Sep 2020 (JavaScript months start at 0)
export const END = new Date(2026, 3, 1);     // Apr 2026, last month included
export const RECALC = [new Date(2020, 8, 1), new Date(2021, 4, 1)]; // INEC recalculation: Sep 2020 - May 2021

// ---------------------------------------------------------------- categories
export const GROUPS = ['National', 'Urban', 'Rural', 'Men', 'Women'];
export const CITIES = ['Quito', 'Guayaquil', 'Cuenca', 'Machala', 'Ambato'];
export const SPENDING_GROUPS = ['Food and beverages', 'Housing', 'Clothing', 'Miscellaneous'];

// Composition of the labour force, bottom to top of the stacked area (sums to 100 %).
export const COMPOSITION = [
  'Adequate employment',
  'Underemployment',
  'Other non-full employment',
  'Unpaid employment',
  'Unclassified employment',
  'Unemployment',
];

// Okabe-Ito palette (colour-blind safe). Colour follows the category, never its rank, and never changes
// when the selection changes. The values are CSS custom properties defined in css/style.css, once for the
// light theme and once for the dark theme, so a theme change recolours the charts without redrawing them.
// Because of that they must be applied with .style('fill', ...), not .attr('fill', ...): SVG attributes do
// not understand var(). Both sets were validated with the dataviz palette checker (all checks pass).
export const COLORS = {
  'Adequate employment': 'var(--c-adequate)',
  'Underemployment': 'var(--c-under)',
  'Other non-full employment': 'var(--c-other)',
  'Unpaid employment': 'var(--c-unpaid)',
  'Unclassified employment': 'var(--c-unclass)',
  'Unemployment': 'var(--c-unemp)',
  basket: 'var(--c-basket)',
  sbu: 'var(--c-sbu)',
  bar: 'var(--c-bar)',
  barMuted: 'var(--c-bar-muted)',
  context: 'var(--c-context)',
};

// ---------------------------------------------------------------- layout
// Desktop windows at least this large show the whole dashboard on one screen: the charts take the height
// the CSS grid gives them. Keep in sync with the @media rule "one screen" in css/style.css.
export const FIT = window.matchMedia('(min-width: 1200px) and (min-height: 640px)');

/** Chart height: the height of its container in one-screen mode (never below `min`), else `fallback`. */
export function chartHeight(node, fallback, min = 120) {
  return FIT.matches ? Math.max(min, Math.floor(node.clientHeight)) : fallback;
}

/** Call `layout` when the chart container changes size (width, or height in one-screen mode). */
export function onResize(node, layout) {
  let last = [0, 0];
  new ResizeObserver(() => {
    const size = [node.clientWidth, FIT.matches ? node.clientHeight : 0];
    if (Math.abs(size[0] - last[0]) > 4 || Math.abs(size[1] - last[1]) > 4) {
      last = size;
      layout();
    }
  }).observe(node);
  FIT.addEventListener('change', layout);
}

// ---------------------------------------------------------------- formats
export const fmt = {
  pct: d3.format('.1f'),                      // 34.3
  pct0: d3.format('.0%'),                     // 0.58 -> 58%
  usd: d3.format('$,.0f'),                    // $829
  usd2: d3.format('$,.2f'),                   // $828.97
  ratio: d3.format('.2f'),                    // 0.92
  int: d3.format(','),                        // 2,311
  month: d3.timeFormat('%b %Y'),              // Sep 2020
  monthShort: d3.timeFormat('%b %y'),
  iso: d3.timeFormat('%Y-%m-%d'),
};

/** Quarter label of a month: 2025-10-01 -> "2025-Q4". */
export function quarterOf(date) {
  return `${date.getFullYear()}-Q${Math.floor(date.getMonth() / 3) + 1}`;
}

/** Every month between a and b, both included. */
export function monthsBetween(a, b) {
  return d3.timeMonths(a, d3.timeMonth.offset(b, 1));
}

// 0 when the reader asked the system for reduced motion, so D3 transitions become instant.
export const MOTION = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1;
