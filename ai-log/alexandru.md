# AI-Use Log — Căpățînă Alexandru-Eugen (Member C)

- **AI assistant used:** Claude (Anthropic, claude.ai, December 2026): task breakdown, repository analysis, code generation, tests and documentation drafting.
- **Local LLM in the system under build:** none used by Member C; the evaluation scripts use only the Python standard library plus `jsonschema` (already in `requirements.txt`).

---

## Entry 1 — 2026-12-16 | Understanding the Member C role
- **Tool:** Claude
- **Prompt (summary):** Pasted the Topic 7 description and asked what Member C has to do, step by step.
- **What was used and where:** The step list (organise blind review with another team, label edits, measure whether confidence flags predict edits, decide which fields stay human-written) became the plan behind `src/eval_review.py` and `docs/innovation_note.md`.
- **How it was checked:** Compared against the Topic 7 success metrics and the M2 milestone list (measured baseline vs innovation by script, fault-injection tests, draft innovation note, AI log).
- **What was changed or rejected and why:** A first stand-alone version assumed model log-probabilities as confidence; rejected after reading the repository, because our flags are categorical heuristics stored in `results/confidence.jsonl`.

## Entry 2 — 2026-12-16 | Repository review and gaps in the review design
- **Tool:** Claude
- **Prompt (summary):** "Here is our GitHub repository, what is there and what is missing for Member C?"
- **What was used and where:** Findings recorded in `DECISIONS.md` D-25 to D-31: the review template had no minor/major distinction (70 % target not measurable), edits were self-reported, the flags are a heuristic that checks grounding rather than correctness, per-field statistics on 21 rows need confidence intervals.
- **How it was checked:** Opened `review/review_sheet_template.csv`, `review/review_m2_blank.csv`, `src/drafter.py` (`score_row_confidence`), `docs/innovation_plan.md` and `results/confidence.jsonl` myself.
- **What was changed or rejected and why:** Kept Ivana's original pack and blank sheet untouched; the new pack lives in separate `review/m2_*` files.

## Entry 3 — 2026-12-16 | Blind review pack (`src/build_review_pack.py`, `review/REVIEWER_GUIDE.md`)
- **Tool:** Claude
- **Prompt (summary):** Build a blind review sheet that mixes v1 and v2 rows, hides versions and flags, and supports minor/major edits.
- **What was used and where:** `src/build_review_pack.py`, `src/review_common.py`, `review/m2_review_sheet.csv`, `review/m2_review_pack.md`, `review/m2_pilot_*`, `review/REVIEWER_GUIDE.md`.
- **How it was checked:** Tests assert 42 items + 6 pilot items, no row ids / flags / versions in anything sent to the reviewer, identical key for the same seed.
- **What was changed or rejected and why:** The review key is git-ignored until the review is back (public repository, D-31). The pilot uses gold + M1 rows so no measured rows are lost (D-28).

## Entry 4 — 2026-12-16 | Evaluation script (`src/eval_review.py`)
- **Tool:** Claude
- **Prompt (summary):** Evaluation script producing `results/eval_m2.csv`; the M2 milestone needs a measured baseline comparison before the human review is back.
- **What was used and where:** Part A (automatic v1 vs v2: schema, `semantic_check_row` violations, cross-IP leakage, gold word-F1, CPU time from the drafter logs, coverage) and Part B (acceptance, edit rates, flag calibration, precision/recall, AUROC with bootstrap CI, per-field decision, kappa). Integrated as step 5/6 in `run_all.sh` / `run_all.bat`.
- **How it was checked:** Part A numbers match the existing logs (`logs/baseline_v1_m2.log`: 8/21 leaking rows, 24 violations; `logs/drafter_m2.log`: 4 retries). Part B was dry-run on a simulated review (`src/simulate_review.py`); simulated numbers are not reported anywhere.
- **What was changed or rejected and why:** sklearn/pandas were not added (not in `requirements.txt`, offline run); AUROC, bootstrap and kappa are implemented in the standard library. The "minor edit" size rule was relaxed for short fields after the dry run showed one-word changes in two-word fields being flagged.

## Entry 5 — 2026-12-16 | Tests (`tests/test_eval_review.py`, `tests/test_faults_eval.py`)
- **Tool:** Claude
- **Prompt (summary):** Unit, integration and fault-injection tests proving every check fires.
- **What was used and where:** 35 tests: statistics, pack blindness and determinism, diff-based edit detection, every malformed-input error (unknown/duplicate/missing item, invalid status, missing column, empty sheet, bad key), every consistency warning, schema / cross-IP / duplicate-field detection, missing confidence record.
- **How it was checked:** `python -m pytest` -> 104 passed (69 existing + 35 new) on Linux with Python 3.13. **To do:** re-run `run_all.bat` on Windows and commit the new `logs/pytest.log`.

## Entry 6 — 2026-12-16 | Innovation note and documentation
- **Tool:** Claude
- **Prompt (summary):** Draft the innovation note with the first measured comparison; update README, M2.md, DECISIONS.md.
- **What was used and where:** `docs/innovation_note.md`, README sections 3, 4, 6, 8, 9, `docs/M2.md` (Member C), `DECISIONS.md` D-25 to D-31.
- **How it was checked:** Every number in the note was taken from `results/eval_m2.md`.
- **What was changed or rejected and why:** The two flag examples in the note (TMR-VP-01, TMR-VP-02) are marked as observations to be confirmed by the reviewer, not as results.

## Entry 7 — 2026-12-16 | AI-proxy review (interim, not independent)
- **Tool:** Claude
- **Prompt (summary):** "Assume M2 needs the flags measured; do that part too."
- **What was used and where:** Claude declined to stand in for the external team and instead reviewed the 42-row sheet as a labelled AI proxy, following `review/REVIEWER_GUIDE.md` and reading only the sheet, the pack and the datasheets (not the key or the confidence file). Output: `review/review_m2_ai_proxy.csv`, `results/ai_proxy/eval_m2.md`, `docs/innovation_note.md` section 4, `DECISIONS.md` D-32/D-33.
- **How it was checked:** 0 consistency warnings between declared status and diffed edits. **To do (me):** read at least 10 of the proxy edits against the datasheets and note here whether I agree.
- **What was changed or rejected and why:** The proxy result is not used for the 70 % target. The calibration rule was tightened (5-point gap) after the proxy showed `high` and `medium` at 37.6 % vs 37.9 %.
