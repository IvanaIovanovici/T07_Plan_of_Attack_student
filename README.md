# M1 - Topic 7: Plan of Attack (plan_of_attack)

- **Repository:** https://github.com/IvanaIovanovici/T07_Plan_of_Attack_student
- **Members:** Ivana Iovanovici (Member A), Jurchiță Tiberius-Cristian (Member B)
- **Archive:** `M1_T07_plan_of_attack.zip`

Automated verification-plan drafting and requirements traceability for **TMR-Lite v1.0** and **SKB-Stream v1.0**.

## 1. Environment & Tool Versions

- **Python:** `3.12.10`
- **Python packages:** pinned in `requirements.txt` (`pytest`, `jsonschema`, `pypdf`, etc.)
- **Local LLM runtime (not bundled in archive due to 50 MB limit):** `llama.cpp` build `b12845` (`tools/llama/llama-cli.exe` on Windows or `tools/llama/llama-cli` on Linux/macOS)
- **Local LLM model weights (not bundled):** `qwen2.5-1.5b-instruct-q4_k_m.gguf` (`Qwen 2.5 1.5B Instruct`, Q4_K_M quantization), placed at `models/qwen2.5-1.5b-instruct-q4_k_m.gguf`

## 2. Installation (One Command per Step)

1. Create a virtual environment:

    python -m venv .venv

2. Activate the virtual environment (Windows PowerShell; on Linux/macOS use `source .venv/bin/activate`):

    .\.venv\Scripts\Activate.ps1

3. Install Python dependencies:

    pip install -r requirements.txt

## 3. Run Everything (Reproduces `results/` and `logs/`)

Windows:

    .\run_all.bat

Linux / macOS:

    ./run_all.sh

Note on offline archive runs: if `tools/llama/llama-cli(.exe)` and `models/qwen2.5-1.5b-instruct-q4_k_m.gguf` are present locally, `run_all` runs `src/drafter.py` live to regenerate `results/generated.vplan.jsonl`. When running from the self-contained M1 zip (which excludes model weights and binaries per the 50 MB limit), `run_all` uses the included draft snapshot (`data/draft_m1.vplan.jsonl`), validates all schemas and datasheet quotes offline, regenerates `results/matrix_m1.csv` and `results/uncovered_requirements.csv`, runs all 38 tests, and writes all logs to `logs/`.

## 4. Individual Commands

Validate the 3 hand-labelled examples:

    python common/validate.py data/seed/hand_labelled.spec.jsonl --inputs data/inputs
    python common/validate.py data/seed/hand_labelled.vplan.jsonl

Run the LLM drafter live (requires local `llama.cpp` + model file):

    python src/drafter.py --spec data/approved.spec.jsonl --out results/generated.vplan.jsonl --waivers data/waivers.json

Validate the drafted verification plan:

    python common/validate.py results/generated.vplan.jsonl

Generate the traceability matrix (`results/matrix_m1.csv`) and uncovered report:

    python -c "from traceability.matrix_generator import generate_matrix; from traceability.uncovered_report import generate_uncovered_report; generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/matrix_m1.csv'); generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/uncovered_requirements.csv')"

Run all automated unit & integration tests (38 tests):

    python -m pytest -v