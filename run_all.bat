@echo off
setlocal enabledelayedexpansion

echo === M1 T07 Plan of Attack - Full Reproducible Run ===

if not exist results mkdir results
if not exist logs mkdir logs

set PYTHON_CMD=python
if exist .venv\Scripts\python.exe set PYTHON_CMD=.venv\Scripts\python.exe

echo [1/5] Validating 3 hand-labelled reference examples...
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

echo [2/5] Preparing drafted verification plan rows...
if exist tools\llama\llama-cli.exe (
    if exist models\qwen2.5-1.5b-instruct-q4_k_m.gguf (
        echo Local LLM found - running src\drafter.py live...
        %PYTHON_CMD% src\drafter.py --spec data\approved.spec.jsonl --out results\generated.vplan.jsonl --waivers data\waivers.json > logs\drafter_run.log 2>&1
        if errorlevel 1 (
            type logs\drafter_run.log
            exit /b 1
        )
    ) else (
        echo Local model weights not bundled ^(per 50 MB archive limit^) - using included draft snapshot. > logs\drafter_run.log
        copy /Y data\draft_m1.vplan.jsonl results\generated.vplan.jsonl > nul
    )
) else (
    echo Local llama-cli binary not bundled ^(per 50 MB archive limit^) - using included draft snapshot. > logs\drafter_run.log
    copy /Y data\draft_m1.vplan.jsonl results\generated.vplan.jsonl > nul
)
type logs\drafter_run.log

echo [3/5] Validating approved specs and generated verification plan...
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

echo [4/5] Generating traceability matrix ^(results\matrix_m1.csv^) and uncovered report...
%PYTHON_CMD% -c "from traceability.matrix_generator import generate_matrix; from traceability.uncovered_report import generate_uncovered_report; m = generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/matrix_m1.csv'); u = generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'results/uncovered_requirements.csv'); print('Matrix rows:', len(m)); print('Uncovered count:', len(u))" > logs\traceability.log 2>&1
if errorlevel 1 (
    type logs\traceability.log
    exit /b 1
)
type logs\traceability.log

echo [5/5] Running automated test suite ^(pytest^)...
%PYTHON_CMD% -m pytest -v > logs\pytest.log 2>&1
if errorlevel 1 (
    type logs\pytest.log
    exit /b 1
)
type logs\pytest.log

echo === Done! Outputs written to results\ and logs\ ===