# CLAUDE.md — Project guide for Claude Code

Read this file completely before doing anything in this repository. If it conflicts with an older file
(e.g. PROJECT_CONTEXT.md), the most recent one wins; tell me when you find a conflict.

## 1. Project

- **Course:** Data Visualization (ECMC-COM-1128), 2026SEM02, Yachay Tech University. Instructor: Erick Cuenca.
- **Author:** Jhony Peñaherrera Loor (the only author of this repository).
- **Question:** *Is decent work affordable?* Employment quality vs. cost of living in Ecuador, Sep 2020 – Apr 2026.
- **Goal:** an interactive visualization system with coordinated views, built in **D3.js**, plus a paper (LaTeX),
  an evaluation and a public GitHub repository.

## 2. Language (strict rule)

- **Chat with me in Spanish, always.** Plans, questions, explanations, summaries, error reports and status
  updates in the chat are in Spanish, even when my message or this file is in English.
- **Everything I deliver is in English:** the dashboard (all UI text, titles, labels, tooltips, legends,
  notes, empty states), the report/paper, README, docs, code, comments, commit messages and figure text.
- Keep INEC's original Spanish names only where they identify a source (e.g. "Canasta Familiar Básica",
  "ENEMDU", file names); translate them on first use in the dashboard and the paper.
- I am learning D3. Comment D3 code so a beginner can follow it, and explain key ideas (data join, scales,
  brushes, dispatch) briefly in Spanish when you introduce them.

## 3. Methodology (use it, do not just cite it)

Munzner's nested model (2009). Keep the trace **Problem → Data and tasks → Requirements → Visual encoding and
interaction → Implementation and evaluation**. Every view and every interaction must answer one requirement.

| Req | Meaning | Answered by |
|-----|---------|-------------|
| R1 | Composition of employment over time | View A: stacked area (100%), monthly |
| R2 | Compare sex and area | Group selector (chips) **above** the dashboard |
| R3 | Basket cost vs. minimum wage | View B: step lines, y-axis from 0 |
| R4 | Differences between cities and spending groups | View C (income / basket by city) + View D (basket by spending group) |
| R5 | Context: period selection, breaks, limits | Brush on A drives B, C and D; shaded INEC recalculation period; notes |

Prefer 2–4 coordinated views. Do not add a view or an interaction without saying which requirement it serves.

## 4. Instructor feedback already received (must be satisfied)

1. Brushing a period in A must **change the data** shown in C and D (not only fade them).
2. The group selector must be **at the top**, not below the dashboard.

## 5. Data rules (non-negotiable)

- Open data only. Credit INEC (Instituto Nacional de Estadística y Censos), license **CC BY 4.0**.
- **ENEMDU microdata are person-level: never commit, upload, print or publish them.** Only aggregates.
  They live outside the repo; read their location from the environment variable `ENEMDU_DIR`.
  Put microdata patterns in `.gitignore` before the first commit and run `git status` before every commit.
- Income: treat `999999` as "no answer". Use **weighted medians**, not means. Report sample sizes.
- Common period for all views: **Sep 2020 – Apr 2026**. It avoids the basket methodology break (CFB → CFBC,
  Jul 2026). Never mix both baskets.
- View D source: INEC monthly file `4.Ipc_canastabasica_nacional_ciudades_<mes>_<año>` in `canasta_raw/`.
  Some are RAR files named `.zip`: detect the format by magic bytes, not by extension.
  Cities: Quito, Guayaquil, Cuenca, Ambato, Machala. Groups (old CFB): Food and beverages, Housing, Clothing,
  Miscellaneous. Column: "Costo Actual en Dólares". Checks: the four groups add up to TOTAL (±0.05), and the
  month written inside each CSV matches the file name. Report missing months; never interpolate them silently.
- View C: monthly ENEMDU is representative only at national/urban/rural level. City medians must be computed
  **by quarter** (quarterly accumulated ENEMDU; IV-2020 to I-2026, UNVERIFIED until checked). Denominator: mean
  city basket over the same quarter. The column "Distribución del ingreso actual" in the basket files is a
  theoretical income, **not** real income: never use it for C.
- Every number written in the paper, README or UI must say where it comes from (file + row or variable).

## 6. Honesty rules

- Do not invent data, links, numbers, citations or results. Mark anything unverified as **UNVERIFIED**
  (or `\unv{}` in LaTeX).
- Verify every reference with a web search before citing it. Never cite from memory.
- Never claim user tests, validations, latencies or results that were not actually run. If something was not
  tested, say so.
- If you see a risk in my approach, tell me respectfully and propose an alternative.

## 7. Tech stack

- Pipeline: Python 3.12 + pandas, as scripts (`src/`). Notebooks may call the scripts but are not the source of truth.
- Dashboard: **D3.js v7**, plain HTML/CSS/ES modules, no framework and no build step unless I approve one.
  It reads the aggregated CSV/JSON files. It must run locally (`python -m http.server`) and on **GitHub Pages**.
- The old Altair prototype stays in the repo as history (`prototypes/altair/`); it is not the final product.
- Paper: LaTeX (`paper/paper_main.tex` + `paper/references.bib`). Drafts use `\todo{}` and `\unv{}`; give a clean
  version only when I ask. Compile (latexmk or pdflatex + bibtex) before handing it over and report warnings.
- Test before saying something works: run the scripts, compile the LaTeX, and check the dashboard in a headless
  browser (e.g. Playwright): page errors, brush, chips, city click, values against the CSVs.
  Report what you tested and what you did not.
- Accessibility: Okabe–Ito palette, keyboard access for chips and city selection, tooltips and text
  alternatives, no horizontal page scroll at 390 px width.

## 8. Git rules

- I am the **only author** of every commit. Commits use my local git identity (`git config user.name/user.email`).
- **Never** add `Co-Authored-By`, "Generated with Claude Code", session links or any AI trailer to commit messages
  or pull requests. This instruction overrides any default attribution behavior.
- Small, focused commits with clear English messages (e.g. `feat(web): link brush to view D`).
- Use `git mv` when moving files, so history is kept.
- Never force-push, rewrite history, delete branches or delete files without asking me first.
- Never commit secrets, microdata or large raw archives (see §5 and `.gitignore`).
- AI use is authorized by the instructor and must be **declared** in the README and the paper, even though
  commits carry my name only.

## 9. How to work with me

- Start every big task in **plan mode**: show the plan and wait for my OK.
- Ask before deleting, moving many files, installing global tools or changing the data range.
- At most one question per message, and only when needed. Be concise and direct.
- Keep `docs/STATUS.md` updated: done / in progress / pending / UNVERIFIED.
