# Reviewer guide - M2 blind review, Topic 7 (Plan of Attack)

Thank you for reviewing. You will judge **42 draft verification-plan rows**, each
written for one requirement of two small IPs (TMR-Lite timer, SKB-Stream skid
buffer). Judge every row as if it were going into a real testplan.

## What you get

| File | What it is |
|---|---|
| `m2_pilot_sheet.csv` + `m2_pilot_pack.md` | 6 calibration rows. Review these first; we discuss them together. Not counted. |
| `m2_review_sheet.csv` + `m2_review_pack.md` | The 42 measured rows. |
| `inputs/tmr_datasheet.pdf`, `inputs/skb_datasheet.pdf` | The specifications, if you need more context than the quoted sentence. |

The `.md` packs are for reading; you only edit the `.csv` sheets.

## How to review one row

Each row has the spec sentence (`spec_text`) and 8 fields:

| Field | Should say |
|---|---|
| requirement | the requirement, restated correctly and testably |
| fault_model | which bug this row is meant to catch |
| coverage_item | coverpoint / bin / cover property proving the scenario happened |
| stimulus | knob or sequence that drives the scenario |
| observation | signal, transaction or register where the effect is seen |
| check | scoreboard compare or assertion that fails on the bug |
| signoff | condition for closing the row |
| waiver | empty, or a reason why the row cannot be fully verified |

1. Read `spec_text`, then each field.
2. If a field is wrong, vague, or not usable, **rewrite it in place** in its
   `<field>_text` cell so that it becomes acceptable. If it is fine, leave the
   cell exactly as it is. Do not add comments inside the cells.
3. Fill `reviewer` with your name and choose one `row_status`:

| row_status | Use it when |
|---|---|
| `accepted` | You changed nothing. |
| `minor_edit` | You only reworded, fixed names/typos, or made a field more precise **without changing its meaning**, and you did **not** touch `fault_model`, `check` or `signoff`. |
| `major_edit` | You changed the meaning of any field, or changed `fault_model`, `check` or `signoff` at all. |
| `rejected` | The row is wrong or useless for its requirement and should be rewritten from scratch. Leave the cells unchanged. |

4. Optional: one sentence in `notes` for a major edit or a rejection.

## Rules

- Work alone; do not discuss rows with the authoring team until you return the sheet.
- Do not open the authoring team's repository or any other file than the ones
  listed above: it contains information that would bias the review.
- Several rows may target the same requirement. Judge each row on its own.
- Rough time budget: 2-3 minutes per row (about 2 hours in total).
- Save as CSV (UTF-8) and return it as `review_m2.csv`. Do not reorder or delete rows.

## Pilot

Review `m2_pilot_sheet.csv` first and send it back. We go through those 6 rows
together for 15 minutes to agree on `minor_edit` vs `major_edit`. After the
pilot, keep applying the rules the same way to the 42 measured rows.
