# Paper: "Is Decent Work Affordable?" — build notes

Course: Data Visualization (ECMC-COM-1128, 2026SEM02). Author: Jhony Peñaherrera Loor.

## Build locally

```bash
cd paper
latexmk -pdf paper_main.tex        # pdfLaTeX + BibTeX; output: paper_main.pdf
```

## Build on Overleaf

1. Upload `paper_main.tex`, `references.bib` and the folder `figures/`.
2. Menu > Compiler: **pdfLaTeX**. Main document: **`paper_main.tex`**. Overleaf runs BibTeX automatically.

## Files

- `paper_main.tex`: the whole paper (abstract; introduction; related work; data and methodology; requirements and
  design; implementation and reproducibility; results: findings and evaluation; discussion and limitations;
  conclusion; declarations).
- `references.bib`: bibliography. Every entry was checked by web search on 2026-12-07; fields that could not be
  confirmed are left out (see the header of the file).
- `paper_numbers.csv`: every number of Section 6.1 with its source file and line numbers. Regenerate with
  `python -m src.paper_numbers`.
- `figures/`: screenshots of the dashboard (light theme). Regenerate with `python -m src.paper_figures`
  (Playwright, headless Chromium; serves `web/` locally, or `--url` for the published site).
- `paper_main.pdf`: the compiled paper (committed as the deliverable).

## Where the numbers come from

- Section 1 and the abstract: `data/processed/employment_rates_monthly.csv` and `basket_vs_sbu_monthly.csv`
  (file and line in the footnotes).
- Section 3 (quality checks): `data/processed/qa/*.json` and `qa/enemdu_validation_quarterly.csv`.
- Section 6.1 (findings): `paper_numbers.csv` (keys in the text) and `docs/evaluation/expected_answers.csv` (T1–T5).
- Table 7 (latency): `docs/evaluation/latency_results.csv` (measured 2026-12-02).
- Nothing in the paper claims sessions with people: none have been run.

## Draft markers

`\todo{}` and `\unv{}` are still defined in the preamble for future drafts. The final build uses
`\showtodofalse`, and the text contains no markers (`grep -n '\\todo\|\\unv' paper_main.tex` returns only the
definitions).
