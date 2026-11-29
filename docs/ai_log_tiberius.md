# AI-Use Log

**Student:** Jurchiță Tiberius-Cristian  
**Role:** Student B  
**Milestone:** M1 - Plan and First Run  
**AI Tool:** ChatGPT  
**Model:** GPT-6.2  

---

## AI-001 - Development Environment Setup

**Date:** 29.11.2026  
**Task:** M1.01 - Development Environment Setup

### Prompt

Ajută-mă să configurez mediul local de dezvoltare pentru
proiectul T07 Plan of Attack, conform cerințelor primite.
Identifică versiunea compatibilă de llama.cpp, modelul AI
necesar și bibliotecile Python. Configurația trebuie să fie
compatibilă cu cea utilizată de colega mea și să permită
executarea proiectului local, fără servicii externe.

### AI Contribution

- Selection of a compatible llama.cpp version.
- Selection of the quantized language model.
- Python virtual environment configuration.
- Installation of required dependencies.
- Organization of local project files.

### Verification

- Git version 2.49.0 verified.
- Python 3.12 verified.
- llama.cpp build 12845 verified.
- Qwen2.5-1.5B-Instruct Q4_K_M tested successfully.
- Instructor-provided validator executed successfully.

Validation command:

    python common/validate.py seed/one_example.vplan.jsonl

Result:

    1 records, 0 invalid

### Critical Evaluation

The initial AI recommendation involved GPU acceleration
and a larger language model. The CPU-only configuration
and the 1.5B model were selected instead to maintain
consistency with the teammate's development environment.

---

## AI-002 - Python Environment Troubleshooting

**Date:** 29.11.2026  
**Task:** M1.01 - Development Environment Setup

### Prompt

Analizează eroarea întâmpinată la activarea mediului
virtual Python în PowerShell. Directorul .venv conține
folderul bin în loc de Scripts. Identifică sursa problemei
și propune o soluție care să permită utilizarea versiunii
standard de Python pentru Windows, fără modificarea
configurației MSYS2 existente.

### AI Contribution

The AI identified a conflict between the MSYS2 Python
interpreter and the standard Windows Python interpreter.

It suggested recreating the virtual environment using
the Windows Python launcher.

### Verification

The Python installations were investigated using:

    where.exe python
    py -0p

The virtual environment was recreated using:

    py -3.12 -m venv .venv

The environment was successfully activated and the
required dependencies were installed.

### Critical Evaluation

The system PATH was not modified, and MSYS2 was not
removed because it may be required for other projects.

The standard Windows Python interpreter was selected
only for the current project.

---

## AI-003 - Requirements and Milestone Analysis

**Date:** 29.11.2026  
**Task:** M1.03 - Requirements and Schema Analysis

### Prompt

Analizează cerințele proiectului T07 - Plan of Attack
din documentația furnizată de profesoară.

Identifică responsabilitățile studentului B și distribuie
sarcinile de implementare în funcție de cele trei etape
oficiale: Milestone 1, Milestone 2 și Final.

Separă cerințele obligatorii de recomandările privind
organizarea și implementarea proiectului.

### AI Contribution

- Identification of Student B responsibilities.
- Analysis of milestone requirements.
- Development task organization.
- Identification of dependencies between Student A
  and Student B.

### Verification

The proposed development tasks were compared with
the instructor-provided project documentation.

The main responsibilities of Student B are:

- Traceability matrix generator.
- Uncovered requirement report.

The official project stages are:

- Milestone 1 - Plan and First Run.
- Milestone 2 - Measured Results.
- Final - Hand-in and Defense.

### Critical Evaluation

The initial AI response referred to the final delivery
as Milestone 3. This was corrected according to the
official project documentation.

The suggested development tasks were treated as a
planning recommendation rather than additional
instructor requirements.

---

## AI-004 - JSONL Reader Implementation

**Date:** 29.11.2026  
**Task:** M1.04 - JSONL Reader

### Prompt

Implementează o funcție Python reutilizabilă pentru
citirea fișierelor JSONL care conțin cerințe hardware
și rânduri ale planului de verificare.

Funcția trebuie să îndeplinească următoarele cerințe:

- Să citească fișierul linie cu linie.
- Să ignore liniile goale.
- Să transforme înregistrările JSON în dicționare Python.
- Să detecteze sintaxa JSON invalidă.
- Să respingă înregistrările care nu sunt obiecte JSON.
- Să indice fișierul și linia la care apare o eroare.
- Să returneze o listă cu înregistrările citite.

Nu duplica validarea schemelor JSON, deoarece proiectul
conține deja un validator.

Explică fiecare linie de cod pentru a putea înțelege
implementarea și mecanismul de tratare a excepțiilor.

### AI Contribution

The AI provided the initial implementation of the
read_jsonl() function and explained its behaviour,
including JSON deserialization and exception handling.

### Files

- traceability/__init__.py
- traceability/jsonl_reader.py

### Verification

The implementation was tested using the instructor's
verification-plan example:

    seed/one_example.vplan.jsonl

The returned record contained the expected identifier,
specification references and waiver value.

Number of records returned: 1.

### Critical Evaluation

A detailed line-by-line explanation was requested
before executing the implementation.

Full schema validation was intentionally excluded
because this functionality is already provided by
common/validate.py.

A single reusable function was selected for both
specification and verification-plan records.

---

## AI-005 - JSONL Reader Unit Testing

**Date:** 29.11.2026  
**Tasks:** M1.04, M1.08 - Initial Unit Tests

### Prompt

Realizează un set de teste unitare utilizând pytest
pentru funcția read_jsonl().

Testele trebuie să verifice citirea exemplului furnizat
de profesoară, citirea mai multor înregistrări, ignorarea
liniilor goale, tratarea fișierelor goale sau inexistente,
detectarea sintaxei JSON invalide și respingerea
înregistrărilor care nu sunt dicționare.

Utilizează fișiere temporare pentru a nu modifica
documentele originale ale proiectului.

Explică scopul fiecărui test și oferă o comandă pentru
executarea tuturor testelor.

### AI Contribution

The AI suggested seven automated test cases using
the pytest framework and temporary files.

### File

tests/test_jsonl_reader.py

### Implemented Tests

| Test | Purpose |
| --- | --- |
| test_instructor_example | Verify instructor example |
| test_read_multiple_records | Read multiple records |
| test_skip_empty_lines | Ignore empty lines |
| test_empty_file | Handle empty files |
| test_missing_file | Detect missing files |
| test_invalid_json | Detect invalid JSON syntax |
| test_invalid_record_type | Reject non-object records |

### Verification

Execution command:

    python -m pytest tests/test_jsonl_reader.py -v

Actual results:

- Total tests: 7
- Passed: 7
- Failed: 0
- Execution time: 0.15 seconds

### Critical Evaluation

Temporary files were used to preserve the original
project inputs.

Both normal operation and exceptional input scenarios
were tested.

The simplified test records verify the reader
functionality rather than full schema compliance.

All seven tests passed before the feature branch
integration was initiated.

---
