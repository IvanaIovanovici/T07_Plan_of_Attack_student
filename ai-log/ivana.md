# AI-Use Log — Ivana Iovanovici (Member A)

- **AI Assistant used:** Google Gemini (web interface, 2026) — planning, debugging, code scaffolding, test design, and documentation drafting.
- **Local LLM used as part of the system under build:** Qwen 2.5 1.5B Instruct (`qwen2.5-1.5b-instruct-q4_k_m.gguf`) via `llama.cpp` (`b12845`), deterministic decoding (`--temp 0 --seed 42`).

---

## Entry 1 — 2026-11-29 | Environment Setup & Local Model Selection
- **Tool:** Google Gemini (2026)
- **Prompt (summary / full intent):** "Help me configure a local-only Python and llama.cpp setup on an 8 GB RAM Windows laptop for Project 7 (Plan of Attack), choose a quantized local model, set up .gitignore so models and binaries are not committed, and check Git branching."
- **What was used and where:** `.gitignore` exclusions (`models/`, `tools/`, `.venv/`), virtual environment commands, and deterministic `llama-cli.exe` flags (`--temp 0 --seed 42`) documented in `DECISIONS.md` (`D-17`) and `README.md`.
- **How it was checked:** Downloaded `llama.cpp` (`b12845`) and `qwen2.5-1.5b-instruct-q4_k_m.gguf`, ran a local smoke test (`~13.9 tok/s`), and verified `git status` tracked only 14 small project files before pushing.
- **What was changed or rejected and why:** Rejected larger 4B/7B models suggested as alternatives due to the 8 GB RAM constraint on my laptop.

## Entry 2 — 2026-11-29 | Team Interface Contract & Role Split
- **Tool:** Google Gemini (2026)
- **Prompt:** "How should Student A (drafter) and Student B (requirements, DECISIONS.md, traceability) align file names, waivers, and review metadata without breaking common/schema/vplan_row.schema.json or spec_sentence.schema.json?"
- **What was used and where:** Interface conventions (`approved.spec.jsonl`, `generated.vplan.jsonl`, `waivers.json`) and sidecar design for review/confidence metadata (`DECISIONS.md` `D-19`).
- **How it was checked:** Directly inspected `common/schema/vplan_row.schema.json`, `spec_sentence.schema.json`, and `source.schema.json` and confirmed the contract with Tiberius.
- **What was changed or rejected and why:** Rejected placing `status`, `edited_fields`, or confidence flags inside `vplan_row` JSONL records because the schema enforces `additionalProperties: false`.

## Entry 3 — 2026-11-29 | Prompt v1 & Drafter v1 (`prompts/drafter_v1.txt`, `src/drafter.py`)
- **Tool:** Google Gemini (2026)
- **Prompt:** "Draft a one-shot prompt using inputs/vplan_template.md and seed/one_example.vplan.jsonl, plus a Python script src/drafter.py that calls llama-cli.exe locally and produces schema-valid JSONL rows."
- **What was used and where:** Initial versions of `prompts/drafter_v1.txt` and `src/drafter.py`.
- **How it was checked:** Ran `python src/drafter.py --limit 1` and validated output with `python common/validate.py`.
- **What was changed or rejected and why:**
  - The initial AI-suggested `--json-schema-file` flag crashed `llama-cli.exe` with `Unexpected empty grammar stack after accepting piece: <|im_start|> (151644)`. I rejected `--json-schema-file` and kept strict JSON extraction (`extract_last_json_object`) + key normalization (`normalize_row`) in Python (`DECISIONS.md` `D-18`).
  - Manual inspection of the first output revealed semantic leakage from the TMR one-shot example (`"AXI-Lite"`, `"kills M1, H3"`) into an `SKB` row, even though `validate.py` passed (`0 invalid`). I logged this as a known limitation motivating our M2 innovation.

## Entry 4 — 2026-11-29 | Innovation Plan (`docs/innovation_plan.md`)
- **Tool:** Google Gemini (2026)
- **Prompt:** "Help me structure docs/innovation_plan.md around field-level confidence flags stored in a sidecar file, baseline comparison, and blind human review using edited_fields."
- **What was used and where:** Structure and metric definitions in `docs/innovation_plan.md` (summarized in `docs/M1.md` Section 4).
- **How it was checked:** Verified all 4 required parts (idea, baseline, metrics, measurement protocol) against the M1 guidelines and confirmed compatibility with `additionalProperties: false`.
- **What was changed or rejected and why:** Grounded the motivation in the actual M1 leakage bug we observed rather than generic examples.

## Entry 5 — 2026-12-02 | Integration, Unit Tests, `run_all` Scripts & Submission Packaging
- **Tool:** Google Gemini (2026)
- **Prompt:** "Help me resolve pytest ModuleNotFoundError after merging branches, write offline unit tests for src/drafter.py, create review/review_sheet_template.csv (Member C task), build reproducible run_all.bat/run_all.sh scripts, and draft README.md and docs/M1.md matching the official M1 submission template."
- **What was used and where:** `pytest.ini`, `tests/test_drafter.py`, `review/review_sheet_template.csv`, `run_all.bat`, `run_all.sh`, `README.md`, and `docs/M1.md`.
- **How it was checked:**
  - Ran `.\run_all.bat` end-to-end on the integrated `main` branch.
  - Verified `logs/validate_seed.log` (`3 records, 0 invalid` x2), `logs/validate_generated.log` (`3 records, 0 invalid` x2), `logs/traceability.log` (`Matrix rows: 3`, `Uncovered count: 0`), `results/matrix_m1.csv`, and `logs/pytest.log` (`38 passed`).
  - Tested the packaged archive `M1_T07_plan_of_attack.zip` from a fresh unzip without bundled model weights.
- **What was changed or rejected and why:**
  - Rejected moving `traceability/` or `seed/` out of their current locations because Member B's integration tests import from `traceability` and read `seed/hand_labelled.*.jsonl`; instead, kept them intact and mirrored all inputs into `data/` so both existing tests and the self-contained archive layout work cleanly.
  - Added an automatic fallback in `run_all.bat`/`run_all.sh` so that fresh unzips without the ~1 GB model file still run offline without error while validating the included draft snapshot.
---

# Milestone 2 (M2) ? Full 21-Requirement Pipeline, Quality Gates & Reproducibility

*Note on prompt logging: Each entry below records the specific engineering question addressed with Google Gemini during M2 development, alongside independent local checks and rejected suggestions. The exact verbatim prompts sent to the local drafting LLM (`qwen2.5-1.5b-instruct-q4_k_m.gguf`) are version-controlled in `prompts/drafter_v1.txt`, `prompts/drafter_v2_tmr.txt`, and `prompts/drafter_v2_skb.txt`.*

---

## Entry 6 ? 2026-12-12 | Model Provenance & Verification Metadata (`docs/MODEL.md`)
- **Tool:** Google Gemini (2026)
- **Prompt:** "How should `docs/MODEL.md` be structured in strict `Field: value` format so that another machine can verify the exact weights (`qwen2.5-1.5b-instruct-q4_k_m.gguf`) and rebuild or fetch the `llama.cpp` runtime without bundling binaries in the repo?"
- **What was used and where:** Standardized 9-field template (`Model`, `Source URL`, `File`, `Size`, `SHA-256`, `Licence`, `Runtime`, `Obtain or build`, `Trained: no`) written to `docs/MODEL.md`.
- **How it was checked:**
  - Computed the real file size (`1117320736` bytes / `1065.56 MB`) and SHA-256 digest (`6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`) locally on `models/qwen2.5-1.5b-instruct-q4_k_m.gguf`.
  - Queried `tools/llama/llama-cli.exe --version` locally to record the exact build (`1.1.0-dev`, build `12845`, commit `b80ec40d0`, Clang `22.1.8` Windows x86_64).
- **What was changed or rejected and why:** Rejected placeholder URLs or generic version strings; populated every field from local measurements so `src/run_drafter_or_snapshot.py` can parse and enforce the exact SHA-256 at runtime.

## Entry 7 ? 2026-12-12 | Expanding `data/approved.spec.jsonl` from 3 to All 21 In-Scope Requirements
- **Tool:** Google Gemini (2026)
- **Prompt:** "Write a deterministic Python script (`src/build_approved_spec.py`) that converts all 21 rows from `scope/in_scope.csv` into `data/approved.spec.jsonl` conforming to `common/schema/spec_sentence.schema.json`, while preserving our 3 existing M1 SKB seed entries unchanged."
- **What was used and where:** `src/build_approved_spec.py` and the generated 21-record `data/approved.spec.jsonl`.
- **How it was checked:**
  - Ran `python src/build_approved_spec.py` and verified 21 records were written (13 TMR + 8 SKB).
  - Ran `python common/validate.py data/approved.spec.jsonl --inputs data/inputs`, confirming **`21 records, 0 invalid`** (including exact PDF quote verification against `tmr_datasheet.pdf` and `skb_datasheet.pdf`).
- **What was changed or rejected and why:** Kept the 3 M1 SKB entries verbatim instead of regenerating them so existing traceability references and seed tests remained 100% backward-compatible.

## Entry 8 ? 2026-12-12 | Eliminating Cross-IP Terminology Leakage (IP-Specific Prompts & Semantic Checker)
- **Tool:** Google Gemini (2026) + local `qwen2.5-1.5b-instruct-q4_k_m.gguf`
- **Prompt:** "In M1, a single prompt with a TMR one-shot example leaked AXI-Lite terms into SKB rows. How should we split the templates into TMR-only and SKB-only prompts and implement a post-generation `semantic_check_row()` filter with automatic corrective retry?"
- **What was used and where:** `prompts/drafter_v2_tmr.txt`, `prompts/drafter_v2_skb.txt`, and `semantic_check_row()` in `src/drafter.py` (`DECISIONS.md` `D-20`).
- **How it was checked:**
  - Tested on `TMR-FUNC-106` first via `--only TMR-FUNC-106`, then ran across all 21 in-scope requirements (`logs/drafter_m2.log`).
  - Confirmed `semantic_check_row()` caught and repaired 12 real cross-IP leaks live during generation (`TMR-VP-09` leaked SKB signals `m_valid`/`s_valid`/`m_data`; `SKB-VP-04` leaked `OKAY`), finishing with **`0/21` semantic violations**.
- **What was changed or rejected and why:**
  - **Rejected concrete one-shot reset examples inside v2 prompts:** On `TMR-FUNC-106`, Qwen 2.5 1.5B copied the reset example fields (`cp_tmr_reset_read`, `assert rst_n low`) into a non-reset counter-expiry row. Replaced concrete examples with `<...>` placeholder skeletons and added a check rejecting any unreplaced `<...>` placeholders.
  - **Refined overly broad SKB forbidden regexes:** Changed generic `load` and `counter` patterns to `LOAD.VALUE`/`LOAD register` and `timer counter`/`counter core` so valid SKB descriptions are not falsely flagged.

## Entry 9 ? 2026-12-12 | Fixing Greedy Decoding Repetition Loops & Dropped JSON Keys on Qwen 2.5 1.5B
- **Tool:** Google Gemini (2026)
- **Prompt:** "At `--temp 0` without repetition penalty, `qwen2.5-1.5b-instruct-q4_k_m.gguf` entered an infinite `CTRL.CTRL = 1` loop on `TMR-FUNC-106` and truncated the JSON before `}`. What decoding parameters and deterministic retry schedule prevent loops without causing the 1.5B model to drop required JSON fields?"
- **What was used and where:** Updated `run_llama()`, `normalize_row()` (`FIELD_ALIASES`), and the 4-attempt deterministic retry loop (seeds 42?45) in `src/drafter.py` (`DECISIONS.md` `D-21`).
- **How it was checked:**
  - Re-ran `src/drafter.py` across all 21 requirements (`logs/drafter_m2.log`) and validated `results/generated.vplan.jsonl` with `common/validate.py` (`21 records, 0 invalid`).
  - Verified all 7 original M1 unit tests in `tests/test_drafter.py` still pass (`7 passed`).
- **What was changed or rejected and why:**
  - **Rejected `--repeat-penalty 1.15` / `1.25`:** While `1.15` stopped the `CTRL.CTRL = 1` loop, `1.25` on retries was too harsh for a 1.5B model and caused it to omit `fault_model` and `check`. Tuned to `--repeat-penalty 1.08 --repeat-last-n 64` (rising mildly to `1.10`?`1.14` on retries), added multi-line prompt formatting, and wrapped log writing in `try/finally` so diagnostic logs are never lost on failure.

## Entry 10 ? 2026-12-12 | Per-Field Confidence Sidecar & Baseline v1 vs. Drafter v2 Evaluation Data
- **Tool:** Google Gemini (2026) + local `qwen2.5-1.5b-instruct-q4_k_m.gguf`
- **Prompt:** "How can we compute transparent, reproducible per-field confidence flags (`high` / `medium` / `low`) stored in a sidecar file (`results/confidence.jsonl`) without breaking `vplan_row.schema.json`, and run an apples-to-apples v1 baseline on all 21 requirements for M2 evaluation?"
- **What was used and where:** `score_row_confidence()` and `--no-semantic-check` baseline mode in `src/drafter.py`, producing `results/confidence.jsonl`, `data/confidence_m2.jsonl`, `data/baseline_v1_m2.vplan.jsonl`, and `logs/baseline_v1_m2.log`.
- **How it was checked:**
  - Audited `results/confidence.jsonl` across all 21 rows (147 scored fields): `high=92`, `medium=39`, `low=16`, confirming realistic spread across `requirement`, `fault_model`, `coverage_item`, `stimulus`, `observation`, `check`, and `signoff`.
  - Ran `semantic_check_row()` offline on both outputs: **Baseline v1** had **`8/21` rows with semantic violations (`24` total ? 100% of SKB rows)** despite passing JSON schema validation (`21 records, 0 invalid`), whereas **Drafter v2** had **`0/21` rows with violations (`0` total)**.
- **What was changed or rejected and why:** Kept confidence scoring strictly heuristic and deterministic (based on spec keyword grounding, IP vocabulary, placeholder/duplicate detection, retry status, and waived-row signoff checks) rather than asking the 1.5B LLM to self-rate, which is poorly calibrated on small models.

## Entry 11 ? 2026-12-12 | Fault-Injection Test Suite & Offline SHA-256 Reproducibility (`run_all`)
- **Tool:** Google Gemini (2026)
- **Prompt:** "What fault-injection tests should we add in `tests/test_faults_drafter.py` to prove our semantic checks, schema constraints, confidence triggers, and model-provenance checks actually catch faults? Also write a wrapper (`src/run_drafter_or_snapshot.py`) so `run_all.bat` and `run_all.sh` verify the model SHA-256 against `docs/MODEL.md` or log `MODEL NOT RUN, snapshot used`."
- **What was used and where:** `tests/test_faults_drafter.py` (13 fault tests), `src/run_drafter_or_snapshot.py`, `run_all.bat`, `run_all.sh`, `data/draft_m2.vplan.jsonl`, and `.gitattributes` (`DECISIONS.md` `D-22`).
- **How it was checked:**
  - Ran the full test suite (`pytest -v`): **`51 passed`** (7 unit tests in `test_drafter.py`, 13 fault tests in `test_faults_drafter.py`, plus 31 Member B traceability tests) and saved output to `logs/pytest.log`.
  - Verified both missing-model and corrupted-SHA-256 fault paths log `MODEL NOT RUN, snapshot used`, fall back to `data/draft_m2.vplan.jsonl`, and still re-run `semantic_check_row()` on the snapshot.
- **What was changed or rejected and why:** Added `.gitattributes` forcing `eol=lf` on `*.sh` scripts after observing Git CRLF warnings on Windows, preventing broken shell execution on Linux/WSL evaluation environments.

## Entry 12 ? 2026-12-12 | Blind Review Handoff Pack & Decision Log Maintenance (`DECISIONS.md`)
- **Tool:** Google Gemini (2026)
- **Prompt:** "Generate a clean blind-review handoff package (`review/blind_review_pack_m2.md` and `review/review_m2_blank.csv`) containing all 21 drafted rows without leaking any confidence flags to the external reviewer, and draft M2 engineering decisions `D-20`?`D-22` for `DECISIONS.md`."
- **What was used and where:** `review/blind_review_pack_m2.md`, `review/review_m2_blank.csv`, and entries `D-20`, `D-21`, `D-22` in `DECISIONS.md`.
- **How it was checked:**
  - Inspected both review files to confirm all 21 rows (`TMR-VP-01`..`13`, `SKB-VP-01`..`08`) and original spec quotes are present while zero confidence flags or internal scores appear.
  - Checked `git status` prior to pushing `ivana-m2` to ensure zero `.gguf` weights, `llama-cli.exe` binaries, or `.venv` files were staged.
- **What was changed or rejected and why:** Fixed a pre-existing Markdown table formatting glitch in `DECISIONS.md` where `D-13` and `D-14` were joined on one line (`||`), preserving all Member B content and UTF-8 diacritics intact.

---

## M2 Artifact Audit Summary (Member A)

| Artifact | AI Assistance Role | Independent Verification Performed |
| --- | --- | --- |
| `docs/MODEL.md` | Formatted 9-field structure | Verified local bytes, SHA-256, and `llama-cli.exe --version` directly |
| `src/build_approved_spec.py` & `data/approved.spec.jsonl` | Script scaffolding | `common/validate.py --inputs data/inputs` (`21 records, 0 invalid`) |
| `prompts/drafter_v2_tmr.txt`, `prompts/drafter_v2_skb.txt` | Drafted IP-isolated skeletons | Live test on `TMR-FUNC-106` caught boilerplate copy -> redesigned to `<...>` skeletons |
| `src/drafter.py` | Semantic checker, retry logic, confidence sidecar | Live 21-req v2 run (`0/21` leaks) + baseline v1 run (`8/21` leaks) + `pytest` |
| `src/run_drafter_or_snapshot.py`, `run_all.bat`, `run_all.sh` | SHA-256 verification & fallback wrapper | Automated fault tests for missing weights and corrupted SHA-256 |
| `tests/test_faults_drafter.py` | 13 fault-injection test cases | `pytest -v` (`51 passed` across full repository) |
| `review/blind_review_pack_m2.md`, `review/review_m2_blank.csv` | Generator script & blind template | Inspected output to confirm 21 rows present and 0 confidence flags leaked |
| `DECISIONS.md` (`D-20`?`D-22`) | Drafted structured table rows | Grounded every row in actual local logs and fixed `D-13`/`D-14` formatting |
