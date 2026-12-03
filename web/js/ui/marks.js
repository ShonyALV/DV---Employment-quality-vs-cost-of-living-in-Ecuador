// Shared mark shapes.

/** Horizontal bar from x0 to x1: square at the baseline, 4px rounded at the data end. */
export function hBarPath(x0, x1, y, h, r = 4) {
  const w = x1 - x0;
  if (!(w > 0)) return '';
  r = Math.min(r, w, h / 2);
  return `M${x0},${y}H${x1 - r}A${r},${r} 0 0 1 ${x1},${y + r}V${y + h - r}` +
    `A${r},${r} 0 0 1 ${x1 - r},${y + h}H${x0}Z`;
}

/** Make an SVG group behave like a button for mouse and keyboard (Enter / Space). */
export function asButton(selection, onActivate) {
  selection
    .attr('tabindex', 0)
    .attr('role', 'button')
    .on('click', (event, d) => onActivate(d))
    .on('keydown', (event, d) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        onActivate(d);
      }
    });
}
