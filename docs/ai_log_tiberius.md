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

## AI-008 - Hand-Labelled Examples

**Date:** 30.11.2026  
**Task:** M1.07 - Hand-Labelled Examples

### Prompt

Analizează documentația hardware furnizată de profesoară
și propune trei exemple de referință pentru verificarea
funcționalităților implementate în cadrul proiectului
T07 Plan of Attack.

Selectează trei cerințe hardware clare și verificabile
din datasheet-ul SKB.

Pentru fiecare cerință, identifică sursa, pagina,
secțiunea și citatul exact din documentație.

Propune înregistrările corespunzătoare pentru fișierele
spec.jsonl și vplan.jsonl, respectând schemele JSON
furnizate de profesoară.

Explică semnificația fiecărui câmp și oferă comenzile
necesare pentru validarea exemplelor și testarea matricei
de trasabilitate și a raportului cerințelor neacoperite.

### AI Contribution

The AI assisted with:

- Selection of three requirements from the SKB datasheet.
- Identification of source quotes and document locations.
- Preparation of specification sentence records.
- Preparation of reference verification-plan rows.
- Definition of fault models, coverage items, stimuli,
  observation points, checks and signoff criteria.
- Explanation of hardware requirements.
- Schema and source evidence validation instructions.
- Integration testing with the previously implemented
  traceability components.

### Files

- seed/hand_labelled.spec.jsonl
- seed/hand_labelled.vplan.jsonl

Generated output files:

- outputs/traceability_matrix.csv
- outputs/uncovered_requirements.csv

### Selected Requirements

| Requirement ID | Description |
| --- | --- |
| SKB-FUNC-01 | Output valid remains asserted until handshake |
| SKB-FUNC-02 | Output data and last flag remain stable during stalls |
| SKB-RST-01 | Output valid remains low during reset |

### Source

- File: inputs/skb_datasheet.pdf
- Page: 1
- Section: 3 - Functional description

### Verification

Specification sentence validation:

    python common/validate.py seed/hand_labelled.spec.jsonl --inputs inputs

Result:

    3 records, 0 invalid

Verification-plan validation:

    python common/validate.py seed/hand_labelled.vplan.jsonl

Result:

    3 records, 0 invalid

The traceability matrix generator was executed using
the reference specification and verification-plan files.

Generated matrix:

| Requirement ID | Verification Row |
| --- | --- |
| SKB-FUNC-01 | SKB-VP-01 |
| SKB-FUNC-02 | SKB-VP-02 |
| SKB-RST-01 | SKB-VP-03 |

The uncovered requirement report returned:

    []

The generated CSV report contained only its header,
confirming that all three requirements had associated
verification-plan rows.

An additional negative test was performed by removing
the last verification-plan row from the list in memory.

The uncovered requirement report correctly returned:

    ['SKB-RST-01']

The original reference files were not modified during
the negative test.

### Critical Evaluation

The SKB requirements were selected because they describe
clear and observable hardware behaviour without requiring
waivers related to the missing TMR counter core.

The specification records include source quotes from
the original hardware documentation.

The instructor-provided JSON schemas and validator
were reused without modification.

The reference examples were kept separate from the
verification-plan rows generated by the local AI model.

The negative test confirmed that the traceability
components correctly detect a missing requirement-to-row
association.

The AI-assisted reference examples were reviewed and
approved by Student A on 01.12.2026.

Schema validation and structural traceability do not
prove that the hardware verification checks have been
executed successfully.

---

## AI-009 - Initial Unit and Integration Tests

**Date:** 30.11.2026  
**Task:** M1.08 - Initial Unit Tests

### Prompt

Implementează un set de teste de integrare utilizând
framework-ul pytest pentru verificarea componentelor
dezvoltate anterior în cadrul proiectului T07.

Utilizează fișierele hand_labelled.spec.jsonl și
hand_labelled.vplan.jsonl create la M1.07 pentru a
verifica întregul flux de procesare.

Testele trebuie să acopere următoarele situații:

- Citirea exemplelor de referință.
- Generarea matricei de trasabilitate.
- Asocierea tuturor cerințelor cu rânduri de verificare.
- Identificarea unei cerințe neacoperite după eliminarea
  unui rând de verificare.
- Identificarea tuturor cerințelor neacoperite atunci
  când nu există rânduri de verificare.
- Verificarea conținutului fișierelor CSV generate.

Utilizează fișiere temporare pentru rezultatele testelor,
fără a modifica fișierele originale ale proiectului.

Explică scopul fiecărui test și oferă o comandă unică
pentru executarea tuturor testelor proiectului.

### AI Contribution

The AI assisted with the implementation of automated
integration tests, including:

- Integration of the existing JSONL reader.
- Integration of the traceability matrix generator.
- Integration of the uncovered requirement report.
- Testing with reference specification records.
- Testing with reference verification-plan rows.
- Positive and negative test scenarios.
- CSV output verification.
- Explanation of the implemented test cases.

### Files

- tests/test_integration.py

Reference input files:

- seed/hand_labelled.spec.jsonl
- seed/hand_labelled.vplan.jsonl

### Implemented Tests

| Test | Purpose |
| --- | --- |
| test_read_reference_examples | Verify reference file loading |
| test_reference_traceability_matrix | Verify the expected traceability matrix |
| test_reference_no_uncovered_requirements | Verify complete structural traceability |
| test_reference_missing_verification_row | Detect a missing verification row |
| test_reference_no_verification_rows | Detect all unassociated requirements |
| test_reference_matrix_csv | Verify traceability matrix CSV content |
| test_reference_uncovered_csv | Verify uncovered requirement CSV content |

### Verification

All project tests were executed using a single command:

    python -m pytest -v

Actual results:

| Component | Passed | Failed |
| --- | --- | --- |
| JSONL Reader | 7 | 0 |
| Traceability Matrix Generator | 9 | 0 |
| Uncovered Requirement Report | 8 | 0 |
| Integration Tests | 7 | 0 |
| Total | 31 | 0 |

Execution time: 0.43 seconds.

Terminal result:

    31 passed in 0.43s

The results confirmed that all three components
work together correctly for the tested reference
examples and input scenarios.

No regressions were detected in the previously
implemented components.

### Critical Evaluation

The existing unit tests were preserved and extended
with integration tests based on the reference examples.

Both positive and negative scenarios were included
to verify correct requirement-to-row association
and missing association detection.

Temporary directories provided by pytest were used
to prevent modifications to the original project
inputs and generated output files.

No additional external dependencies were required.

The integration tests currently depend on the
reference requirement and verification-row identifiers.

The test commands are executed from the project root
because the reference file paths are relative.

The current tests verify structural traceability
and report generation, not actual hardware behaviour
or verification-plan acceptance.

Advanced waiver handling, reference validation and
coverage evaluation will be addressed in Milestone 2.

---

## AI-010 - Document Decisions and ID Mapping

**Date:** 30.11.2026  
**Task:** M1.09 - Document Decisions and ID Mapping

### Prompt

Analizează cerințele din requirements_tracker_export.csv,
documentația tehnică TMR și SKB și e-mailurile de review
furnizate de profesoară.

Identifică cerințele aprobate, respinse, duplicate și
cerințele care necesită waiver-uri.

Identifică eventualele conflicte dintre surse și justifică
deciziile pe baza documentației originale.

Completează fișierul DECISIONS.md respectând structura
furnizată de profesoară.

Stabilește corespondența dintre identificatorii originali
din tracker și identificatorii utilizați în fișierele JSONL,
păstrând compatibilitatea cu exemplele create anterior.

### AI Contribution

- Analysis of the requirements tracker.
- Identification of conflicts between source documents.
- Classification of included and excluded requirements.
- Identification of requirements requiring proposed waivers.
- Assistance with documenting technical decisions.
- Definition of requirement identifier mappings.

### Files

- DECISIONS.md
- docs/requirement_mapping.csv

### Sources

- inputs/requirements_tracker_export.csv
- emails/thread_requirements_review.txt
- inputs/tmr_datasheet.pdf
- inputs/skb_datasheet.pdf
- seed/hand_labelled.spec.jsonl
- seed/one_example.vplan.jsonl

### Verification

The proposed decisions were verified against the
requirements tracker, hardware datasheets and review email.

The requirement mapping file was checked using PowerShell.

    $mapping = Import-Csv docs/requirement_mapping.csv
    $mapping.Count

Result: 25

    $mapping | Group-Object scope_status | Select-Object Name, Count

Results:

- Total tracker entries: 25
- Included requirements: 21
- Excluded requirements: 4
- Requirements with proposed waivers: 6

The requirements with proposed waivers are:

- REQ-102
- REQ-103
- REQ-104
- REQ-106
- REQ-107
- REQ-108

The source line references in DECISIONS.md were checked
against the numbered lines of the original requirements
tracker and review email.

A total of 16 technical decisions were documented.

The existing specification identifiers from M1.07
were preserved to maintain compatibility with the
previously implemented components and integration tests.

No duplicate specification identifiers were detected
among the included requirements.

### Critical Evaluation

The requirements tracker was not treated as the only
source of information. Conflicting requirements were
analysed using the datasheets and review email.

Requirements associated with the missing TMR counter
core were retained in scope with proposed waiver reasons.

The original DECISIONS.md structure was preserved.
An additional scope summary suggested by the AI was
rejected because it duplicated information already
documented in the decision table.

The original JSON schemas were not modified.

On 01.12.2026, Student A reviewed and confirmed the
requirement ID mapping, the three reference examples
and the six proposed waiver reasons.

The agreed identifiers will be used in the approved
specification records and generated verification-plan
rows.

Student A will implement the agreed waiver reasons
in outputs/waivers.json.

Integrated component testing remains pending.

---
