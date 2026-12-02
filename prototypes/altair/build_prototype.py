"""
Build a standalone, offline HTML prototype of the dashboard (Sep 2020 - Apr 2026).

Inputs (aggregated, open data - INEC, CC BY 4.0):
  processed/employment_rates_tidy.csv   -> view A
  processed/basket_vs_sbu_monthly.csv   -> view B
  processed/city_income_vs_basket.csv   -> view C (placeholder until quarterly ENEMDU)
  canasta_raw/4.Ipc_canastabasica_nacional_ciudades_<mes>_<anio>.zip  -> view D
Outputs:
  processed/basket_by_city_monthly.csv  (tidy: date, City, group, cost_usd)
  dashboard_prototype.html              (Vega/Vega-Lite embedded; opens offline)

Requirements: pandas, altair>=5.4, vl-convert-python; `bsdtar` (libarchive-tools) for the RAR files.
AI assistance (Claude, Anthropic) was used to write and test this script; authorized by the instructor.
"""
import csv, io, json, os, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
import altair as alt
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW, PROC = ROOT / 'canasta_raw', ROOT / 'processed'
OUT_HTML = ROOT / 'dashboard_prototype.html'

START, END = pd.Timestamp('2020-09-01'), pd.Timestamp('2026-04-01')   # common period of A-D
X_DOM = ['2020-09-01', '2026-04-30']
RECALC = (pd.Timestamp('2020-09-01'), pd.Timestamp('2021-05-31'))     # INEC recalculated ENEMDU
CITIES = ['Quito', 'Guayaquil', 'Cuenca', 'Ambato', 'Machala']         # 5 self-representing cities
MONTHS = dict(ene=1, feb=2, mar=3, abr=4, may=5, jun=6, jul=7, ago=8, sep=9, oct=10, nov=11, dic=12)
GROUPS = {'ALIMENTOS Y BEBIDAS': 'Food and beverages', 'VIVIENDA': 'Housing',
          'INDUMENTARIA': 'Clothing', 'MISCELANEOS': 'Miscellaneous'}
MES_NAME = {v: k for k, v in dict(ENERO=1, FEBRERO=2, MARZO=3, ABRIL=4, MAYO=5, JUNIO=6, JULIO=7,
                                  AGOSTO=8, SEPTIEMBRE=9, OCTUBRE=10, NOVIEMBRE=11, DICIEMBRE=12).items()}


# ---------------------------------------------------------------- 1. Parse canasta_raw (view D)
def extract(archive: Path, dest: Path):
    """INEC ships some '.zip' files that are really RAR: detect by magic bytes, not by extension."""
    head = archive.read_bytes()[:4]
    if head.startswith(b'PK'):
        zipfile.ZipFile(archive).extractall(dest)
        return
    if not head.startswith(b'Rar!'):
        raise ValueError(f'Unknown archive format: {archive.name}')
    # RAR: bsdtar (libarchive) reads it. macOS and Windows 10+ ship it as `tar`; on Linux/Colab
    # install it with `apt-get install -y libarchive-tools` (GNU tar cannot read RAR).
    tool = shutil.which('bsdtar') or shutil.which('tar')
    if tool is None:
        raise RuntimeError('No bsdtar/tar found to open RAR files (see comment above).')
    res = subprocess.run([tool, '-xf', str(archive), '-C', str(dest)], capture_output=True, text=True,
                         env={**os.environ, 'LC_ALL': 'C.UTF-8'})
    if res.returncode != 0 or not any(dest.rglob('*.csv')):
        raise RuntimeError(f'{tool} could not open RAR {archive.name}: {res.stderr.strip()[:200]}\n'
                           'Install libarchive (bsdtar) and run again.')


def read_city_csv(path: Path):
    raw = path.read_bytes()
    try:
        txt = raw.decode('utf-8')
    except UnicodeDecodeError:
        txt = raw.decode('cp1252')
    rows = list(csv.reader(io.StringIO(txt)))
    hdr = next(i for i, r in enumerate(rows) if any('Costo Actual' in c for c in r))
    col = next(j for j, c in enumerate(rows[hdr]) if 'Costo Actual' in c)       # find column by its name
    label = next((r[0].strip() for r in rows[:hdr] if re.fullmatch(r'[A-Z]+ \d{4}', r[0].strip())), None)
    vals = {r[1].strip().upper(): float(r[col]) for r in rows[hdr + 1:]
            if len(r) > col and r[1].strip().upper() in list(GROUPS) + ['TOTAL']}
    return label, vals


FILE_RE = re.compile(r'^4.*canasta_?basica.*_([a-z]{3})_(\d{4})\.zip$', re.I)


def parse_canasta_raw(folder: Path) -> pd.DataFrame:
    out, seen = [], set()
    for arch in sorted(p for p in folder.rglob('*') if FILE_RE.match(p.name)):
        m = FILE_RE.match(arch.name)
        date = pd.Timestamp(int(m.group(2)), MONTHS[m.group(1).lower()], 1)
        if not (START <= date <= END) or date in seen:
            continue
        seen.add(date)
        with tempfile.TemporaryDirectory() as tmp:
            extract(arch, Path(tmp))
            for city in CITIES:
                f = next(p for p in Path(tmp).rglob('*.csv') if re.fullmatch(rf'\d+\.\s*{city.upper()}', p.stem.upper()))
                label, vals = read_city_csv(f)
                expected = f'{MES_NAME[date.month]} {date.year}'
                assert label == expected, f'{arch.name}/{f.name}: file says {label}, name says {expected}'
                gap = abs(sum(vals[g] for g in GROUPS) - vals['TOTAL'])
                assert gap < 0.05, f'{arch.name}/{f.name}: groups do not add up to TOTAL ({gap:.2f})'
                out += [dict(date=date, City=city, group=GROUPS[g], cost_usd=vals[g]) for g in GROUPS]
    df = pd.DataFrame(out).sort_values(['date', 'City', 'group'])
    missing = [d.strftime('%b %Y') for d in pd.date_range(START, END, freq='MS') if d not in seen]
    print(f'Basket by city: {df.date.nunique()} months, {df.City.nunique()} cities, {len(df)} rows')
    print('Missing months:', ', '.join(missing) if missing else 'none')
    return df


basket_city = parse_canasta_raw(RAW)
basket_city.to_csv(PROC / 'basket_by_city_monthly.csv', index=False)
N_MONTHS = basket_city.date.nunique()
FULL = len(pd.date_range(START, END, freq='MS'))                      # 68 months expected

# ---------------------------------------------------------------- 2. Other inputs
emp = pd.read_csv(PROC / 'employment_rates_tidy.csv', parse_dates=['date'])
bs = pd.read_csv(PROC / 'basket_vs_sbu_monthly.csv', parse_dates=['date'])
city = pd.read_csv(PROC / 'city_income_vs_basket.csv')

NAMES = ['Adequate employment', 'Underemployment', 'Other non-full employment',
         'Unpaid employment', 'Unclassified employment', 'Unemployment']
OKABE = ['#0072B2', '#E69F00', '#56B4E9', '#009E73', '#999999', '#D55E00']   # Okabe-Ito
GROUPS_UI = ['National', 'Urban', 'Rural', 'Men', 'Women']

comp = emp[emp.indicator.isin(NAMES) & emp.group.isin(GROUPS_UI) & emp.date.between(START, END)].copy()
comp = comp.sort_values('date')
comp['value'] = comp.groupby(['group', 'indicator'])['value'].transform(lambda s: s.interpolate())
comp['order'] = comp.indicator.map({n: i for i, n in enumerate(NAMES)})
bs = bs[bs.date.between(START, END)]

# ---------------------------------------------------------------- 3. Selections
grp = alt.selection_point(name='grp', fields=['group'], value='National', toggle=False, clear=False, on='click')
brush = alt.selection_interval(name='brush', encodings=['x'],
                               mark=alt.BrushConfig(fill='#000', fillOpacity=0.12, stroke='#000'))
pick = alt.selection_point(name='pick', fields=['City'], value='Quito', toggle=False, clear=False, on='click')
xenc = alt.X('date:T', title=None, scale=alt.Scale(domain=X_DOM),
             axis=alt.Axis(format='%b %Y', tickCount={'interval': 'month', 'step': 6}))
W = 640

# ---------------------------------------------------------------- 4. Views
chips_df = pd.DataFrame({'group': GROUPS_UI})
chip_x = alt.X('group:N', sort=GROUPS_UI, axis=None, scale=alt.Scale(paddingInner=0.15))
chips = (alt.Chart(chips_df).mark_rect(cornerRadius=12, stroke='#555', cursor='pointer')
         .encode(chip_x, y=alt.value(2), y2=alt.value(28),
                 color=alt.condition(grp, alt.value('#1F3A5F'), alt.value('#f2f2f2')))
         .add_params(grp)
         + alt.Chart(chips_df).mark_text(fontSize=12, fontWeight='bold', baseline='middle', cursor='pointer')
         .encode(chip_x, y=alt.value(15), text='group:N',
                 color=alt.condition(grp, alt.value('white'), alt.value('#333')))
         ).properties(width=W, height=30, title=alt.TitleParams(
             'Population group (applies to A)', fontSize=12, anchor='start'))

recalc = pd.DataFrame({'start': [RECALC[0]], 'end': [RECALC[1]], 'label': ['Recalculated by INEC']})
A_band = alt.Chart(recalc).mark_rect(color='#cccccc', opacity=0.35).encode(
    x=alt.X('start:T', scale=alt.Scale(domain=X_DOM)), x2='end:T', tooltip=['label:N'])
A_area = (alt.Chart(comp).mark_area()
          .encode(xenc, y=alt.Y('value:Q', stack='zero', title='% of labor force', scale=alt.Scale(domain=[0, 100])),
                  color=alt.Color('indicator:N', scale=alt.Scale(domain=NAMES, range=OKABE), title=None),
                  order=alt.Order('order:Q'),
                  tooltip=['group:N', alt.Tooltip('date:T', format='%b %Y'), 'indicator:N',
                           alt.Tooltip('value:Q', format='.1f')])
          .transform_filter(grp).add_params(brush))
A_lab = alt.Chart(recalc).mark_text(align='left', dx=4, y=-6, fontSize=10, color='#555').encode(
    x=alt.X('start:T', scale=alt.Scale(domain=X_DOM)), text='label:N')
A = (A_area + A_band + A_lab).properties(width=W, height=220,
                                         title='A. Employment composition (drag to select a period)')

bl = bs.melt(id_vars='date', value_vars=['basket_usd', 'sbu_usd'], var_name='series', value_name='usd')
bl['series'] = bl.series.map({'basket_usd': 'Basket (national)', 'sbu_usd': 'Minimum wage (SBU)'})
B_base = (alt.Chart(bl).mark_line(interpolate='step-after', strokeWidth=2.5)
          .encode(xenc, y=alt.Y('usd:Q', title='USD per month', scale=alt.Scale(domainMin=0)),
                  color=alt.Color('series:N', title=None, legend=alt.Legend(symbolOpacity=1),
                                  scale=alt.Scale(range=['#1F3A5F', '#E69F00'])),
                  tooltip=[alt.Tooltip('date:T', format='%b %Y'), 'series:N', alt.Tooltip('usd:Q', format='.2f')]))
B = (B_base.encode(opacity=alt.value(0.2)) + B_base.transform_filter(brush)).properties(
    width=W, height=160, title='B. Basket cost vs. minimum wage')

# C: placeholder. Its numbers are NOT in the A/B period; it does not react to the brush (see banner).
C = (alt.Chart(city).mark_bar(cursor='pointer')
     .encode(y=alt.Y('City:N', sort='-x', title=None),
             x=alt.X('income_to_basket:Q', title='Median household labor income / basket',
                     scale=alt.Scale(domain=[0, 1.15])),
             color=alt.condition(pick, alt.value('#0072B2'), alt.value('#9ecae1')),
             tooltip=['City:N', alt.Tooltip('income_to_basket:Q', format='.2f'), 'households_sample:Q'])
     .add_params(pick)
     + alt.Chart(pd.DataFrame({'x': [1]})).mark_rule(strokeDash=[4, 3], color='#D55E00').encode(x='x:Q')
     ).properties(width=270, height=170, title=alt.TitleParams(
         'C. Income / basket by city (click a city)',
         subtitle=['Placeholder: income May 2026, basket Aug 2026.', 'Does not follow the brush yet.'],
         subtitleColor='#D55E00'))

# D: average monthly cost per spending group, over the months inside the brush (all months if no brush).
# 'date' is not encoded in D, so Vega-Lite keeps it as text: parse it first or the brush test always fails.
PARSE = {'date': 'toDate(datum.date)'}
D_bars = (alt.Chart(basket_city)
          .transform_calculate(**PARSE).transform_filter(brush).transform_filter(pick)
          .transform_aggregate(cost='mean(cost_usd)', months='distinct(date)', groupby=['group'])
          .mark_bar(color='#1F3A5F')
          .encode(y=alt.Y('group:N', sort='-x', title=None),
                  x=alt.X('cost:Q', title='USD per month (mean over selected months)'),
                  tooltip=['group:N', alt.Tooltip('cost:Q', format='.2f'), alt.Tooltip('months:Q', title='months averaged')]))
D_n = (alt.Chart(basket_city)
       .transform_calculate(**PARSE).transform_filter(brush).transform_filter(pick)
       .transform_aggregate(months='distinct(date)', city='min(City)')
       .transform_calculate(msg="datum.city + ': mean of ' + datum.months + ' month(s) loaded in the selected period'")
       .mark_text(align='left', x=0, y=-8, fontSize=10, color='#555')
       .encode(text='msg:N'))
D = (D_bars + D_n).properties(width=270, height=170, title=alt.TitleParams(
    'D. Basket by spending group (selected city)',
    subtitle=[f'{N_MONTHS} of {FULL} months loaded.', 'Empty = no loaded month in the selected period.'],
    subtitleColor='#555' if N_MONTHS == FULL else '#D55E00'))

dashboard = (alt.vconcat(chips, A, B, alt.hconcat(C, D, spacing=60))
             .resolve_scale(color='independent')
             .configure_view(stroke=None)
             .configure(font='system-ui, Segoe UI, Roboto, Helvetica, Arial, sans-serif'))

# ---------------------------------------------------------------- 5. Key figures (computed, never typed by hand)
last = comp.date.max()
nat = comp[(comp.group == 'National') & (comp.date == last)].set_index('indicator').value
first = comp[(comp.group == 'National') & (comp.date == comp.date.min())].set_index('indicator').value
b_last = bs[bs.date == bs.date.max()].iloc[0]
KEY = dict(month=last.strftime('%B %Y'), unemp=nat['Unemployment'], adeq=nat['Adequate employment'],
           adeq0=first['Adequate employment'], month0=comp.date.min().strftime('%B %Y'),
           basket=b_last.basket_usd, sbu=int(b_last.sbu_usd), cover=b_last.sbu_usd / b_last.basket_usd,
           bmonth=b_last.date.strftime('%B %Y'))
print('Key figures:', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in KEY.items()})

# ---------------------------------------------------------------- 6. Data tables shown on the page
def records(df):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_datetime64_any_dtype(d[c]):
            d[c] = d[c].dt.strftime('%Y-%m')
        elif pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].round(2)
    return {'columns': list(d.columns), 'rows': d.astype(object).where(d.notna(), None).values.tolist()}

DATASETS = [
    dict(id='employment', title='Employment composition', view='A', status='ok',
         about='Share of the labor force in each employment category, by population group. Monthly.',
         source='INEC, ENEMDU published tables', file='employment_composition.csv',
         cols={'date': 'Month (YYYY-MM)', 'group': 'National, Urban, Rural, Men or Women',
               'indicator': 'Employment category', 'value': '% of the labor force'},
         **records(comp.sort_values(['date', 'group', 'order'])[['date', 'group', 'indicator', 'value']])),
    dict(id='basket', title='Basket vs. minimum wage', view='B', status='ok',
         about='National basic basket cost and the unified basic wage (SBU). Monthly.',
         source='INEC, Canasta Familiar Básica; SBU from official decrees', file='basket_vs_sbu.csv',
         cols={'date': 'Month (YYYY-MM)', 'basket_usd': 'Basket cost, USD per month (household of 4)',
               'sbu_usd': 'Minimum wage, USD per month', 'sbu_to_basket': 'Minimum wage / basket'},
         **records(bs[['date', 'basket_usd', 'sbu_usd', 'sbu_to_basket']])),
    dict(id='citybasket', title='Basket by city and spending group', view='D',
         status='ok' if N_MONTHS == FULL else 'partial',
         about=f'Basket cost by spending group in the five self-representing cities. {N_MONTHS} of {FULL} months loaded.',
         source='INEC, Canasta Familiar Básica by city', file='basket_by_city_monthly.csv',
         cols={'date': 'Month (YYYY-MM)', 'City': 'City', 'group': 'Spending group',
               'cost_usd': 'Cost, USD per month'},
         **records(basket_city)),
    dict(id='cityincome', title='Income / basket by city', view='C', status='pending',
         about='Placeholder. Median household labor income (May 2026) over the city basket (Aug 2026). '
               'It will be replaced by quarterly values, IV-2020 to I-2026.',
         source='INEC, ENEMDU microdata (own processing, aggregates only)', file='city_income_vs_basket.csv',
         cols={'City': 'City', 'households_sample': 'Households in the sample',
               'median_hh_labor_income': 'Median household labor income, USD',
               'basket_aug2026': 'City basket, USD (Aug 2026)', 'income_to_basket': 'Income / basket'},
         **records(city)),
]

# ---------------------------------------------------------------- 7. Website (one offline HTML file)
tmp_html = ROOT / '_chart.html'
dashboard.save(str(tmp_html), inline=True, embed_options={'renderer': 'svg', 'actions': False})
chart_html = tmp_html.read_text(encoding='utf-8'); tmp_html.unlink()
head_part, body_part = chart_html.rsplit('</head>', 1)          # the inlined JS bundle also contains '</head>'
VIS = '<div class="vega-visualization" id="vis"></div>'
assert body_part.count(VIS) == 1, 'Altair HTML template changed: chart container not found'
chart_script = body_part.split(VIS, 1)[1].rsplit('</body>', 1)[0]   # the <script> that calls vegaEmbed

STATUS_TXT = {'ok': 'Complete', 'partial': 'Partial', 'pending': 'Placeholder'}
status_rows = ''.join(
    f'<tr><td>{d["view"]}</td><td>{d["title"]}</td><td class="st {d["status"]}">{STATUS_TXT[d["status"]]}</td>'
    f'<td>{d["about"]}</td></tr>' for d in DATASETS)

PAGE = f"""
<a class="skip" href="#dashboard">Skip to the dashboard</a>
<nav class="top" aria-label="Sections">
  <span class="brand">Decent work &amp; cost of living, Ecuador</span>
  <a href="#overview">Overview</a><a href="#dashboard">Dashboard</a><a href="#data">Data</a>
  <a href="#method">Method</a><a href="#sources">Sources</a>
</nav>
<main>
<section id="overview">
  <h1>Is decent work affordable?</h1>
  <p class="hero">In {KEY['month']}, only <b>{KEY['unemp']:.1f}%</b> of Ecuador’s labor force was unemployed,
  yet just <b>{KEY['adeq']:.1f}%</b> had adequate employment.
  {'That month' if KEY['bmonth'] == KEY['month'] else 'In ' + KEY['bmonth']}, the minimum wage of
  <b>US${KEY['sbu']}</b> covered <b>{KEY['cover']:.0%}</b> of the basic basket
  (<b>US${KEY['basket']:,.2f}</b>).</p>
  <p class="lede">Low unemployment says little about the quality of work. This page puts employment quality next to
  the cost of living, from {KEY['month0']} to {KEY['month']}, so you can see who works in what conditions and how far
  income goes. Adequate employment moved from {KEY['adeq0']:.1f}% to {KEY['adeq']:.1f}% over the period.</p>
  <h2 class="small">What is ready</h2>
  <div class="scroll"><table class="status"><thead><tr><th>View</th><th>Content</th><th>Status</th><th>Notes</th></tr></thead>
  <tbody>{status_rows}</tbody></table></div>
</section>

<section id="dashboard">
  <h2>Dashboard</h2>
  <p class="how">Drag across chart A to choose a period: B highlights it and D averages the city basket over it.
  Click a population group above A, or a city in C.</p>
  <div class="scroll chart">{VIS}</div>
</section>

<section id="data">
  <h2>Data</h2>
  <p>Every table behind the dashboard, as aggregated values. Filter, sort by clicking a column, or download it.</p>
  <div class="tabs" role="tablist" id="tabs"></div>
  <div id="dsinfo"></div>
  <div class="tools"><label>Filter rows <input id="q" type="search" placeholder="e.g. Quito, 2024, Women"></label>
    <button id="dl" type="button">Download CSV</button><span id="count" aria-live="polite"></span></div>
  <div class="scroll"><table class="data" id="tbl"></table></div>
  <p class="note" id="more"></p>
</section>

<section id="method">
  <h2>Method</h2>
  <p>The design follows Munzner’s nested model: a domain problem (is work decent and affordable?), the data and tasks
  that answer it, five requirements (R1 to R5), and one view or interaction for each requirement.</p>
  <div class="scroll"><table class="status"><thead><tr><th>Requirement</th><th>Answered by</th></tr></thead><tbody>
  <tr><td>R1 Composition of employment over time</td><td>View A</td></tr>
  <tr><td>R2 Compare sex and area</td><td>Group selector above A</td></tr>
  <tr><td>R3 Basket cost vs. minimum wage</td><td>View B</td></tr>
  <tr><td>R4 Differences between cities and spending groups</td><td>Views C and D</td></tr>
  <tr><td>R5 Context: period selection, breaks and limits</td><td>Brush on A, shaded recalculation period, notes</td></tr>
  </tbody></table></div>
  <h3>Limits to keep in mind</h3>
  <ul>
    <li>INEC recalculated ENEMDU figures from September 2020 to May 2021 (shaded in A).</li>
    <li>The basket describes a household of four with 1.6 income earners, so one minimum wage is not expected to cover it.</li>
    <li>Monthly ENEMDU is representative only at national, urban and rural level; cities need quarterly data. View C is therefore a placeholder.</li>
    <li>No confidence intervals are shown yet.</li>
  </ul>
</section>

<section id="sources">
  <h2>Sources and credits</h2>
  <p>Instituto Nacional de Estadística y Censos (INEC), Ecuador, licensed CC BY 4.0:
  <a href="https://www.ecuadorencifras.gob.ec/canasta/">Canasta Familiar Básica</a>,
  <a href="https://www.ecuadorencifras.gob.ec/informacion-de-anios-anteriores-cfbc/">previous years of the basket</a>,
  <a href="https://www.ecuadorencifras.gob.ec/enemdu-trimestral/">ENEMDU quarterly</a>.
  Own processing; only aggregated values are published, never person-level microdata.</p>
  <p>Built with pandas, Altair and Vega-Lite. AI assistance (Claude, Anthropic) was used for code and was authorized
  by the instructor. Prototype for ECMC-COM-1128 Data Visualization, Yachay Tech University, 2026.</p>
</section>
</main>
"""

STYLE = """
<style>
  :root { --ink:#17263A; --muted:#566273; --accent:#0072B2; --warn:#B4490A; --paper:#FFFFFF;
          --soft:#EEF2F5; --rule:#D6DCE3; --serif:Georgia,"Iowan Old Style","Times New Roman",serif;
          --sans:system-ui,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
  * { box-sizing:border-box; }
  html { scroll-padding-top:56px; }
  body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.5 var(--sans); }
  .skip { position:absolute; left:-999px; } .skip:focus { left:12px; top:8px; background:#fff; padding:6px; z-index:20; }
  nav.top { position:sticky; top:0; z-index:10; display:flex; flex-wrap:wrap; gap:4px 18px; align-items:center;
            padding:10px 24px; background:var(--ink); color:#fff; }
  nav.top .brand { font-weight:600; margin-right:auto; }
  nav.top a { color:#dce6f0; text-decoration:none; padding:2px 0; border-bottom:2px solid transparent; }
  nav.top a:hover, nav.top a:focus-visible { color:#fff; border-bottom-color:#fff; outline:none; }
  main { max-width:1000px; margin:0 auto; padding:0 24px 40px; }
  section { padding:36px 0 8px; border-bottom:1px solid var(--rule); }
  h1 { font:700 2.6rem/1.1 var(--serif); margin:0 0 18px; }
  h2 { font:700 1.6rem/1.2 var(--serif); margin:0 0 10px; }
  h2.small, h3 { font:600 1.05rem/1.3 var(--sans); margin:22px 0 8px; }
  .hero { font:1.45rem/1.45 var(--serif); max-width:46ch; margin:0 0 16px; }
  .hero b { color:var(--accent); }
  .lede, #data > p, #method p, #sources p, .how { max-width:70ch; color:var(--muted); }
  .scroll { overflow-x:auto; }
  .chart { margin-top:8px; }
  table { border-collapse:collapse; font-size:.9rem; width:100%; }
  th, td { text-align:left; padding:6px 10px; border-bottom:1px solid var(--rule); vertical-align:top; }
  thead th { background:var(--soft); font-weight:600; }
  table.status td.st { font-weight:600; white-space:nowrap; }
  td.ok { color:var(--accent); } td.partial, td.pending { color:var(--warn); }
  .tabs { display:flex; flex-wrap:wrap; gap:6px; margin:14px 0 8px; }
  .tabs button { font:inherit; padding:6px 12px; border:1px solid var(--ink); background:#fff; color:var(--ink);
                 border-radius:999px; cursor:pointer; }
  .tabs button[aria-selected="true"] { background:var(--ink); color:#fff; }
  .tabs button:focus-visible, #dl:focus-visible, #q:focus-visible, th:focus-visible { outline:3px solid var(--accent); outline-offset:2px; }
  #dsinfo { font-size:.9rem; color:var(--muted); margin:6px 0 10px; max-width:80ch; }
  #dsinfo dl { display:grid; grid-template-columns:max-content 1fr; gap:2px 12px; margin:8px 0 0; }
  #dsinfo dt { font-family:var(--sans); font-weight:600; color:var(--ink); }
  #dsinfo dd { margin:0; }
  .tools { display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; margin:8px 0; }
  #q { font:inherit; padding:5px 8px; border:1px solid var(--rule); min-width:220px; margin-left:6px; }
  #dl { font:inherit; padding:6px 12px; background:var(--accent); color:#fff; border:0; cursor:pointer; }
  #count { color:var(--muted); font-size:.9rem; }
  table.data th { cursor:pointer; white-space:nowrap; } table.data td.num { text-align:right; font-variant-numeric:tabular-nums; }
  .note { font-size:.85rem; color:var(--muted); }
  ul { max-width:70ch; color:var(--muted); padding-left:20px; }
  @media (max-width:600px) { h1 { font-size:2rem; } .hero { font-size:1.2rem; } }
  @media (prefers-reduced-motion:no-preference) { html { scroll-behavior:smooth; } }
</style>"""

SCRIPT = """
<script>
(() => {                                            // own scope: the Vega bundle already defines `$`
const DATA = %s;
const SHOW = 300;                                   // rows rendered at once (download has all rows)
let cur = DATA[0], sortCol = null, sortDir = 1;
const $ = id => document.getElementById(id);
const esc = v => String(v ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function rowsNow() {
  const q = $('q').value.trim().toLowerCase();
  let r = q ? cur.rows.filter(row => row.join(' ').toLowerCase().includes(q)) : cur.rows.slice();
  if (sortCol !== null) r.sort((a, b) => (a[sortCol] > b[sortCol] ? 1 : a[sortCol] < b[sortCol] ? -1 : 0) * sortDir);
  return r;
}
function render() {
  const r = rowsNow();
  const head = cur.columns.map((c, i) => `<th scope="col" tabindex="0" data-i="${i}" aria-sort="${sortCol === i ? (sortDir > 0 ? 'ascending' : 'descending') : 'none'}">${esc(c)}${sortCol === i ? (sortDir > 0 ? ' ▲' : ' ▼') : ''}</th>`).join('');
  const body = r.slice(0, SHOW).map(row => '<tr>' + row.map(v => `<td class="${typeof v === 'number' ? 'num' : ''}">${esc(v)}</td>`).join('') + '</tr>').join('');
  $('tbl').innerHTML = `<thead><tr>${head}</tr></thead><tbody>${body}</tbody>`;
  $('count').textContent = `${r.length} of ${cur.rows.length} rows`;
  $('more').textContent = r.length > SHOW ? `Showing the first ${SHOW} rows. Narrow the filter or download the CSV to see all.` : '';
  $('tbl').querySelectorAll('th').forEach(th => {
    const go = () => { const i = +th.dataset.i; sortDir = sortCol === i ? -sortDir : 1; sortCol = i; render(); };
    th.onclick = go; th.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
  });
}
function select(ds) {
  cur = ds; sortCol = null; $('q').value = '';
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.id === ds.id));
  const dict = Object.entries(ds.cols).map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');
  $('dsinfo').innerHTML = `<p>${esc(ds.about)} Used in view ${ds.view}. Source: ${esc(ds.source)}.</p><dl>${dict}</dl>`;
  render();
}
$('tabs').innerHTML = DATA.map(d => `<button type="button" role="tab" data-id="${d.id}">${esc(d.title)}</button>`).join('');
$('tabs').querySelectorAll('button').forEach(b => b.onclick = () => select(DATA.find(d => d.id === b.dataset.id)));
$('q').oninput = render;
$('dl').onclick = () => {
  const r = rowsNow(), q = v => /[",\\n]/.test(String(v ?? '')) ? `"${String(v).replace(/"/g, '""')}"` : (v ?? '');
  const csv = [cur.columns.join(','), ...r.map(row => row.map(q).join(','))].join('\\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8'}));
  a.download = cur.file; document.body.appendChild(a); a.click(); a.remove();
};
select(DATA[0]);
})();
</script>""" % json.dumps(DATASETS, ensure_ascii=False).replace('</', '<\\\\/')

html = (head_part + STYLE + '\n<title>Is decent work affordable? Ecuador 2020-2026</title>\n</head>\n<body>\n'
        + PAGE + chart_script + SCRIPT + '\n</body>\n</html>\n')
OUT_HTML.write_text(html, encoding='utf-8')
print('Saved', OUT_HTML.name, f'({OUT_HTML.stat().st_size / 1e6:.1f} MB)')
