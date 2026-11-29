# AI-Use Log — Ivana Iovanovici (Student A)

> Tool used: Gemini (planning, debugging, drafting templates and boilerplate code).  
> Local inference model for the project itself: Qwen 2.5 1.5B Instruct (`Q4_K_M`) via `llama.cpp`.

---

## Entry 1 — 2026-11-29 | Environment Setup & Local Model Selection
- **Goal:** Configure a local-only Python + `llama.cpp` workflow suitable for an 8 GB RAM Windows laptop and verify the course validator.
- **What I asked AI:** Guidance on selecting a quantized local model under RAM limits, setting up Python `.venv`, `.gitignore` rules (excluding `models/`, `tools/`, `.venv/`), and GitHub branching.
- **Verification & decisions:**
  - Downloaded `llama.cpp` (`b12845`) and `qwen2.5-1.5b-instruct-q4_k_m.gguf`.
  - Ran a direct CLI test (`"Say hello in JSON format"`) and verified ~13.9 tokens/s generation speed locally.
  - Created a private GitHub repository, added team member (Tiberius) as collaborator, and created dedicated branch `ivana_branch`.
  - Confirmed `.gitignore` excluded large binaries/models before the initial commit (only 14 project files tracked).

## Entry 2 — 2026-11-29 | Team Interface Contract & Role Split
- **Goal:** Split M1 deliverables cleanly between Student A (LLM drafter & prompts) and Student B (requirements, `DECISIONS.md`, `jsonl_reader`, traceability & `pytest`).
- **What I asked AI:** How to align file names, waivers, and review metadata without breaking `common/schema/vplan_row.schema.json` or `spec_sentence.schema.json`.
- **Verification & decisions:**
  - Inspected `vplan_row.schema.json`, `spec_sentence.schema.json`, and `source.schema.json` directly.
  - Agreed with Student B on `outputs/approved.spec.jsonl` (input) and `outputs/generated.vplan.jsonl` (output), keeping `status` and `edited_fields` in a separate review file so the generated plan stays schema-valid.
  - Agreed on an optional `outputs/waivers.json` lookup so waiver reasons are injected cleanly into the `waiver` field of `vplan_row`.

## Entry 3 — 2026-11-29 | Prompt v1 & Drafter v1 (`prompts/drafter_v1.txt`, `src/drafter.py`)
- **Goal:** Build the first working drafter script on 1 input requirement that passes `common/validate.py`.
- **What I asked AI:** Draft an initial one-shot prompt using `inputs/vplan_template.md` and `seed/one_example.vplan.jsonl`, plus a Python wrapper around `llama-cli.exe` with deterministic settings (`--temp 0 --seed 42`).
- **Bug encountered & how I fixed it:**
  - First run failed with `Error: Failed to initialize samplers: Unexpected empty grammar stack after accepting piece: <|im_start|> (151644)` caused by `--json-schema-file` conflicting with Qwen's chat template tokens in this `llama-cli.exe` build.
  - Removed `--json-schema-file` from the CLI invocation and kept strict JSON extraction + key normalization in Python (`extract_last_json_object` and `normalize_row`).
- **Verification & critical inspection:**
  - Re-ran `python src\drafter.py --limit 1` on a sample `SKB-FUN-01` requirement.
  - Verified with `python common\validate.py outputs\generated.vplan.jsonl` → `1 records, 0 invalid`.
  - **Manual quality check:** Although structurally valid, I noticed the 1.5B model copied TMR-specific terms from the one-shot example (`"AXI-Lite S channel sdata"` in `observation` and `"kills M1, H3"` in `signoff`). This real failure mode directly motivates our confidence-flag innovation and prompt improvements for M2.

## Entry 4 — 2026-11-29 | M1 Innovation Plan (`docs/innovation_plan.md`)
- **Goal:** Document the innovation idea, baseline, metrics, and evaluation protocol for M1.
- **What I asked AI:** Structure the plan around our agreed `edited_fields` review format and our M1 experimental observation.
- **Verification & decisions:** Reviewed all 4 sections against the M1 checklist (idea, baseline, metrics, measurement protocol) and ensured sidecar file design (`outputs/confidence.jsonl`) does not break the course JSON schema.