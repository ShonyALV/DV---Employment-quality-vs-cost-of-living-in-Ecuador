# Kickoff prompt for Claude Code (paste into the Claude Code chat, in plan mode)

Language: talk to me in Spanish in this chat. The dashboard, the report/paper and every file in the repo
must be in English (see CLAUDE.md §2).

Read CLAUDE.md completely, then PROJECT_CONTEXT.md, then look at every file and folder in this repository.
We will finish the project in phases. Work in plan mode: for each phase, show me the plan, wait for my OK,
do it, test it, commit it (I am the only author, no AI trailers), and update docs/STATUS.md before moving on.

## Phase 0 – Inventory (no changes yet)
- List what exists: data, scripts, notebooks, Altair prototypes, paper, slides, figures.
- Say what is duplicated, outdated or in conflict, and what is missing.
- Check that no ENEMDU microdata or other person-level file is inside the folder. If any is, stop and tell me.
- Propose the target folder structure below (adapt it if you find a better reason) and a list of moves.

Target structure:
```
data/raw/            (gitignored: canasta_raw/, INEC zips)
data/processed/      (aggregated CSVs, committed)
src/                 (Python pipeline: build_basket_city.py, build_city_income.py, ...)
web/                 (D3 dashboard: index.html, css/, js/, data/)
paper/               (paper_main.tex, references.bib, figures/)
prototypes/altair/   (old notebooks and HTML, kept as history)
docs/                (STATUS.md, design notes, evaluation plan and results)
README.md, LICENSE, .gitignore, CLAUDE.md
```

## Phase 1 – Repository setup
- git init (if needed), .gitignore (microdata, data/raw, .env, caches, LaTeX build files), README skeleton,
  LICENSE for the code (ask me which one) and a data notice crediting INEC under CC BY 4.0.
- Move files with git mv. First commit.

## Phase 2 – Data pipeline
- View D: parse data/raw/canasta_raw into data/processed/basket_by_city_monthly.csv (date, city, group,
  cost_usd), with the checks of CLAUDE.md §5. Report missing months.
- View C: quarterly median household labor income by city from the ENEMDU microdata in ENEMDU_DIR,
  divided by the mean city basket of the same quarter. Output only aggregates with sample sizes:
  data/processed/city_income_quarterly.csv. If the microdata are not available yet, build the script, test it
  on whatever I have, and tell me what is missing.
- Re-check A and B against their sources. Tests for each script.

## Phase 3 – D3 dashboard (web/)
- Views A, B, C, D and the group chips at the top, coordinated as in CLAUDE.md §3–4:
  brush on A filters B (focus + context) and recomputes C (quarters inside the brush) and D (mean of the months
  inside the brush) for the selected city; clicking a city in C updates D; chips update A.
- Clear empty states ("no data for this period"), tooltips, legends, notes about data breaks.
- A website around the dashboard: overview with key figures computed from the data, method (R1–R5), data tables
  with download, sources and AI declaration.
- Explain to me in Spanish, briefly, each new D3 concept you use. Test in a headless browser.
- Publish with GitHub Pages (tell me the steps I must do on GitHub).

## Phase 4 – Evaluation
- Propose an evaluation by Munzner level (domain, abstraction, encoding/interaction, algorithm), with tasks
  T1–T5 and their expected answers computed from the data. Prepare the protocol and forms.
- Do NOT write results that have not happened. I will run the sessions and give you the data.

## Phase 5 – Paper and final deliverables
- Update paper/paper_main.tex to the D3 system, the new data (quarterly C, monthly D) and the period
  Sep 2020 – Apr 2026. Verify every reference with a web search. Keep \todo and \unv until I ask for a clean version.
- Compile and report warnings. Update README (how to run, data sources, structure, AI declaration).

Start with Phase 0 now.
