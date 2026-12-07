# Phase 5 – Final paper, graded with a rubric (deadline: TODAY)

Language: talk to me in Spanish. Everything written in the repository is in English (CLAUDE.md §2).
I am the only author of every commit: no AI trailers (CLAUDE.md §8). Ask before pushing.
Use the project venv: `.venv/Scripts/python.exe`.

## Read first, in this order
`CLAUDE.md`, `docs/STATUS.md`, `README.md`, `docs/data_notes.md`, `web/method.html`,
`docs/evaluation/` (all files, especially `evaluation_plan.md`, `expected_answers.csv`, `latency.md`),
`paper/paper_main.tex`, `docs/progress_report/progress_report.tex`, `paper/references.bib`.

## Diagnosis (check it, tell me if anything is wrong)
- `paper/paper_main.tex` is an OLD skeleton (31 \todo, 9 \unv). It describes an Altair prototype, May 2026
  microdata, the CFBC of Aug 2026 and an income-by-sex table. None of that is the current project.
- The current project: D3 dashboard in `web/` (published on GitHub Pages), period Sep 2020 – Apr 2026, old
  CFB basket (no CFBC), view C = quarterly city income / basket 2021-Q3 – 2025-Q4, view D = 4 CFB spending
  groups, brush on A drives B, C and D, group chips at the top (instructor feedback), SBU verified with legal
  basis (`data/reference/minimum_wage_sbu.csv`), 48 tests, latency measured (`latency.md`).
- `docs/progress_report/progress_report.tex` (submitted 26 Oct) has the better structure and author block.
- `paper/figures/` is empty. `references.bib` still has an "UNVERIFIED" header and lacks the evaluation
  references (Lam et al. 2012, Brooke 1996, Sauro & Dumas 2009).

## The rubric (10 points). Write the paper to reach "Excellent" in every criterion
| Criterion | Pts | "Excellent" means |
|---|---|---|
| C1 Problem, motivation, related work | 1.5 | Well-defined problem, relevant motivation, analytical question, appropriate literature |
| C2 Data and methodology | 2 | Well-documented acquisition, preparation, limitations, and application of Munzner's model |
| C3 Requirements and visualization design | 3 | Clear requirements, complete traceability matrix, justified encodings and interactions, informative figures |
| C4 Results, evaluation, reproducibility | 2.5 | Meaningful findings, evidence of requirement fulfillment, appropriate evaluation, reproducible implementation |
| C5 Scientific writing and discussion | 1 | Clear scientific English, appropriate structure, citations, critical discussion and limitations |

Section structure (course brief + rubric): Abstract; 1 Introduction (C1); 2 Related Work (C1);
3 Data and Methodology (C2); 4 Requirements and Visualization Design (C3); 5 Implementation and
Reproducibility (C4); 6 Results: Findings and Evaluation (C4); 7 Discussion and Limitations (C5);
8 Conclusion; Declarations; References. Rough page budget ∝ points: C3 is the largest section.

## Global rules
- Honesty wins over the rubric: never invent data, participants, quotes, scores, latencies or citations to
  fill a criterion. If a criterion cannot reach "Excellent" honestly, write it as well as the evidence allows
  and tell me what is missing.
- Every number comes from a repo file (`data/processed/`, `data/processed/qa/`, `data/reference/`,
  `docs/evaluation/`) and the text, a table note or a footnote says which file and row/variable. If a number
  is in no file, do not write it: tell me.
- Remove everything that no longer exists (Altair as product, May 2026 microdata, CFBC, Aug 2026 snapshot,
  income-by-sex table). Mention Altair only as the earlier prototype.
- Every reference is verified with a web search now (authors, title, venue, volume, pages, DOI). If a field
  cannot be confirmed, omit it rather than guess, and tell me.

## Work plan (show me a short plan first, wait for my OK, then work without stopping unless blocked)

### 0. Check the base
Run `python -m src.build_all` and `python -m pytest` to confirm the outputs are current. Start from the
progress-report text and rewrite every section.

### 1. C1 – Problem, motivation, related work (1.5)
- Introduction: the problem (low open unemployment vs. low adequate employment and the basket cost), why it
  matters for the target users (data journalists, labor-policy analysts), the gap (INEC publishes ENEMDU and
  the basket as separate products, not linked by group, city and period), the analytical question stated
  verbatim, and a numbered list of contributions. Use numbers from the processed files with their source.
- Related work, with verified sources, in 3–4 paragraphs that each end by saying how this project relates or
  differs:
  (a) design and validation methodology (Munzner 2009/2014, Sedlmair et al. 2012);
  (b) encoding and perception (Cleveland & McGill 1984, Byron & Wattenberg 2008; others only if verified);
  (c) interaction and coordinated multiple views (Heer & Shneiderman 2012; search for and verify a classic
      reference on coordinated/multiple views, e.g. Roberts 2007 or Wang Baldonado et al. 2000);
  (d) labor-market, wage or cost-of-living visualization: search for 2–4 real, verifiable examples
      (peer-reviewed papers or official dashboards, e.g. statistical offices or ILO). Cite only what you find
      and verify; if you find little, say that the scope of the review is limited.
  (e) evaluation of visualization (Lam et al. 2012) can go here or in section 6.

### 2. C2 – Data and methodology (2)
- How Munzner's model was APPLIED: a table with the four levels × (decisions it drove in this project,
  threat, validation method, status), plus a paragraph with concrete decisions that the model changed
  (e.g. no map because data do not go below urban/rural; household income because the basket is per
  household; R5 added after finding breaks; quarterly city income because monthly ENEMDU is not
  representative by city; brush driving C and D after the instructor's feedback).
- Upstream assumptions stated explicitly (Munzner) and which are verified now.
- Sources table: source, variables used, coverage, access date, license, link to `docs/data_notes.md`.
- Acquisition: where each file comes from and how it is obtained (incl. RAR files named .zip, detected by
  magic bytes; microdata kept outside the repo via `ENEMDU_DIR`).
- Preparation: one paragraph per script in `src/` (parsing INEC formats, reshaping, weighted medians,
  `999999` as non-response, household aggregation, quarterly city medians, joins with the basket and SBU).
  A pipeline figure or table (raw file → script → processed CSV → view).
- Quality checks with numbers from `data/processed/qa/*.json` and
  `enemdu_validation_quarterly.csv` (e.g. microdata reproduce INEC's quarterly rates within 0.05 pp over
  216 comparisons; composition sums; group sums of the basket; months recovered; months missing).
- Limitations of the data: missingness (quarters and months missing, and why), breaks (2020 gap, INEC
  recalculation Sep 2020 – May 2021, CFB → CFBC Jul 2026 avoided by the period choice), uncertainty
  (survey sample, n per city-quarter, low_sample flag, no confidence intervals), units (basket for a
  4-member household vs. household labor income), self-reported income, all UNVERIFIED items of STATUS.md.
- Ethics and licensing: CC BY 4.0, person-level microdata never published, only aggregates.

### 3. C3 – Requirements and visualization design (3) — the largest section
- Users and tasks: abstract tasks in Munzner's vocabulary (e.g. discover trends, compare, derive, lookup,
  filter) linked to concrete domain questions.
- Requirements R1–R5, each stated BEFORE any chart, one sentence each.
- Complete traceability matrix (one row per requirement, all columns filled): ID | user need / task |
  required data (file + variables) | visual encoding | interaction | justification (with citation) |
  evaluation evidence (task T1–T5 + test name + result). No empty cells; if evidence is missing, write
  "not run" explicitly.
- Per-view design rationale (A, B, C, D): marks, channels, scales, why this idiom and which alternatives
  were considered and rejected (e.g. stacked area vs. small multiples of lines for A; why y-axis from 0 in B;
  sorted bars vs. map for C; bars vs. stacked bar for D), with perceptual citations.
- Interaction table: interaction → effect on each view → requirement served (brush, period presets, group
  chips, city click/Enter, tooltips, "i" panels with tables, theme). Explain the coordination model (what
  each selection changes and why C/D aggregate over the brushed period).
- Color and accessibility: Okabe–Ito, palette-checker results (light and dark), keyboard access, table views,
  390 px layout; state what was not tested (screen readers, other browsers, touch).
- Deviations from the proposal and from the progress report, with the reason for each.
- INFORMATIVE FIGURES (`paper/figures/`, PNG, light theme), produced by a reproducible Playwright script
  (e.g. `src/paper_figures.py`):
  F1 traceability diagram (keep the TikZ one, add R1–R5 → views A–D);
  F2 full dashboard in a staged state (brush on a period, a group chip, a city selected in C);
  F3 annotated version labelling views A–D, controls and R1–R5;
  F4 coordination sequence: two or three small screenshots showing how one brush/selection changes B, C, D;
  Each caption says what the reader should notice and which requirement it supports. Every figure is
  referenced in the text.

### 4. C4 – Implementation, reproducibility, findings and evaluation (2.5)
- Implementation: architecture (pipeline → CSVs → D3 ES modules, state and dispatch), libraries and
  versions, published URL, repository URL.
- Reproducibility box: exact commands to rebuild data, run tests and serve the site; what needs the
  microdata and how to obtain them; what runs without them; test counts by type (re-run and report the
  real numbers and date).
- FINDINGS (new subsection, "Results"): 4–6 substantive findings about Ecuador that a user can obtain
  with the system, each with numbers and their source, e.g. evolution of adequate employment, the
  urban–rural vs. men–women gap, minimum wage coverage of the basket and the dollar gap over time, the city
  with the lowest income/basket ratio and its most expensive spending group, and what the data gaps prevent
  us from saying. Use `docs/evaluation/expected_answers.csv` and the processed CSVs. Descriptive only: no
  causal claims, no significance claims.
- Evidence of requirement fulfillment: a table R1–R5 × (task, how the dashboard answers it, automated
  evidence: `tests/web/test_evaluation_tasks.py` result and date, human evidence if any).
- Evaluation by Munzner level (Lam et al. 2012 scenario): algorithm level → re-run
  `src/measure_latency.py` (local and published) because `latency.md` predates the redesign, report median,
  p95, machine and the 100 ms threshold with a citation if verified; encoding/interaction → task-based
  sessions: if `docs/evaluation/results.csv` and `questionnaire.csv` exist, analyse them (success, time,
  errors, SEQ, SUS score per Brooke's formula, n) in `docs/evaluation/results.md` and report them; if not,
  state clearly that no sessions with people were run and present the protocol as planned work;
  abstraction level → task walkthroughs; domain level → only partly validated (students, not the target
  users). NEVER invent participants, quotes or scores.

### 5. C5 – Writing, discussion and limitations (1)
- Discussion: what the findings mean for the analytical question (carefully, descriptive), what the design
  does well and what it does not (e.g. one group at a time vs. side-by-side comparison for R2), lessons on
  applying the nested model (decisions that flowed between levels), threats to validity (internal,
  external, construct), and future work (confidence intervals with survey design, more microdata, sessions
  with real target users, provincial detail if available).
- Writing: academic English, active and precise, consistent terms (define CFB, SBU, ENEMDU, adequate
  employment on first use), every table/figure referenced, no repeated text between sections,
  consistent tense. Proofread once at the end.

### 6. Declarations
AI use (Claude via Claude Code, authorized by the instructor; prompts in `docs/ai/`; the author checked
and is responsible for the content), data and code availability (repository and GitHub Pages URLs),
reused code and licenses (D3 v7 vendored with its license, INEC data CC BY 4.0, MIT code), microdata not
redistributed + how to obtain them.

### 7. Build and checks
- Compile with `latexmk -pdf`. Report errors, warnings (undefined references/citations, overfull boxes)
  and page count.
- `grep -n '\\todo\|\\unv' paper/paper_main.tex` must return nothing before the final build; only then set
  `\showtodofalse`. If a marker cannot be resolved, rewrite the sentence as a stated limitation, never hide
  it, and list it for me.
- Check that every `\cite` key exists in the .bib and every .bib entry is cited.
- If the paper is longer than 12 pages, ask me for the page limit before cutting.

### 8. Housekeeping
Fix `paper/OVERLEAF_NOTES.md` (main file is `paper_main.tex`), update the README paper section and
`docs/STATUS.md` (phase 5), save this prompt as `docs/ai/phase5_prompt.md`. Small commits, e.g.
`docs(paper): rewrite design section for the D3 system`.

## When you finish, tell me in Spanish
1. A rubric self-assessment table: criterion | expected level (Excellent/Partial) | where in the paper it is
   satisfied (sections, tables, figures) | what is still weak and why.
2. What you changed, what you tested (commands and results), what you could NOT verify.
3. Page count and the path of the final PDF.

---

_Follow-up from the author: "OK, adelante; versiona el PDF final" (go ahead; commit the final PDF)._
