# Session protocol

_Status: ready to run. No session has taken place yet._

## Participants

- **Who:** 5–8 classmates or other university students. They are the secondary audience of the dashboard
  (the primary audience, data journalists and labour-policy analysts, could not be recruited; this limit is
  reported in the paper).
- **Inclusion:** reads English well enough to follow the dashboard; has not seen the dashboard in detail before.
  People who helped build or review the project are not included.
- **Background collected (no names):** field of study, semester, self-rated familiarity with charts (1–5),
  and with Ecuador's labour statistics (1–5). Nothing else.
- **Identifiers:** P01, P02, … The key between identifiers and names is not written down anywhere.

## Consent and data protection

- Participation is voluntary, unpaid, and can stop at any moment without giving a reason.
- The participant reads and signs `consent_form.md` before anything else.
- Recorded: answers, times, ratings and the observer's notes. Screen or audio recording **only** if the
  participant ticks that box on the consent form; recordings stay on the author's computer, are never
  committed or published, and are deleted after the course ends.
- Only aggregated or anonymised results (identifiers P01…) go into the repository and the paper.
- **Pending:** ask the instructor whether a course study like this needs approval from a university ethics
  committee, and record the answer here.

## Setting

- Published dashboard: https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/
  (record the commit of `web/` that was live on the day of the session).
- Laptop with a mouse, Chromium-based browser, browser window maximised and at least 1200 × 640 px (so the
  whole dashboard is on one screen), zoom 100 %. Same device for all participants if possible; note the device
  and browser on the observer sheet otherwise.
- **Light theme for everyone** (button in the top-right corner): the theme is remembered by the browser, so
  check it before each session.
- Reload the page before each participant, so every session starts in the default state
  (group National, whole period, city Quito, no "i" panel open).
- One observer (the author), who reads the tasks, keeps time and takes notes.

## Session plan (about 30 minutes)

| Step | Time | What happens |
|---|---|---|
| 1 | 3 min | Welcome, consent form, background questions. |
| 2 | 2 min | Short introduction read from the script below. **No demonstration** of the brush, chips or city click: finding them is part of what is evaluated. |
| 3 | 3 min | Practice task (not scored), to get used to thinking aloud. |
| 4 | ~15 min | Tasks T1 → T5, each followed by the Single Ease Question. |
| 5 | 5 min | System Usability Scale and open questions Q1–Q4. |
| 6 | 2 min | Thanks; answer any questions about the project. |

**Introduction script:** "This dashboard compares the quality of jobs in Ecuador with the cost of the basic
family basket, from September 2020 to April 2026. I am testing the dashboard, not you. Please think aloud:
say what you are looking at and what you are trying to do. I will read each task; answer aloud when you are
ready. I cannot help with the tasks, but you can say 'I give up' at any time."

## Tasks and order

- The questions are in `task_sheet.md`. The participant has the sheet; the observer also reads each task aloud.
- **Fixed order T1 → T5.** The tasks go from one view (T1) to the group selector (T2), a second view (T3),
  coordinated views (T4) and period, gaps and breaks (T5). Later tasks depend on discovering controls used
  earlier, so the order is kept the same for everyone. **Threat:** learning effects make later tasks look
  easier than they are; this is reported, and per-task results are not compared as if order did not matter.
- Between tasks the page is **not** reloaded, except the observer resets the period to "All" and the group
  to National before T3, T4 and T5 (the task text says which period to select).

## Timing and limits

- The clock starts when the participant has finished reading the question and stops when they give the
  final answer (they may correct themselves; the last answer counts).
- Limit: 3 minutes for T1–T4, 4 minutes for T5. At the limit the task is recorded as "gave up / time out"
  and the session continues.
- If the participant asks for help, the observer answers only "What would you try?" A second request is
  answered with a hint (e.g. "look at the controls above the charts"), and the task is recorded as "with help".

## Scoring

Each item of a task (see `expected_answers.csv`, column `item`) is scored against the expected answer:

| Score | Meaning |
|---|---|
| correct | matches the expected answer within the tolerance |
| partial | some items correct, others wrong or missing |
| wrong | the answer is not the expected one |
| gave up | gave up or reached the time limit |

Tolerances (because values may be read from a tooltip, a table or by eye):
- percentages of the labour force (T1, T2): ± 0.2 pp; direction (rose/fell, which gap is larger) must be exact;
- share of the basket (T3a): ± 1 percentage point; dollar gaps (T3b, T3c): ± USD 2;
- names of cities, spending groups, quarters and months (T4, T5): exact;
- money values in T4b: ± USD 2.

A task is **correct** when all its items are correct.

## What is recorded

| Where | What |
|---|---|
| `observer_sheet.md` (one printed copy per participant) | time, answers, success, help, think-aloud notes, problems seen |
| `results_template.csv` | one row per participant × task, copied from the observer sheet |
| `questionnaire_template.csv` | one row per participant: background, SEQ per task, SUS items, open answers |

The filled-in files are saved as `results.csv` and `questionnaire.csv` in this folder (anonymised), and the
analysis is written to `results.md`. **These do not exist yet: the sessions have not been run.**

## Pilot

Run the full protocol once with one person (not counted in the results) to check timing, the wording of the
tasks and the reset steps. Change the task text only if it was misunderstood, and record the change here.
**Pending.**
