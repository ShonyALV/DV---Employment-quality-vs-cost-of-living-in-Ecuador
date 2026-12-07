# Project status

_Last updated: 2026-12-07 (phase 5)._

## Done

- **Phase 0 – Inventory.** Files listed; duplicates, conflicts and gaps identified.
- **Phase 1 – Repository setup.**
  - ENEMDU person-level microdata moved **outside** the repository (local folder referenced by `ENEMDU_DIR`).
    This included a file named `2022_I_trimestre_Tabulados_...zip` that actually contained microdata.
  - New structure: `data/raw/` (gitignored), `data/processed/`, `paper/`, `prototypes/altair/`, `docs/`.
  - `.gitignore` with microdata patterns, raw archives, LaTeX build files and caches.
  - README skeleton, `DATA_NOTICE.md` (INEC, CC BY 4.0), MIT `LICENSE` for the code.
- **Phase 2 – Data pipeline** (`src/`, `tests/`, details in `docs/data_notes.md`).
  - View A `employment_rates_monthly.csv`: 68 months × 5 groups × 14 indicators; composition checked.
  - View B `basket_vs_sbu_monthly.csv`: 68/68 months; INEC national series cross-checked with city files
    (66 months, identical); SBU values verified by web search with legal basis per year.
  - View D `basket_by_city_monthly.csv`: 67/68 months (May 2023 has no INEC file); 12 months recovered from
    RAR archives that the old prototype could not open; group sums and month-in-file checked.
  - View C `city_income_quarterly.csv`: 18 quarters (2021-Q3 to 2025-Q4) × 5 cities; microdata reproduce
    INEC's quarterly rates within 0.05 pp (216 comparisons).
  - 18 pytest tests pass; the pipeline is reproducible (identical outputs on a second run).
  - Superseded prototype outputs moved to `prototypes/altair/data/`.

- **Phase 3 – D3 dashboard (`web/`).**
  - Views A–D with group chips and period controls at the top; brush on A drives B (time range) and
    recomputes C (quarters overlapping the period) and D (mean of the months with data); click/Enter on a
    city in C updates D. Shaded INEC recalculation period, empty states, notes on gaps, tooltips, a text
    summary and a table view for every chart.
  - Pages: dashboard with key figures computed from the CSVs, method (R1–R5), data (downloads, gaps,
    SBU sources), sources & AI use.
  - Okabe–Ito palette validated with the dataviz palette checker (all checks pass; two WARNs handled with
    legend, gaps and table views). Reduced-motion respected.
  - 13 Playwright tests pass (headless Chromium, 1280 px and 390 px); 32 tests in total.
  - GitHub Pages workflow added (`.github/workflows/pages.yml`).

  - Published on GitHub Pages: https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/
    (deployed 2026-12-02; the 13 browser tests also pass against the published site with `WEB_URL`).

- **Phase 4 – Evaluation (preparation; `docs/evaluation/`).**
  - Plan by Munzner level (domain, abstraction, encoding/interaction, algorithm), each with its threat and
    validation method (`evaluation_plan.md`). Participants: classmates and students only; the primary
    audience (journalists, analysts) is not reached, so the domain level is only partly validated.
  - Tasks T1–T5 (one per requirement R1–R5). Expected answers computed by `src/evaluation_answers.py`
    (`expected_answers.csv`, with source file and line numbers); the script stops if an answer is not clear
    after rounding. `tests/web/test_evaluation_tasks.py` performs every task in the dashboard: passes locally
    and against the published site (2026-12-02).
  - Protocol, consent form, task sheet, observer sheet, SEQ + SUS questionnaire, empty result templates.
    SUS, SEQ and Lam et al. (2012) checked by web search.
  - Algorithm level: `src/measure_latency.py` (Playwright, headless Chromium 159, i7-9750H, Windows 11).
    Re-measured on the redesigned layout (2026-12-02): median input-to-next-frame latency 15–20 ms for brush,
    presets, city click/Enter and chips (p95 ≤ 30 ms, max 42 ms), local and published; page load median 0.26 s
    local, 0.42 s published (`latency.md`).
  - 42 tests pass in total.

- **Frontend redesign (after phase 4 preparation, before the sessions).**
  - One-screen layout on desktop windows ≥ 1200 × 640 px (checked at 1920 × 950, 1536 × 730 and 1366 × 650:
    no scrolling, every chart inside its card); scrolling layout below that; still no horizontal scroll at 390 px.
  - New design tokens; light and dark themes with a button in the top bar (follows the system, remembered).
    Data keep Okabe–Ito; dark steps (`#0F77B8`, `#D18B00`, `#47A6DA`) validated against the dark surface
    `#171b22` with the dataviz palette checker (all checks pass; same CVD WARN as light, handled by gaps,
    legend and tables).
  - Less text: notes, sources and table views behind an "i" panel per view (Escape closes it); shorter key
    figures and headlines; missing-data notes of C and D stay visible.
  - Evaluation materials updated (protocol: light theme and window size; observer sheet; T5 wording of the
    missing-quarter reasons regenerated in `expected_answers.csv`).
  - 48 tests pass (24 browser tests, including the 5 evaluation tasks); the 24 browser tests also pass
    against the published site.

- **Phase 5 – Final paper** (`paper/`).
  - `paper/paper_main.tex` rewritten for the D3 system (structure of the course brief and rubric); old content
    removed (Altair as product, May 2026 microdata, CFBC, Aug 2026 snapshot, income by sex). No `\todo`/`\unv`
    markers left; final build with `\showtodofalse`. Compiles with `latexmk -pdf` (12 pages, the course
    limit; no errors, no undefined references, no overfull boxes; 3 BibTeX warnings for web pages without a year).
  - Cut from 16 to 12 pages: the unlabelled dashboard figure removed (Figure 2 is now the annotated dashboard),
    compact pipeline, traceability and evidence tables, tighter text in every section.
  - `paper/references.bib`: 22 entries, all cited, all checked by web search on 2026-12-07; unconfirmed fields
    omitted (pages of Brooke 1996, DOI of Sauro & Dumas 2009, year of Okabe & Ito).
  - `src/paper_numbers.py` → `paper/paper_numbers.csv`: 42 numbers of the findings with source file and lines.
  - `src/paper_figures.py` → `paper/figures/` (Playwright, light theme): annotated dashboard (Figure 2) and
    coordination sequence (Figure 3); the staged screenshot is produced but not used. Figure 1 (traceability) in TikZ.
  - Re-checked on 2026-12-07: `build_all` reproduces the committed outputs; 48 tests pass locally; the 24 browser
    tests pass against the published site.

## In progress

- Nothing.

## Not tested

- Real screen readers (only ARIA attributes and text alternatives were checked), browsers other than
  Chromium, touch devices. Dark mode was checked only in headless Chromium screenshots and tests.

## Pending

- **Phase 4 – sessions with participants** (run by the author): pilot session, 5–8 sessions, then give the
  filled-in `results.csv` / `questionnaire.csv` for the analysis (`results.md`). No session has been run.
- Ask the instructor whether the study needs ethics-committee approval (`protocol.md`).
- Update the paper's evaluation (Section 6.3, Table 6) once sessions have been run.
- Retrieval dates of the INEC files were not recorded per file; the paper gives retrieval windows only.

## Known gaps (not errors; must be shown in the dashboard and paper)

- View C has no data for 2020-Q4, 2021-Q2, 2026-Q1 (microdata not published) and 2021-Q1 (no household id).
  A brush covering only those quarters must show an empty state.
- View D has no May 2023; 2023-Q2 in View C averages two basket months.
- INEC leaves one cell blank in `2. Tasas.csv` (Rural, Unclassified employment, Jul 2025).

## UNVERIFIED

- Page range of Brooke (1996) and DOI of Sauro & Dumas (2009) (sources disagree or were not found).

- Meaning of the `ENEMDU*` label on every month since Sep 2020.
- Ministerial agreement numbers for the SBU of 2020 and 2021 (amounts are confirmed).
- `ingrl = -1` means "spends more than earns" (from the IHSN catalogue, not an INEC document).
- Why the 2021-Q1 microdata differ from INEC's tabulados by up to 2 pp (hypothesis: original weights).
- Comparing household income with a basket for a four-member household with 1.60 earners: a design caveat
  to discuss in the paper (the basket household size is now confirmed from the file header).
