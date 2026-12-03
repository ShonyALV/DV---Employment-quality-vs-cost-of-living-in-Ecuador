// Data page: fill the row counts and the minimum-wage table from the CSV files themselves,
// so the page can never disagree with the data.

import { renderTable } from '../ui/table.js';

d3.selectAll('#files tr').each(async function () {
  const row = d3.select(this);
  const rows = await d3.csv(`data/${row.attr('data-file')}`);
  row.select('.rows').text(d3.format(',')(rows.length));
});

d3.csv('data/minimum_wage_sbu.csv').then((rows) => {
  renderTable(document.querySelector('#sbu-table'), [
    { label: 'Year', value: (d) => d.year },
    { label: 'SBU (USD)', value: (d) => d.sbu_usd },
    { label: 'Legal basis', value: (d) => d.legal_basis },
    { label: 'Source', value: (d) => d.source_url },
    { label: 'Verification', value: (d) => d.verification },
  ], rows);
});
