// Table view: every chart has a plain HTML table with the same numbers (accessibility; tooltips never
// gate a value). Rendered inside a <details> element under each chart.

export function renderTable(container, columns, rows) {
  const root = d3.select(container);
  root.selectAll('*').remove();
  const table = root.append('table').attr('class', 'data-table');
  table.append('thead').append('tr').selectAll('th').data(columns).join('th')
    .attr('scope', 'col').text((c) => c.label);
  table.append('tbody').selectAll('tr').data(rows).join('tr')
    .selectAll('td').data((row) => columns.map((c) => c.value(row))).join('td')
    .text((v) => v);
}
