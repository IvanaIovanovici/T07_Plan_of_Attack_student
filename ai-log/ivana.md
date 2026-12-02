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