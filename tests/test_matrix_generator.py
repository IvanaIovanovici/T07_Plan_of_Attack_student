import csv
import json
import pytest

from traceability.matrix_generator import (
    build_matrix,
    export_matrix_csv,
    generate_matrix
)


#testam asocierea unei singure cerinte cu un singur rand de verificare
def test_single_mapping():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows, {})

    assert matrix == {
        "TMR-RST-01": {
            "verification_rows": ["TMR-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        }
    }


#testam daca putem asocia mai multe randuri de verificare unei singure cerinte
def test_multiple_rows_per_requirement():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]},
        {"id": "TMR-VP-02", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows, {})

    assert matrix["TMR-RST-01"]["verification_rows"] == [
        "TMR-VP-01", "TMR-VP-02"
    ]

    assert matrix["TMR-RST-01"]["status"] == "COVERED"


#testam daca un singur rand de verificare poate fi asociat mai multor cerinte
def test_multiple_requirements_per_row():
    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"}
    ]

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-RST-01", "TMR-FUNC-01"]
        }
    ]

    matrix = build_matrix(requirements, rows, {})

    assert matrix["TMR-RST-01"]["verification_rows"] == ["TMR-VP-01"]
    assert matrix["TMR-FUNC-01"]["verification_rows"] == ["TMR-VP-01"]

    assert matrix["TMR-RST-01"]["status"] == "COVERED"
    assert matrix["TMR-FUNC-01"]["status"] == "COVERED"


#testam daca o cerinta fara randuri de verificare si fara waiver este marcata ca UNCOVERED
def test_uncovered_requirement():
    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows, {})

    assert matrix["TMR-FUNC-01"]["verification_rows"] == []
    assert matrix["TMR-FUNC-01"]["status"] == "UNCOVERED"


#testam daca matricea este goala atunci cand nu avem nicio cerinta si niciun rand de verificare
def test_empty_requirements():
    matrix = build_matrix([], [], {})

    assert matrix == {}


#testam daca o cerinta fara randuri de verificare si fara waiver ramane neacoperita
def test_empty_verification_rows():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    matrix = build_matrix(requirements, [], {})

    assert matrix == {
        "TMR-RST-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        }
    }


#testam daca este detectata o referinta catre o cerinta care nu exista
def test_unknown_reference():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-99"]}
    ]

    with pytest.raises(ValueError, match="Unknown requirement reference"):
        build_matrix(requirements, rows, {})


#testam daca o cerinta cu waiver aprobat este marcata ca WAIVED chiar daca nu are randuri de verificare
def test_waived_requirement():
    requirements = [
        {"id": "TMR-FUNC-102"}
    ]

    waivers = {
        "TMR-FUNC-102": "Counter core not delivered"
    }

    matrix = build_matrix(requirements, [], waivers)

    assert matrix["TMR-FUNC-102"]["status"] == "WAIVED"
    assert matrix["TMR-FUNC-102"]["waiver_reason"] == "Counter core not delivered"


#testam daca waiver-ul are prioritate atunci cand cerinta are si un rand de verificare asociat
def test_waiver_priority():
    requirements = [
        {"id": "TMR-FUNC-102"}
    ]

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-FUNC-102"],
            "waiver": "Counter core not delivered"
        }
    ]

    waivers = {
        "TMR-FUNC-102": "Counter core not delivered"
    }

    matrix = build_matrix(requirements, rows, waivers)

    assert matrix["TMR-FUNC-102"]["verification_rows"] == ["TMR-VP-01"]
    assert matrix["TMR-FUNC-102"]["status"] == "WAIVED"


#testam daca matricea este exportata corect in fisierul csv pentru toate cele trei statusuri
def test_export_matrix_csv(tmp_path):
    matrix = {
        "TMR-RST-01": {
            "verification_rows": ["TMR-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        },
        "TMR-FUNC-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        },
        "TMR-FUNC-102": {
            "verification_rows": [],
            "status": "WAIVED",
            "waiver_reason": "Counter core not delivered"
        }
    }

    output_path = tmp_path / "matrix.csv"

    export_matrix_csv(matrix, output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id", "verification_rows", "status", "waiver_reason"],
        ["TMR-RST-01", "TMR-VP-01", "COVERED", ""],
        ["TMR-FUNC-01", "", "UNCOVERED", ""],
        ["TMR-FUNC-102", "", "WAIVED", "Counter core not delivered"]
    ]


#testam intregul proces de generare a matricei de la citirea fisierelor pana la exportul csv
def test_generate_matrix(tmp_path):
    spec_path = tmp_path / "approved.spec.jsonl"
    vplan_path = tmp_path / "generated.vplan.jsonl"
    waivers_path = tmp_path / "waivers.json"
    output_path = tmp_path / "matrix.csv"

    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]}
    ]

    with open(spec_path, "w", encoding="utf-8") as file:
        for requirement in requirements:
            file.write(json.dumps(requirement) + "\n")

    with open(vplan_path, "w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row) + "\n")

    with open(waivers_path, "w", encoding="utf-8") as file:
        json.dump({}, file)

    matrix = generate_matrix(
        spec_path, vplan_path, waivers_path, output_path
    )

    assert matrix["TMR-RST-01"]["status"] == "COVERED"
    assert matrix["TMR-FUNC-01"]["status"] == "UNCOVERED"

    assert output_path.exists()

#verificam daca doua randuri cu acelasi identificator sunt respinse
def test_build_matrix_duplicate_row_id():
    requirements = [{"id": "REQ-01"}]
    verification_rows = [
        {"id": "VP-01", "spec_refs": ["REQ-01"]},
        {"id": "VP-01", "spec_refs": ["REQ-01"]}
    ]

    with pytest.raises(ValueError, match="Duplicate verification row ID"):
        build_matrix(requirements, verification_rows, {})


#verificam daca doua randuri diferite pot acoperi aceeasi cerinta
def test_build_matrix_distinct_rows_same_requirement():
    requirements = [{"id": "REQ-01"}]
    verification_rows = [
        {"id": "VP-01", "spec_refs": ["REQ-01"]},
        {"id": "VP-02", "spec_refs": ["REQ-01"]}
    ]

    matrix = build_matrix(requirements, verification_rows, {})

    assert matrix["REQ-01"]["verification_rows"] == ["VP-01", "VP-02"]
    assert matrix["REQ-01"]["status"] == "COVERED"