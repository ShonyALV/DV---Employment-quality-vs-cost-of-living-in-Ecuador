# Prompt to start phase 4 (evaluation) in a new Claude Code chat

Language: talk to me in Spanish in this chat. Everything you write in the repository stays in English
(CLAUDE.md §2).

## Context

Read, in this order: `CLAUDE.md`, `docs/STATUS.md`, `README.md`, `docs/data_notes.md`, `web/method.html` and
`docs/ai/kickoff_prompt.md` (phase 4 is described there). Phases 0–3 are done:

- Data pipeline in `src/` (one script per view, `python -m src.build_all`), outputs in `data/processed/`.
- D3 dashboard in `web/`, published at
  https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/
- Tests: `python -m pytest` (data + Playwright browser tests). `WEB_URL=<url> python -m pytest tests/web`
  runs the browser tests against the published site.

Environment notes:
- Use the project's virtual environment: `.venv/Scripts/python.exe`. The terminal may have another project's
  venv active (`VIRTUAL_ENV` points elsewhere), so plain `python` may be the wrong interpreter.
- ENEMDU microdata are outside the repo, in the folder given by `ENEMDU_DIR`. Never copy, print or commit them.

## Phase 4 – Evaluation

Work in plan mode: show me the plan, wait for my OK, then do it, test it, commit it (small commits, I am the
only author, no AI trailers) and update `docs/STATUS.md`. Ask before pushing.

1. Propose an evaluation by Munzner level (domain, data/task abstraction, encoding/interaction, algorithm),
   with a validation method for each level and the threat it addresses.
2. Define tasks T1–T5 that cover R1–R5. For each task: the question a participant reads, the view(s) and
   interaction needed, and the **expected answer computed from the data by a script** (for example
   `src/evaluation_answers.py` writing `docs/evaluation/expected_answers.csv`), with the source file and rows
   of every number. Check that each task has one clear correct answer in the dashboard as published.
3. Prepare the protocol (participants, consent, think-aloud, timing, order of tasks, what is recorded) and
   the forms (task sheet, post-task questionnaire, a results template to fill in), in `docs/evaluation/`.
4. Algorithm level: measurements that you can actually run (for example interaction latency of the brush and
   the city selection with Playwright). Report what was measured, how and on which machine; do not claim
   anything that was not measured.
5. Do **not** write results of sessions with people: they have not happened. I will run the sessions and give
   you the data later. Mark anything not yet done as pending.

Start by reading the files above and showing me the plan.
