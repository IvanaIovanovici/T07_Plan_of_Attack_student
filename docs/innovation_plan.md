# Innovation Plan — Project 7: Plan of Attack

## 1. Idea: Field-Level Confidence Flags as a Reviewer Assistant
Small local LLMs (such as Qwen 2.5 1.5B running on an 8 GB RAM machine) can reliably produce schema-valid JSON verification-plan rows, but they still make domain-specific mistakes. Even in our M1 first run on an `SKB` stream requirement (`SKB-FUN-01`), the model produced a schema-valid row (`0 invalid`) while leaking details from the TMR one-shot example (`AXI-Lite` in `observation` and `kills M1, H3` in `signoff`).

Our innovation adds a **reviewer assistant** that outputs a **confidence flag (`high`, `medium`, `low`) for each generated field** (`requirement`, `fault_model`, `coverage_item`, `stimulus`, `observation`, `check`, `signoff`). To keep `outputs/generated.vplan.jsonl` strictly compliant with `common/schema/vplan_row.schema.json` (`additionalProperties: false`), confidence flags are stored in a parallel sidecar file (`outputs/confidence.jsonl`) keyed by the same row `id`.

The goal is to predict which fields will require human editing so reviewers can focus their attention on unreliable fields instead of proofreading every field equally.

## 2. Baseline
The baseline is `src/drafter.py` using `prompts/drafter_v1.txt`:
- **Model & runtime:** `qwen2.5-1.5b-instruct-q4_k_m.gguf` executed locally via `llama.cpp` (`llama-cli.exe`) with deterministic decoding (`--temp 0 --seed 42`).
- **Input:** atomic requirements from `outputs/approved.spec.jsonl` (plus optional `outputs/waivers.json` for out-of-scope counter-core requirements).
- **Output:** `outputs/generated.vplan.jsonl` validated by `common/validate.py`, with no confidence annotations or prioritization for the human reviewer.

## 3. Metrics
We will compare the confidence-flagged drafter (v2) against human review outcomes recorded separately (`status`: `accepted` / `edited` / `rejected`, and `edited_fields`: list of modified field names):

1. **Schema validity rate:** percentage of drafted rows passing `common/validate.py` without errors (baseline vs. v2).
2. **Per-field human edit rate:** for each of the 7 free-text fields, the fraction of rows where a reviewer modifies that field.
3. **Low-confidence precision:** out of all fields flagged as `low` (or `low` + `medium`), the percentage that were actually edited by the human reviewer.
4. **Low-confidence recall:** out of all fields listed in `edited_fields`, the percentage that the model successfully flagged as `low` beforehand.
5. **Calibration check (edit rate by confidence bucket):** comparing actual human edit rates across `high`, `medium`, and `low` buckets. A useful flag should show `edit_rate(low) > edit_rate(medium) > edit_rate(high)`.

## 4. How Metrics Will Be Measured
1. **Run both versions** (baseline v1 and confidence-flagged v2) on the full set of 21 in-scope requirements (`13 TMR-Lite` + `8 SKB-Stream`) using identical decoding settings (`--temp 0 --seed 42`).
2. **Blind human review:** both team members review the generated rows and record `status` and `edited_fields` in a separate review file (`outputs/review.jsonl`) *without seeing the confidence flags first*, preventing anchoring bias.
3. **Automated evaluation script:** a Python script joins `outputs/confidence.jsonl` and `outputs/review.jsonl` on row `id` and computes all metrics and per-field summary tables directly from the files (no manual counting).
4. **Decision output:** based on per-field edit rates and flag precision/recall, we will conclude which verification-plan fields are safe to auto-draft locally and which fields should be written directly by verification engineers.