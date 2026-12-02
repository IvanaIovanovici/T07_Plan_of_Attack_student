#!/usr/bin/env bash
set -euo pipefail

echo "=== M1 T07 Plan of Attack - Full Reproducible Run ==="
mkdir -p results logs

PYTHON_CMD="python3"
if [ -x ".venv/bin/python" ]; then
  PYTHON_CMD=".venv/bin/python"
elif ! command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD="python"
fi

echo "[1/5] Validating 3 hand-labelled reference examples..."
"$PYTHON_CMD" common/validate.py data/seed/hand_labelled.spec.jsonl --inputs data/inputs > logs/validate_seed.log 2>&1
"$PYTHON_CMD" common/validate.py data/seed/hand_labelled.vplan.jsonl >> logs/validate_seed.log 2>&1
cat logs/validate_seed.log

echo "[2/5] Preparing drafted verification plan rows..."
if [ -x "tools/llama/llama-cli" ] && [ -f "models/qwen2.5-1.5b-instruct-q4_k_m.gguf" ]; then
  "$PYTHON_CMD" src/drafter.py --spec data/approved.spec.jsonl --out results/generated.vplan.jsonl --waivers data/waivers.json --llama-cli tools/llama/llama-cli > logs/drafter_run.log 2>&1
else
  echo "Local model/binary not bundled (per 50 MB archive limit) - using included draft snapshot." > logs/drafter_run.log
  cp data/draft_m1.vplan.jsonl results/generated.vplan.jsonl
fi
cat logs/drafter_run.log

echo "[3/5] Validating approved specs and generated verification plan..."
"$PYTHON_CMD" common/validate.py data/approved.spec.jsonl --inputs data/inputs > logs/validate_generated.log 2>&1
"$PYTHON_CMD" common/validate.py results/generated.vplan.jsonl >> logs/validate_generated.log 2>&1
cat logs/validate_generated.log

echo "[4/5] Generating traceability matrix (results/matrix_m1.csv) and uncovered report..."
"$PYTHON_CMD" -c "from traceability.matrix_generator import generate_matrix; from traceability.uncovered_report import generate_uncovered_report; m = generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/matrix_m1.csv'); u = generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/uncovered_requirements.csv'); print('Matrix rows:', len(m)); print('Uncovered count:', len(u))" > logs/traceability.log 2>&1
cat logs/traceability.log

echo "[5/5] Running automated test suite (pytest)..."
"$PYTHON_CMD" -m pytest -v > logs/pytest.log 2>&1
cat logs/pytest.log

echo "=== Done! Outputs written to results/ and logs/ ==="