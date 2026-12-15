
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

**AI contribution / where used:** Selected llama.cpp,
the quantized model, Python dependencies and local
environment setup.

**Verification:** Verified Git 2.49.0, Python 3.12,
llama.cpp build 12845 and Qwen2.5-1.5B-Instruct Q4_K_M.

Command:

    python common/validate.py seed/one_example.vplan.jsonl

Result: 1 record, 0 invalid.

**Critical evaluation:** Rejected the initial GPU and
larger-model suggestion in favour of CPU-only and the
1.5B model to match my teammate's setup.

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

**AI contribution / where used:** Identified the
MSYS2/Windows Python conflict and suggested recreating
the virtual environment.

**Verification:** Checked Python installations using:

    where.exe python
    py -0p

Recreated the environment using:

    py -3.12 -m venv .venv

The environment was successfully activated and the
dependencies were installed.

**Critical evaluation:** Kept MSYS2 and the system PATH
unchanged to avoid affecting other projects.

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

**AI contribution / where used:** Helped identify
Student B's responsibilities, milestones and dependencies
on Student A. Used for project task planning.

**Verification:** Compared the proposed tasks with
the instructor's project documentation.

**Critical evaluation:** Corrected the AI's Milestone 3
label to Final. Suggested development tasks were treated
as recommendations, not additional requirements.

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

**AI contribution / where used:** Provided and explained
the read_jsonl() function in `traceability/jsonl_reader.py`
and assisted with `traceability/__init__.py`.

**Verification:** Tested the implementation using
`seed/one_example.vplan.jsonl`.

Result: 1 record returned with the expected values.

**Critical evaluation:** Requested line-by-line explanations.
Used a single reader for both record types and kept schema
validation in `common/validate.py`.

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

**AI contribution / where used:** Suggested seven unit
tests implemented in `tests/test_jsonl_reader.py`.

**Verification:**

    python -m pytest tests/test_jsonl_reader.py -v

Result: 7 passed, 0 failed (0.15 seconds).

**Critical evaluation:** Used temporary files to preserve
the original inputs. Tests verify reader functionality
rather than full schema compliance.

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

**AI contribution / where used:** Assisted with requirement
mapping and CSV export in `traceability/matrix_generator.py`,
and unit tests in `tests/test_matrix_generator.py`.

**Verification:** Manual testing confirmed that requirements
without associated rows were preserved.

    python -m pytest tests/test_matrix_generator.py -v

Result: 9 passed, 0 failed.

    python -m pytest -v

Result: 16 passed, 0 failed.

**Critical evaluation:** Reused the JSONL reader and selected
a dictionary and CSV for simplicity. Unknown references are
currently ignored. Advanced validation, duplicate detection,
waivers and coverage metrics are deferred to M2.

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

**AI contribution / where used:** Assisted with uncovered
requirement detection and CSV export in
`traceability/uncovered_report.py`, and tests in
`tests/test_uncovered_report.py`.

**Verification:** Manual tests returned the expected
unassociated requirements and an empty list when all
requirements had associated rows.

    python -m pytest tests/test_uncovered_report.py -v

Result: 8 passed, 0 failed.

    python -m pytest -v

Result: 24 passed, 0 failed.

**Critical evaluation:** Reused existing components to
avoid code duplication. The current report detects missing
associations only. Waiver and acceptance evaluation are
deferred to later development stages.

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

**AI contribution / where used:** Assisted with selecting
three SKB requirements, identifying source quotes and
creating the reference verification-plan rows.

Files:
- `seed/hand_labelled.spec.jsonl`
- `seed/hand_labelled.vplan.jsonl`

Source: `inputs/skb_datasheet.pdf`, page 1, section 3.

**Verification:**

    python common/validate.py seed/hand_labelled.spec.jsonl --inputs inputs

    python common/validate.py seed/hand_labelled.vplan.jsonl

Result: 3 records, 0 invalid for each file.

Generated matrix:

| Requirement | Verification Row |
| --- | --- |
| SKB-FUNC-01 | SKB-VP-01 |
| SKB-FUNC-02 | SKB-VP-02 |
| SKB-RST-01 | SKB-VP-03 |

Output files:
- `outputs/traceability_matrix.csv`
- `outputs/uncovered_requirements.csv`

All three requirements had associated rows. Removing the
last verification row in memory correctly identified
SKB-RST-01 as uncovered.

**Critical evaluation:** Selected observable SKB requirements
that do not require missing-core waivers. Preserved the
original schemas and kept the reference examples separate
from generated rows.

Student A reviewed and approved the AI-assisted examples
on 01.12.2026. Schema validation does not prove that the
hardware verification checks were executed.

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

**AI contribution / where used:** Assisted with seven
integration tests in `tests/test_integration.py`,
using the reference JSONL files.

**Verification:**

    python -m pytest -v

Results:

| Component | Passed | Failed |
| --- | --- | --- |
| JSONL Reader | 7 | 0 |
| Matrix Generator | 9 | 0 |
| Uncovered Report | 8 | 0 |
| Integration Tests | 7 | 0 |
| Total | 31 | 0 |

Execution time: 0.43 seconds.

**Critical evaluation:** Preserved the existing tests and
used temporary files without introducing new dependencies.
The tests verify structural traceability and report
generation, not actual hardware behaviour.

Advanced validation and coverage evaluation are deferred
to M2.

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

**AI contribution / where used:** Assisted with requirement
classification, conflict resolution and ID mapping.

Files:
- `DECISIONS.md`
- `docs/requirement_mapping.csv`

Sources:
- `inputs/requirements_tracker_export.csv`
- `emails/thread_requirements_review.txt`
- `inputs/tmr_datasheet.pdf`
- `inputs/skb_datasheet.pdf`
- `seed/hand_labelled.spec.jsonl`
- `seed/one_example.vplan.jsonl`

**Verification:** Compared decisions with the original
sources and checked the mapping using PowerShell.

    $mapping = Import-Csv docs/requirement_mapping.csv
    $mapping.Count
    $mapping | Group-Object scope_status

Results:
- Total requirements: 25
- Included: 21
- Excluded: 4
- Proposed waivers: 6
- Duplicate included specification IDs: 0
- Documented decisions: 16

Proposed waivers: REQ-102, REQ-103, REQ-104,
REQ-106, REQ-107 and REQ-108.

**Critical evaluation:** Retained requirements related to
the missing TMR counter core with proposed waivers.
Preserved the existing identifiers, schemas and decision
table structure.

Rejected the additional scope summary because it duplicated
existing information.

Student A confirmed the mapping, reference examples and
waiver reasons on 01.12.2026.

Implementation of `outputs/waivers.json` and integrated
testing were still pending at this stage.

---

## Milestone 2 - Required Results

**Milestone:** M2 - Required Results
**AI Tool:** ChatGPT
**Model:** GPT-6.2

---

## AI-011 - Matrix Generator v1

**Date:** 15.12.2026
**Task:** M2.01 - Matrix Generator v1

### Prompt

Actualizează generatorul matricei de trasabilitate
realizat la Milestone 1 conform cerințelor pentru
Milestone 2.

Adaugă clasificarea cerințelor în COVERED, WAIVED
și UNCOVERED, tratarea waiver-urilor și verificarea
referințelor invalide.

Modifică funcțiile existente și păstrează stilul
comentariilor din cod.

Explică modificările și oferă comenzile necesare
pentru generarea și verificarea matricei.

**AI contribution / where used:** Assisted with updating
`traceability/matrix_generator.py` to support requirement
statuses, waiver handling, validation and CSV export.

**Verification:**

    python -c "from traceability.matrix_generator import generate_matrix; generate_matrix('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/matrix_m2.csv')"

    Import-Csv results/matrix_m2.csv | Group-Object status | Select-Object Name, Count

Results:

| Status | Count |
| --- | --- |
| COVERED | 15 |
| WAIVED | 6 |
| UNCOVERED | 0 |
| Total | 21 |

Output: `results/matrix_m2.csv`

**Critical evaluation:** Rejected the suggestion of
creating a separate M2 function in favour of updating
the existing implementation.

Approved waivers take priority over verification rows.
Invalid references and waiver mismatches are rejected.

Preserved the existing commenting style without
introducing new dependencies.

Automated tests and run_all integration are still pending.

---

## AI-012 - Matrix Generator Unit Testing

**Date:** 15.12.2026
**Task:** M2.02 - Matrix Generator Unit Testing

### Prompt

Actualizează testele unitare ale generatorului matricei
de trasabilitate pentru a verifica funcționalitățile
implementate la Milestone 2.

Păstrează scenariile de testare de la M1 și adaugă
teste pentru tratarea waiver-urilor și prioritatea acestora.

Adaugă înaintea fiecărui test un comentariu care
explică ce verifică testul respectiv.

**AI contribution / where used:** Assisted with updating
the existing nine unit tests and adding two new tests
in `tests/test_matrix_generator.py`.

**Verification:**

    python -m pytest tests/test_matrix_generator.py -v

Result: 11 passed, 0 failed.

**Critical evaluation:** Preserved the existing test
scenarios and adapted them to the new matrix structure.

Added tests for approved waivers and waiver priority.

Updated the unknown reference test to expect an error
instead of ignoring invalid references.

Added explanatory comments before each test.

Dedicated fault injection tests are still pending.

---

## AI-013 - Uncovered Requirement Report

**Date:** 15.12.2026
**Task:** M2.03 - Uncovered Requirement Report

### Prompt

Actualizează raportul cerințelor neacoperite realizat
la Milestone 1 pentru a utiliza noua structură a
matricei de trasabilitate.

Exclude cerințele cu waiver aprobat și raportează
doar cerințele cu statusul UNCOVERED.

Reutilizează generatorul matricei și păstrează
stilul comentariilor din codul existent.

**AI contribution / where used:** Assisted with updating
`traceability/uncovered_report.py` to support the new
matrix structure and approved waivers.

**Verification:**

    python -c "from traceability.uncovered_report import generate_uncovered_report; print(generate_uncovered_report('data/approved.spec.jsonl', 'results/generated.vplan.jsonl', 'data/waivers.json', 'results/uncovered.csv'))"

    Get-Content results/uncovered.csv

Results:
- Uncovered requirements: 0
- Returned list: []
- CSV contains only the requirement_id header.

Output: `results/uncovered.csv`

**Critical evaluation:** Reused the status classification
from the matrix generator to avoid duplicating
waiver handling logic.

Preserved the existing CSV export function and
introduced no new dependencies.

Automated tests are still pending.

---

## AI-014 - Uncovered Requirement Report Unit Testing

**Date:** 15.12.2026
**Task:** M2.04 - Uncovered Requirement Report Unit Testing

### Prompt

Actualizează testele unitare ale raportului cerințelor
neacoperite conform modificărilor realizate la Milestone 2.

Păstrează testele existente și adaugă teste pentru
excluderea cerințelor cu waiver aprobat și filtrarea
cerințelor în funcție de status.

Adaugă înaintea fiecărui test un comentariu care
explică ce verifică acesta.

**AI contribution / where used:** Assisted with updating
eight existing unit tests and adding two new tests in
`tests/test_uncovered_report.py`.

**Verification:**

    python -m pytest tests/test_uncovered_report.py -v

Result: 10 passed, 0 failed.

**Critical evaluation:** Preserved the existing test
scenarios and adapted them to the new matrix structure.

Added tests for waiver exclusion and mixed statuses.
Used temporary files to avoid modifying original
project data.

Integration and fault injection tests are still pending.

---

## AI-015 - Traceability Fault Injection Testing

**Date:** 15.12.2026
**Task:** M2.05 - Traceability Fault Injection Testing

### Prompt

Realizează teste de fault injection pentru generatorul
matricei de trasabilitate, conform cerințelor pentru
Milestone 2.

Verifică detectarea cerințelor neacoperite,
referințelor invalide și waiver-urilor incorecte.

Adaugă înaintea fiecărui test un comentariu care
explică ce verifică acesta.

**AI contribution / where used:** Assisted with implementing
fault injection tests in `tests/test_faults_traceability.py`.

**Verification:**

    python -m pytest tests/test_faults_traceability.py -v

Result: 10 passed, 0 failed.

**Critical evaluation:** Used deliberately invalid inputs
to verify the implemented validation mechanisms.

Used parametrized testing to check multiple invalid
waiver reasons without duplicating test code.

Preserved the original project data and introduced
no new dependencies.

Full integration testing is still pending.

---

## AI-016 - Integration Testing

**Date:** 15.12.2026
**Task:** M2.06 - Integration Testing

### Prompt

Actualizează testele de integrare realizate la Milestone 1
pentru a utiliza noua structură a matricei de trasabilitate
și tratarea waiver-urilor.

Păstrează testele existente și adaugă un test de integrare
care utilizează datele reale de la Milestone 2.

Adaugă comentarii explicative înaintea fiecărui test.

**AI contribution / where used:** Assisted with updating
seven existing integration tests and adding a full M2
integration test in `tests/test_integration.py`.

**Verification:**

    python -m pytest tests/test_integration.py -v

Result: 8 passed, 0 failed.

M2 integration results:
- Total requirements: 21
- COVERED: 15
- WAIVED: 6
- UNCOVERED: 0

**Critical evaluation:** Preserved the existing integration
scenarios and adapted them to the new matrix structure.

Used actual M2 data to verify the complete traceability
workflow and temporary files to preserve original results.

The tests verify structural traceability, not actual
hardware behaviour.

Full project testing and run_all integration are pending.

---

## AI-017 - Windows Run Script Integration

**Date:** 15.12.2026
**Task:** M2.07 - Windows Run Script Integration

### Prompt

Actualizează scriptul run_all.bat pentru a integra
generatorul matricei și raportul cerințelor neacoperite
realizate la Milestone 2.

Adaugă tratarea waiver-urilor și afișarea numărului
de cerințe pentru fiecare status.

Păstrează implementarea existentă a Studentului A.

**AI contribution / where used:** Assisted with updating
the traceability generation step in `run_all.bat`.

**Verification:**

    .\run_all.bat

Result: 66 passed, 0 failed.
Execution time: 1.18 seconds.

Output files:
- `results/matrix_m2.csv`
- `results/uncovered.csv`
- `logs/traceability.log`
- `logs/pytest.log`

**Critical evaluation:** Preserved the existing model
execution and offline snapshot mechanism.

Updated only the traceability generation step
without introducing new dependencies.

The Windows execution completed successfully.
Linux script integration and fresh-unzip testing
are still pending.

---

## AI-018 - Linux Run Script Integration

**Date:** 15.12.2026
**Task:** M2.08 - Linux Run Script Integration

### Prompt

Actualizează scriptul run_all.sh pentru a integra
generatorul matricei și raportul cerințelor neacoperite
realizate la Milestone 2.

Păstrează aceeași funcționalitate ca în run_all.bat
și verifică sintaxa scriptului folosind Git Bash.

**AI contribution / where used:** Assisted with updating
the traceability generation step in `run_all.sh`.

**Verification:**

    & "C:\Program Files\Git\bin\bash.exe" -n run_all.sh
    $LASTEXITCODE

Result: 0 (no syntax errors).

**Critical evaluation:** Preserved the existing model
execution and offline snapshot mechanism.

Maintained consistency between the Windows and Linux
run scripts without introducing new dependencies.

Bash syntax validation passed. Full execution on
Linux has not been verified.

---
## AI-019 - Technical Decision Documentation

**Date:** 15.12.2026
**Task:** M2.09 - Technical Decision Documentation

### Prompt

Completează fișierul DECISIONS.md cu două decizii
tehnice privind implementarea matricei de trasabilitate
la Milestone 2.

Justifică prioritatea waiver-urilor și tratarea
referințelor invalide folosind rezultatele testelor.

Păstrează structura și numerotarea tabelului existent.

**AI contribution / where used:** Assisted with documenting
two technical decisions in `DECISIONS.md`.

- D-23: Approved waiver priority.
- D-24: Strict traceability validation.

**Verification:**

    Get-Content DECISIONS.md -Tail 2

Evidence:
- `results/matrix_m2.csv`
- `logs/traceability.log`
- `logs/pytest.log`

Results:
- 21 requirements: 15 covered, 6 waived, 0 uncovered.
- 10 traceability fault tests passed.
- 66 total automated tests passed.

**Critical evaluation:** Selected decisions supported
by the actual implementation and test results.

Preserved the existing decision table structure
and continued its numbering without modifying
previous decisions.

---

## AI-020 - Milestone 2 Documentation

**Date:** 15.12.2026
**Task:** M2.10 - Milestone 2 Documentation

### Prompt

Realizează documentația pentru Milestone 2 respectând
cerințele profesoarei și structura documentului de la M1.

Actualizează componența echipei și documentează
responsabilitățile și contribuția Studentului B.

Include funcționalitățile implementate, metodele
de verificare, deciziile tehnice și limitările existente.

**AI contribution / where used:** Assisted with creating
`docs/M2.md` and documenting Member B's contribution.

**Verification:** Compared the documentation with
the M2 requirements, existing implementation,
generated CSV files and automated test logs.

Sources:
- `docs/M1.md`
- `DECISIONS.md`
- `results/matrix_m2.csv`
- `results/uncovered.csv`
- `logs/traceability.log`
- `logs/pytest.log`

**Critical evaluation:** Preserved the documentation
style used at Milestone 1 and updated the team
structure to include Member C.

Documented only confirmed functionality and identified
the remaining implementation limitations.

Baseline comparison, blind review results and evaluation
metrics remain to be completed by the team.

---

## AI-021 - README Update

**Date:** 15.12.2026
**Task:** M2.11 - README Update

### Prompt (summary)

Actualizează README.md pentru Milestone 2 folosind
comenzile din run_all.bat, noua componență a echipei,
fișierele generate și funcționalitățile implementate.

**AI contribution / where used:** Assisted with updating
`README.md` for the M2 implementation.

**Verification:** Executed the documented matrix generator,
uncovered report and pytest commands.

**Critical evaluation:** Preserved the existing environment
configuration and updated the execution instructions.
Documented the current limitations without claiming
that offline and Linux execution were fully verified.

---

## AI-022 - Duplicate Verification Row Detection

**Date:** 15.12.2026
**Task:** M2.12 - Duplicate Row Detection

### Prompt (summary)

Extinde generatorul matricei pentru detectarea
identificatorilor duplicati din planul de verificare.
Adauga teste unitare si un test de tip fault injection.

**AI contribution / where used:** Assisted with duplicate
ID detection using a set in `traceability/matrix_generator.py`
and test development in `tests/test_matrix_generator.py`
and `tests/test_faults_traceability.py`.

**Verification:**

- `python -m pytest tests/test_matrix_generator.py -v`
- `python -m pytest tests/test_faults_traceability.py -v`
- `.\run_all.bat` -> 69 passed in 1.04s.

**Critical evaluation:** Used a set to detect duplicate
verification row IDs without changing the existing
traceability and waiver logic.

Different verification rows can still cover the same
requirement. Only duplicate row IDs are rejected.

---