
# M2 - Topic 7: Plan of Attack (plan_of_attack)

- **Repository:** https://github.com/IvanaIovanovici/T07_Plan_of_Attack_student
- **Members:** Ivana Iovanovici (Member A), Jurchiță Tiberius-Cristian (Member B), Căpățînă Alexandru-Eugen (Member C)
- **Archive:** `M2_T07_plan_of_attack.zip`

Automated verification-plan drafting and requirements traceability for **TMR-Lite v1.0** and **SKB-Stream v1.0**.

## 1. Environment & Tool Versions

- **Python:** `3.12.10`
- **Python packages:** pinned in `requirements.txt` (`pytest`, `jsonschema`, `pypdf`, etc.)
- **Local LLM runtime (not bundled):** `llama.cpp` build `b12845` (`tools/llama/llama-cli.exe` on Windows or `tools/llama/llama-cli` on Linux/macOS).
- **Local LLM model weights (not bundled):** `qwen2.5-1.5b-instruct-q4_k_m.gguf` (`Qwen 2.5 1.5B Instruct`, Q4_K_M quantization), placed at `models/qwen2.5-1.5b-instruct-q4_k_m.gguf`.
- **Model documentation:** `docs/MODEL.md`.

## 2. Installation (One Command per Step)

1. Create a virtual environment:

        python -m venv .venv

2. Activate the virtual environment on Windows PowerShell:

        .\.venv\Scripts\Activate.ps1

   Or on Linux/macOS:

        source .venv/bin/activate

3. Install Python dependencies:

        pip install -r requirements.txt

For offline execution, the required Python dependencies must already be available locally.

## 3. Run Everything

Windows:

    .\run_all.bat

Linux/macOS:

    bash run_all.sh

The M2 execution pipeline performs the following steps:

1. Validates the reference examples.
2. Generates verification-plan rows and confidence flags or uses the bundled snapshots.
3. Validates all approved requirements and generated verification-plan rows.
4. Generates the traceability matrix and uncovered requirements report.
5. Runs the automated test suite.

### Offline execution

Model weights and runtime binaries are not included in the submission archive due to the size limit.

When the required local model or runtime is unavailable or does not meet the configured checks, the execution uses the bundled snapshots:

- `data/draft_m2.vplan.jsonl`
- `data/confidence_m2.jsonl`

The model execution status is recorded in `logs/drafter_run.log`.

## 4. Individual Commands

Validate the reference examples:

    python common/validate.py data/seed/hand_labelled.spec.jsonl --inputs data/inputs
    python common/validate.py data/seed/hand_labelled.vplan.jsonl

Validate the approved requirements:

    python common/validate.py data/approved.spec.jsonl --inputs data/inputs

Validate the generated verification plan:

    python common/validate.py results/generated.vplan.jsonl

Generate the traceability matrix:

    python -c "from traceability.matrix_generator import generate_matrix; generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/matrix_m2.csv')"

Generate the uncovered requirements report:

    python -c "from traceability.uncovered_report import generate_uncovered_report; generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/uncovered.csv')"

Run all automated tests:

    python -m pytest -v

Run traceability matrix tests:

    python -m pytest tests/test_matrix_generator.py -v

Run uncovered report tests:

    python -m pytest tests/test_uncovered_report.py -v

Run traceability fault injection tests:

    python -m pytest tests/test_faults_traceability.py -v

Run integration tests:

    python -m pytest tests/test_integration.py -v

## 5. Traceability Matrix

Each approved requirement receives one of the following statuses:

| Status | Description |
| --- | --- |
| COVERED | At least one associated verification-plan row and no approved waiver |
| WAIVED | An approved waiver with a valid justification |
| UNCOVERED | No associated verification-plan row and no approved waiver |

Approved waivers take priority over verification-plan row associations.

The matrix generator rejects unknown requirement references, invalid waiver reasons and inconsistencies between approved waivers and generated verification-plan rows.
The matrix generator also rejects duplicate verification-plan row IDs.

## 6. Generated Outputs

| File | Description |
| --- | --- |
| `results/generated.vplan.jsonl` | Generated verification-plan rows |
| `results/confidence.jsonl` | Field-level confidence flags |
| `results/matrix_m2.csv` | Requirements traceability matrix |
| `results/uncovered.csv` | Uncovered requirements report |
| `logs/validate_seed.log` | Reference example validation |
| `logs/drafter_run.log` | Model execution or snapshot status |
| `logs/validate_generated.log` | Approved requirements and verification-plan validation |
| `logs/traceability.log` | Traceability execution and coverage counts |
| `logs/pytest.log` | Automated test results |

## 7. Current Test Results

The latest verified full Windows execution produced:

- 21 approved requirements.
- 21 traceability matrix entries.
- 15 COVERED requirements.
- 6 WAIVED requirements.
- 0 UNCOVERED requirements.
- 69 passed automated tests.

Evidence: `logs/traceability.log`, `logs/pytest.log` and `results/matrix_m2.csv`.

COVERED indicates structural traceability, not successful hardware verification or human approval.

## 8. Documentation

- `docs/M1.md` - Milestone 1 documentation.
- `docs/M2.md` - Milestone 2 documentation.
- `docs/MODEL.md` - Local model documentation.
- `docs/innovation_plan.md` - Innovation plan.
- `DECISIONS.md` - Technical decisions and supporting evidence.
- `ai-log/` - Individual AI-use logs.

## 9. Known Limitations

- Full Linux/macOS execution has not yet been verified.
- Fresh-unzip offline execution remains to be verified.
- Blind review and comparative evaluation are pending.
