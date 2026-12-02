# Is decent work affordable?

**Employment quality vs. cost of living in Ecuador, Sep 2020 – Apr 2026.**

An interactive visualization system with coordinated views (D3.js v7), built for the course
*Data Visualization* (ECMC-COM-1128, 2026SEM02, Yachay Tech University). Author: Jhony Peñaherrera Loor.

> **Status:** work in progress. See [docs/STATUS.md](docs/STATUS.md).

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
data/processed/      aggregated CSVs used by the dashboard (committed)
src/                 Python pipeline (to be added in phase 2)
web/                 D3 dashboard (to be added in phase 3)
paper/               LaTeX paper (paper_main.tex, references.bib, figures/)
prototypes/altair/   earlier Altair prototype and notebooks, kept as history
docs/                status, proposal, progress report, design and evaluation notes
```

## How to run

_To be completed in phases 2–3._ The dashboard will run locally with `python -m http.server`
from `web/` and on GitHub Pages.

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
authorized by the course instructor. All outputs were reviewed by the author. The kickoff instructions given
to the assistant are in [docs/ai/kickoff_prompt.md](docs/ai/kickoff_prompt.md) and [CLAUDE.md](CLAUDE.md).
