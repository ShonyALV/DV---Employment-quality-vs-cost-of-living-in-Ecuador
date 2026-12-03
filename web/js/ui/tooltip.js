// One shared tooltip for the whole page. Content is built with textContent (never innerHTML), because
// labels come from data files.
//
// rows: [{ label, value, color? }]  -> the value is the strong element, the label is secondary.

const tip = d3.select('body').append('div').attr('class', 'tooltip').attr('role', 'status').style('opacity', 0);

export function showTooltip(event, title, rows) {
  tip.selectAll('*').remove();
  tip.append('div').attr('class', 'tooltip-title').text(title);
  for (const r of rows) {
    const line = tip.append('div').attr('class', 'tooltip-row');
    if (r.color) line.append('span').attr('class', 'tooltip-key').style('background', r.color);
    line.append('strong').text(r.value);
    line.append('span').attr('class', 'tooltip-label').text(r.label);
  }
  // Position near the pointer, or near the focused element when the keyboard is used.
  let x, y;
  if (event && event.clientX !== undefined && event.type !== 'focus') {
    x = event.clientX; y = event.clientY;
  } else {
    const box = event.target.getBoundingClientRect();
    x = box.left + box.width / 2; y = box.top;
  }
  const node = tip.node();
  const w = node.offsetWidth, h = node.offsetHeight;
  const left = Math.min(Math.max(8, x + 14), window.innerWidth - w - 8);
  const top = y + 14 + h > window.innerHeight ? y - h - 14 : y + 14;
  tip.style('left', `${left + window.scrollX}px`).style('top', `${top + window.scrollY}px`).style('opacity', 1);
}

export function hideTooltip() {
  tip.style('opacity', 0);
}
