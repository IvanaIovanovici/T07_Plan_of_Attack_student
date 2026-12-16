@echo off
setlocal enabledelayedexpansion

echo === M2 T07 Plan of Attack - Full Reproducible Run ===

if not exist results mkdir results
if not exist logs mkdir logs

set PYTHON_CMD=python
if exist .venv\Scripts\python.exe set PYTHON_CMD=.venv\Scripts\python.exe

echo [1/6] Validating 3 hand-labelled reference examples...
%PYTHON_CMD% common\validate.py data\seed\hand_labelled.spec.jsonl --inputs data\inputs > logs\validate_seed.log 2>&1
if errorlevel 1 (
    type logs\validate_seed.log
    exit /b 1
)
%PYTHON_CMD% common\validate.py data\seed\hand_labelled.vplan.jsonl >> logs\validate_seed.log 2>&1
if errorlevel 1 (
    type logs\validate_seed.log
    exit /b 1
)
type logs\validate_seed.log

echo [2/6] Preparing drafted verification plan rows ^(21 in-scope requirements^)...
%PYTHON_CMD% src\run_drafter_or_snapshot.py --spec data\approved.spec.jsonl --out results\generated.vplan.jsonl --confidence-out results\confidence.jsonl --log logs\drafter_run.log --waivers data\waivers.json --prompt-dir prompts --model models\qwen2.5-1.5b-instruct-q4_k_m.gguf --llama-cli tools\llama\llama-cli.exe --model-md docs\MODEL.md --snapshot-vplan data\draft_m2.vplan.jsonl --snapshot-confidence data\confidence_m2.jsonl
if errorlevel 1 (
    type logs\drafter_run.log
    exit /b 1
)

echo [3/6] Validating approved specs ^(21^) and generated verification plan ^(21^)...
%PYTHON_CMD% common\validate.py data\approved.spec.jsonl --inputs data\inputs > logs\validate_generated.log 2>&1
if errorlevel 1 (
    type logs\validate_generated.log
    exit /b 1
)
%PYTHON_CMD% common\validate.py results\generated.vplan.jsonl >> logs\validate_generated.log 2>&1
if errorlevel 1 (
    type logs\validate_generated.log
    exit /b 1
)
type logs\validate_generated.log

echo [4/6] Generating traceability matrix ^(results\matrix_m2.csv^) and uncovered report ^(results\uncovered.csv^)...
%PYTHON_CMD% -c "from traceability.matrix_generator import generate_matrix; from traceability.uncovered_report import generate_uncovered_report; m = generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/matrix_m2.csv'); u = generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/uncovered.csv'); print('Matrix rows:', len(m)); print('Covered count:', sum(d['status'] == 'COVERED' for d in m.values())); print('Waived count:', sum(d['status'] == 'WAIVED' for d in m.values())); print('Uncovered count:', len(u))" > logs\traceability.log 2>&1
if errorlevel 1 (
    type logs\traceability.log
    exit /b 1
)
type logs\traceability.log

echo [5/6] Evaluating baseline v1 vs drafter v2 ^(results\eval_m2.csv, results\eval_m2.md^)...
%PYTHON_CMD% src\eval_review.py --log logs\eval_m2.log
if errorlevel 1 (
    type logs\eval_m2.log
    exit /b 1
)
type logs\eval_m2.log

echo [6/6] Running automated test suite ^(pytest^)...
%PYTHON_CMD% -m pytest -v > logs\pytest.log 2>&1
if errorlevel 1 (
    type logs\pytest.log
    exit /b 1
)
type logs\pytest.log

echo === Done! Outputs written to results\ and logs\ ===
