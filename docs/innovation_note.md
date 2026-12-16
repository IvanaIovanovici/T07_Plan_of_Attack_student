# Innovation note (M2 draft) - Topic 7: Plan of Attack

Author: Căpățînă Alexandru-Eugen (Member C). Numbers below are produced by
`src/eval_review.py` (`results/eval_m2.csv`, `results/eval_m2.md`); re-run
`run_all` to regenerate them.

## 1. Idea and baseline

**Innovation:** a reviewer assistant. Drafter v2 writes one verification-plan
row per approved requirement with per-IP prompt templates, a semantic check with
deterministic retry, and a **confidence flag (`high` / `medium` / `low`) for each
of the 7 free-text fields**, stored in `results/confidence.jsonl`. The question
we test is whether the flags tell a reviewer which fields will need editing, and
from that, which fields can be drafted by the model and which should stay
human-written.

**Baseline:** drafter v1 (`prompts/drafter_v1.txt`, single TMR one-shot example,
no semantic retry, no flags). Same model (Qwen 2.5 1.5B Instruct Q4_K_M, llama.cpp
b12845), same 21 requirements (13 TMR-Lite + 8 SKB-Stream), same decoding
(`--temp 0 --seed 42`).

## 2. First measured comparison (automatic, no human input)

| metric | v1 baseline | v2 drafter |
|---|---|---|
| schema-valid rows | 21/21 | 21/21 |
| rows with semantic violations | 8/21 | 0/21 |
| rows with cross-IP leakage | 8/21 (24 terms) | 0/21 (0 terms) |
| duplicated field texts within a row | 0 | 0 |
| mean words per field | 11.6 | 9.9 |
| word-F1 vs 3 hand-labelled gold rows | 0.27 | 0.21 |
| seconds per row, CPU only (8 GB laptop) | 18.9 | 27.1 |
| requirements covered or waived | - | 21/21 (15 covered, 6 waived) |

What this shows so far:

- **v2 removes the leakage that motivated the project.** Every SKB row of v1
  contained TMR or AXI-Lite terms; v2 has none. Schema validity was already 100 %
  for both, so the schema check alone could not see this problem.
- **The price is time:** +43 % per row (per-IP prompts are longer and 4 rows
  needed a retry). All timings are CPU-only; no GPU was used.
- **Lexical similarity to the gold rows does not improve** (0.27 → 0.21). This
  proxy is weak: only 3 SKB requirements have gold rows, and word-F1 rewards
  longer text (v1 fields are ~17 % longer). It says nothing about correctness, which
  is why the human review below is the main measurement.
- **Coverage target met:** 100 % of the 21 approved requirements are covered or
  waived with a reason.

## 3. Confidence flags: what is measured next

Flag distribution over 147 fields: 92 `high`, 39 `medium`, 16 `low`. The flags
come from a deterministic heuristic (`score_row_confidence()` in
`src/drafter.py`): text length, overlap with spec keywords and IP vocabulary,
retries, waiver wording. They measure grounding, not correctness. Two rows seen
while preparing the review illustrate the limit (to be confirmed by the
reviewer, not counted as results):

- TMR-VP-01: `requirement` says the counter starts from "the value specified by
  CTRL.EN"; the spec says LOAD.VALUE. Flag: `high`.
- TMR-VP-02: `fault_model` describes the opposite of the spec ("should not
  decrement when PRESCALE_EN is 0"). Flag: `high`.

**Protocol (fixed before the review is returned):**

1. One reviewer from another team reviews 42 rows (21 v1 + 21 v2), shuffled with
   anonymous ids, with no flags, versions or row ids visible
   (`review/m2_review_sheet.csv`, `review/REVIEWER_GUIDE.md`). A 6-row pilot
   (3 gold + 3 M1 rows, not counted) aligns `minor_edit` vs `major_edit` first.
2. The reviewer edits fields in place; an edit is detected by diffing against the
   original row (case, whitespace and punctuation ignored), never self-reported.
3. Metrics, computed by `src/eval_review.py`:
   - acceptance = (accepted + minor_edit) / rows, per version; target ≥ 70 % for v2;
   - edit rate per field, per version;
   - for v2 flags: edit rate per flag level (calibration: low > medium > high),
     precision and recall of `low` and of `low + medium`, AUROC with a 95 %
     bootstrap CI, and edit rate per heuristic rule;
   - optional second reviewer on the same sheet: Cohen's kappa on row status.
4. **Decision rule per field:** *auto* if edited in < 15 % of rows; *assisted*
   (model drafts, reviewer checks only `low`/`medium` fields) if the flag reaches
   AUROC ≥ 0.70 with CI lower bound > 0.5; otherwise *human-written*. A field
   whose flag is ≥ 90 % one level is *human-written* if edited often, since the
   flag cannot point anywhere.

## 4. Interim measurement: AI-proxy review (not the success metric)

While the external review is pending, the same 42-row sheet was reviewed by an
AI assistant (Claude) following `review/REVIEWER_GUIDE.md`
(`review/review_m2_ai_proxy.csv`; results in `results/ai_proxy/eval_m2.md`,
generated with `--review-label`). **This is not an independent human review**
and does not count for the 70 % target. It is also only partly blind: the
assistant wrote the evaluation scripts and had seen the flags of three rows and
the two examples in section 3. It applied the guide strictly.

| | v1 baseline | v2 drafter |
|---|---|---|
| accepted + minor_edit | 0/21 | 0/21 |
| rejected | 5/21 | 3/21 |
| `signoff` edited | 100 % | 6 % |
| `observation` edited | 62 % | 39 % |
| `stimulus` edited | 62 % | 89 % |
| `fault_model` edited | 25 % | 39 % |
| `check` edited | 69 % | 72 % |

Flag evaluation on v2 (126 fields, rejected rows excluded):

| flag | fields | edited |
|---|---|---|
| high | 85 | 38 % |
| medium | 29 | 38 % |
| low | 12 | 58 % |

Pooled AUROC 0.54 (95 % CI 0.45-0.62); `low` precision 58 %, recall 14 %.

Reading of the proxy result (to be confirmed or refuted by the human review):

- **v2 fixes what it targeted:** v1 copied the example's mutant list ("kills M1,
  H3") into every signoff and AXI-Lite signals into SKB observations; v2 does not.
- **v2 is weaker elsewhere:** 7 of 8 SKB stimuli are a generic placeholder ("s_valid/s_data/s_last,
  m_ready backpressure, rst_n ...") and three TMR fault models describe the
  opposite of the bug. Under a strict reading neither version is close to 70 %.
- **The heuristic flags barely beat chance.** `high` and `medium` fields are
  edited equally often; only the rule `no_ip_or_spec_signal_reference` (4/4 edited)
  and `required_retry` (2/3) carry signal, while `waived_row_signoff_needs_waiver_check`
  flagged 4 fields of which none needed an edit. The flags check vocabulary
  overlap, while most edits fixed meaning (wrong signal, inverted fault model).
- If the human review confirms this, the decision rule keeps only `requirement`
  and `signoff` as model-drafted and the next step is a model-internal confidence
  signal (token log-probabilities) instead of the vocabulary heuristic.

## 5. Results of the blind review

*Pending: filled from `results/eval_m2.md` (Part B) when `review/review_m2.csv`
is returned.* Expected content: acceptance table v1 vs v2, edit rate per field,
calibration table, per-field decisions.

## 6. Threats to validity

- **Small sample:** 21 rows per version, 147 flagged fields; per-field AUROC
  rests on ~20 values and its CI is wide. Pooled numbers are the main result.
- **One reviewer:** judgement differs between people; mitigated by the pilot, the
  diff-based edit detection and the optional second reviewer (kappa).
- **Paired rows:** the reviewer sees two rows for each requirement and may compare
  them; order is random and versions are hidden, so comparisons cannot favour
  one version systematically.
- **AI-proxy review:** an AI judging AI output, one reviewer, strict reading,
  partly unblinded (section 4). Used only to test the pipeline end to end and to
  form hypotheses for the human review.
- **Heuristic flags:** a negative result says the heuristic is not useful; it
  does not show that model-internal confidence (e.g. token log-probabilities)
  would fail too. That is the next step if the heuristic does not predict edits.
