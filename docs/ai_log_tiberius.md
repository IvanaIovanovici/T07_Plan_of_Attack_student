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

## AI-006 - Basic Traceability Matrix Generator

**Date:** 29.11.2026  
**Task:** M1.05 - Basic Traceability Matrix Generator

### Prompt

Implementează un generator de bază al matricei de
trasabilitate în Python, care să asocieze cerințele
hardware cu rândurile planului de verificare utilizând
câmpurile id și spec_refs.

Reutilizează funcția read_jsonl() implementată anterior.
Generatorul trebuie să suporte relații many-to-many,
să păstreze cerințele fără rânduri de verificare asociate
și să permită exportarea matricei într-un fișier CSV.

Nu modifica schemele JSON și validatorul furnizate de
profesoară. Explică fiecare linie de cod și propune
teste unitare pentru verificarea funcționalității.

### AI Contribution

The AI provided the initial implementation of the
traceability matrix generator, including:

- Requirement initialization.
- Requirement-to-verification-row mapping.
- Many-to-many relationship handling.
- Preservation of requirements without associated rows.
- CSV file generation.
- Integration with the existing JSONL reader.
- Automated unit tests.

### Files

- traceability/matrix_generator.py
- tests/test_matrix_generator.py

### Implemented Functions

| Function | Purpose |
| --- | --- |
| build_matrix() | Build the traceability matrix |
| export_matrix_csv() | Export the matrix to a CSV file |
| generate_matrix() | Integrate JSONL reading, mapping and CSV export |

### Implemented Tests

| Test | Purpose |
| --- | --- |
| test_single_mapping | Verify a single mapping |
| test_multiple_rows_per_requirement | Verify multiple rows per requirement |
| test_multiple_requirements_per_row | Verify multiple requirements per row |
| test_uncovered_requirement | Preserve requirements without associated rows |
| test_empty_requirements | Handle an empty requirement list |
| test_empty_verification_rows | Handle an empty verification-row list |
| test_unknown_reference | Verify unknown reference handling |
| test_export_matrix_csv | Verify CSV output content |
| test_generate_matrix | Verify component integration |

### Verification

The build_matrix() function was initially tested manually
using two requirements and one verification-plan row.

The resulting matrix was:

    {
        "TMR-RST-01": ["TMR-VP-01"],
        "TMR-FUNC-01": []
    }

The result confirmed that requirements without associated
verification rows were preserved correctly.

Component test command:

    python -m pytest tests/test_matrix_generator.py -v

Actual results:

- Total tests: 9
- Passed: 9
- Failed: 0
- Execution time: 0.20 seconds

Full project test command:

    python -m pytest -v

Actual results:

- Total tests: 16
- Passed: 16
- Failed: 0
- Execution time: 0.20 seconds

### Critical Evaluation

A Python dictionary was selected to represent the
traceability matrix because it provides a simple mapping
between requirement identifiers and verification rows.

The CSV format was selected to provide a readable
and accessible output file.

The existing JSONL reader was reused to avoid
duplicating file-processing functionality.

Temporary files were used for automated testing to
preserve the original project inputs.

Unknown requirement references are currently ignored
by the basic implementation.

Advanced reference validation, duplicate detection,
waiver handling and coverage metrics are deferred
to later development stages.

The current implementation establishes structural
traceability without evaluating verification-row
acceptance or actual requirement coverage.

---

## AI-007 - Basic Uncovered Requirement Report

**Date:** 29.11.2026  
**Task:** M1.06 - Basic Uncovered Requirement Report

### Prompt

Implementează o componentă Python pentru identificarea
și raportarea cerințelor hardware care nu au rânduri
de verificare asociate.

Reutilizează funcțiile read_jsonl() și build_matrix()
implementate anterior, fără a duplica funcționalitățile
existente.

Componenta trebuie să îndeplinească următoarele cerințe:

- Să identifice cerințele fără rânduri de verificare asociate.
- Să returneze o listă cu identificatorii acestor cerințe.
- Să permită exportarea raportului într-un fișier CSV.
- Să gestioneze situațiile în care toate cerințele au
  rânduri asociate sau matricea este goală.
- Să permită integrarea cu celelalte componente.

Explică fiecare linie de cod și realizează un set de
teste unitare utilizând pytest pentru verificarea
funcționalității și a integrării componentelor.

Nu modifica schemele JSON și validatorul furnizate
de profesoară.

### AI Contribution

The AI provided the initial implementation of the
uncovered requirement report generator, including:

- Identification of requirements without associated
  verification-plan rows.
- Handling of empty traceability matrices.
- CSV report generation.
- Integration with the existing JSONL reader.
- Integration with the traceability matrix generator.
- Automated unit tests.
- Line-by-line explanation of the implementation.

### Files

- traceability/uncovered_report.py
- tests/test_uncovered_report.py

### Implemented Functions

| Function | Purpose |
| --- | --- |
| find_uncovered_requirements() | Identify requirements without associated rows |
| export_uncovered_csv() | Export uncovered requirements to a CSV file |
| generate_uncovered_report() | Coordinate JSONL reading, matrix generation and report export |

### Implemented Tests

| Test | Purpose |
| --- | --- |
| test_single_uncovered_requirement | Identify one uncovered requirement |
| test_multiple_uncovered_requirements | Identify multiple uncovered requirements |
| test_all_requirements_associated | Handle fully associated requirements |
| test_all_requirements_uncovered | Handle requirements without associations |
| test_empty_matrix | Handle an empty traceability matrix |
| test_export_uncovered_csv | Verify CSV report content |
| test_export_empty_uncovered_csv | Verify an empty report |
| test_generate_uncovered_report | Verify component integration |

### Verification

The implementation was initially tested manually
using two different traceability matrices.

The first test contained both associated and
unassociated requirements.

Result:

    ['TMR-FUNC-01', 'SKB-FUNC-01']

The second test contained only requirements with
associated verification rows.

Result:

    []

Both manual tests returned the expected results.

Component test command:

    python -m pytest tests/test_uncovered_report.py -v

Actual results:

- Total tests: 8
- Passed: 8
- Failed: 0
- Execution time: 0.15 seconds

Full project test command:

    python -m pytest -v

Actual results:

- Total tests: 24
- Passed: 24
- Failed: 0
- Execution time: 0.26 seconds

The full test suite confirmed that the uncovered
requirement report works without introducing regressions
in the JSONL reader or traceability matrix generator.

### Critical Evaluation

The existing read_jsonl() and build_matrix() functions
were reused to avoid code duplication and maintain
a modular project structure.

The CSV format was selected to maintain consistency
with the traceability matrix output.

Temporary files were used during automated testing
to preserve the original project inputs.

The implementation was tested using normal inputs,
empty inputs and different requirement association
scenarios.

The current implementation identifies uncovered
requirements based exclusively on the absence of
associated verification-plan rows.

Waiver handling, verification-row acceptance status
and advanced coverage metrics are deferred to later
development stages.

Structural traceability does not necessarily indicate
that a requirement has been successfully verified.

---
