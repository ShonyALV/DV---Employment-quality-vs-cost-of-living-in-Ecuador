# Article skeleton: "Is Decent Work Affordable?" (Overleaf package)

Course: Data Visualization (ECMC-COM-1128, 2026SEM02). Author: Jhony Peñaherrera Loor.

## Upload to Overleaf
1. Overleaf > New Project > Upload Project > select this .zip.
2. Menu > Compiler: **pdfLaTeX**. Main document: `main.tex`. Overleaf runs BibTeX automatically.
3. Put the figure(s) from the Colab notebook in `figures/` (see `figures/README.txt`).

## Files
- `main.tex`: the whole article (sections follow the course brief: abstract; introduction and related work; data and methodology; requirements and design; implementation, results and evaluation; discussion; conclusion; declarations).
- `references.bib`: bibliography. Entries at the top are verified against the course statement or the project notes; the ones below the "UNVERIFIED" line were written from memory and must be checked.
- `figures/`: images used by the article.

## Draft markers (search for them before submitting)
- `\todo{...}`: red, something you still have to write, run or decide.
- `\unv{...}`: dark orange, a claim not yet checked against a source.
- For the very last build only, set `\showtodofalse` in the preamble. Do it only after every marker has been resolved, not to hide them.

## What the text already states, and from where
- Figures such as 3.1%, 34.3%, 19.5% (Apr 2026): `2. Tasas.csv`. Informality 55.8%: `4. Sectorización del Empleo.csv`. Basket US$828.06: `1.Costo_serie.csv`.
- Transformation check (Table 3) and the 48 non-response incomes: output of notebook cell 4. Re-run it and confirm.
- Task ground truth (Table 6): computed from `employment_rates_tidy.csv`, `basket_vs_sbu_monthly.csv`, `city_income_vs_basket.csv`, `basket_by_city_2026_08.csv`.
- **Nothing in the text claims a user evaluation, a latency measurement, or a finished D3 port.** Those are `\todo` items.

## To verify or complete before submitting
- SBU values against Ministry of Labor decrees; CFBC household size; wording of INEC's notes (Sep 2020-May 2021 recalculation; gap in 2020); city code-name mapping (DPA).
- Page limit, format and deadline: not in the project files; check Moodle.
- Related-work paragraph on labor-market or cost-of-living visualizations: only a placeholder.
- Every entry marked UNVERIFIED in `references.bib` (title, venue, pages), or delete it and its citation.
- Repository URL, run instructions, reused code, AI-use statement (confirm the wording).
