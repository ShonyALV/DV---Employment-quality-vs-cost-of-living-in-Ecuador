# Is decent work affordable?

**Employment quality vs. cost of living in Ecuador, Sep 2020 – Apr 2026.**

An interactive visualization system with coordinated views (D3.js v7), built for the course
*Data Visualization* (ECMC-COM-1128, 2026SEM02, Yachay Tech University). Author: Jhony Peñaherrera Loor.

> **Live dashboard:** https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/
>
> **Paper:** [paper/paper_main.pdf](paper/paper_main.pdf)
>
> **Status:** dashboard, paper and automated evaluation done; sessions with participants not run yet.
> See [docs/STATUS.md](docs/STATUS.md).

## Question and requirements

The design follows Munzner's nested model (2009): Problem → Data and tasks → Requirements →
Visual encoding and interaction → Implementation and evaluation.

| Req | Meaning | Answered by |
|-----|---------|-------------|
| R1 | Composition of employment over time | View A: 100% stacked area, monthly |
| R2 | Compare sex and area | Group selector (chips) above the dashboard |
| R3 | Basket cost vs. minimum wage | View B: step lines, y-axis from 0 |
| R4 | Differences between cities and spending groups | View C (income / basket by city) + View D (basket by spending group) |
| R5 | Context: period selection, breaks, limits | Brush on A drives B, C and D; shaded INEC recalculation period; notes |

## Repository structure

```
data/raw/            local only (gitignored): INEC archives and tabulados
data/processed/      aggregated CSVs used by the dashboard (committed); qa/ holds the quality reports
data/reference/      small hand-curated tables with sources (minimum wage)
src/                 Python pipeline: one script per view, plus build_all.py
tests/               pytest checks (synthetic unit tests + checks on data/processed/)
web/                 D3 dashboard: index/method/data/about pages, css/, js/ (views, ui), data/, vendor/
paper/               LaTeX paper (paper_main.tex, references.bib, figures/)
prototypes/altair/   earlier Altair prototype and notebooks, kept as history
docs/                status, proposal, progress report, design and evaluation notes
```

## How to run

### Data pipeline

Requires Python 3.12. RAR archives are opened with `bsdtar` (Windows 10+ ships it as
`C:\Windows\System32\tar.exe`; on Linux install `libarchive-tools`).

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Windows (on macOS/Linux: .venv/bin/python)
.venv/Scripts/python -m src.build_all                        # rebuild data/processed/
.venv/Scripts/python -m pytest                               # run the checks
```

The raw INEC files are not in the repository: download them into `data/raw/` (see
[docs/data_notes.md](docs/data_notes.md) for the exact files). View C also needs the ENEMDU quarterly
microdata in a folder **outside** the repository:

```bash
export ENEMDU_DIR="/path/to/ENEMDU_microdata"      # PowerShell: $env:ENEMDU_DIR = "C:\path\to\ENEMDU_microdata"
```

Without `ENEMDU_DIR`, `build_all` keeps the committed `city_income_quarterly.csv`.

| Output | View | Script |
|---|---|---|
| `employment_rates_monthly.csv` | A | `src/build_employment.py` |
| `basket_vs_sbu_monthly.csv` | B | `src/build_basket_sbu.py` |
| `city_income_quarterly.csv` | C | `src/build_city_income.py` |
| `basket_by_city_monthly.csv` | D | `src/build_basket_city.py` |

Definitions, sources and known gaps: [docs/data_notes.md](docs/data_notes.md).

### Dashboard

Plain HTML, CSS and ES modules with D3.js v7.9.0 (included in `web/vendor/`); no build step.

```bash
cd web
python -m http.server 8000          # then open http://localhost:8000
```

Opening `index.html` directly from disk does not work, because browsers block loading the CSV files from
`file://`. After rebuilding the data, `python -m src.build_all` also copies the CSVs to `web/data/`.

**Views:** A (composition of the labour force, with the brush), B (basket vs. minimum wage), C (household labour
income / city basket, by quarter) and D (basket by spending group for the selected city). The group chips and the
period selectors sit above the views. On a desktop window (at least 1200 × 640 px) the dashboard fits on one screen;
notes, sources and table views are behind the "i" button of each view. Light and dark themes (button in the top
bar; follows the system setting by default). Pages: dashboard, method, data (downloads) and sources & AI use.

**Browser tests** (headless Chromium):

```bash
.venv/Scripts/python -m playwright install chromium     # once
.venv/Scripts/python -m pytest tests/web
```

Set `WEB_URL` to run them against the published site instead of a local server. They check that the page loads without errors, that the chips, the brush, the period selectors and the city
selection (mouse and keyboard) update the views, that the numbers shown in C and D equal the values computed
in Python from the CSVs, the empty states, and that there is no horizontal scroll at 390 px.

**GitHub Pages:** `.github/workflows/pages.yml` publishes `web/` on every push to `main` that changes it.
One-time setup in the repository: *Settings → Pages → Build and deployment → Source: GitHub Actions*.

## Evaluation

Planned by Munzner level in [docs/evaluation/evaluation_plan.md](docs/evaluation/evaluation_plan.md):
tasks T1–T5 (one per requirement R1–R5), a session protocol, consent form, task and observer sheets,
questionnaires (Single Ease Question, System Usability Scale) and empty result templates.

```bash
.venv/Scripts/python -m src.evaluation_answers     # expected answers -> docs/evaluation/expected_answers.csv
.venv/Scripts/python -m src.measure_latency --url https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/
```

The expected answers record the source file and line numbers of every number; `tests/web/test_evaluation_tasks.py`
checks that the dashboard shows each of them. Interaction latency measured on one machine is in
[docs/evaluation/latency.md](docs/evaluation/latency.md). **Sessions with participants have not been run yet.**

## Paper

The final paper is [paper/paper_main.pdf](paper/paper_main.pdf) (source `paper/paper_main.tex`, bibliography
`paper/references.bib`). Every number it quotes names its source file; the findings of Section 6.1 are computed by
`src/paper_numbers.py` (`paper/paper_numbers.csv`, with file and line numbers) and the dashboard figures by
`src/paper_figures.py`.

```bash
.venv/Scripts/python -m src.paper_numbers      # paper/paper_numbers.csv
.venv/Scripts/python -m src.paper_figures      # paper/figures/*.png (Playwright, light theme)
cd paper && latexmk -pdf paper_main.tex         # paper/paper_main.pdf
```

Build notes (also for Overleaf): [paper/OVERLEAF_NOTES.md](paper/OVERLEAF_NOTES.md).

## Data sources and license notice

All data come from the **Instituto Nacional de Estadística y Censos (INEC)** of Ecuador and are used under
the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. See [DATA_NOTICE.md](DATA_NOTICE.md).

- ENEMDU (Encuesta Nacional de Empleo, Desempleo y Subempleo, the national labour force survey): tabulados
  and microdata.
- Canasta Familiar Básica (basic family basket), monthly files by city.

**Privacy:** ENEMDU microdata are person-level. They are never stored in this repository; the pipeline reads
them from a local folder given by the environment variable `ENEMDU_DIR` and publishes aggregates only.

## Code license

The code is released under the [MIT License](LICENSE). The data keep their original license
(INEC, CC BY 4.0; see [DATA_NOTICE.md](DATA_NOTICE.md)).

## Use of AI

AI assistance (Claude, Anthropic, via Claude Code) was used for code, data processing and drafting, as
authorized by the course instructor. All outputs were reviewed by the author. The instructions given to the
assistant are in [docs/ai/](docs/ai/) (kickoff, phase 4 and phase 5 prompts) and [CLAUDE.md](CLAUDE.md). The same
declaration is in the paper.
