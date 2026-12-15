import csv
import json

from traceability.jsonl_reader import read_jsonl
from traceability.matrix_generator import (
    build_matrix,
    generate_matrix
)
from traceability.uncovered_report import (
    find_uncovered_requirements,
    generate_uncovered_report
)


SPEC_PATH = "seed/hand_labelled.spec.jsonl"
VPLAN_PATH = "seed/hand_labelled.vplan.jsonl"


#testam daca exemplele de referinta sunt citite corect
def test_read_reference_examples():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    assert len(requirements) == 3
    assert len(rows) == 3


#testam daca matricea este construita corect folosind exemplele de referinta
def test_reference_traceability_matrix():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows, {})

    assert matrix == {
        "SKB-FUNC-01": {
            "verification_rows": ["SKB-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        },
        "SKB-FUNC-02": {
            "verification_rows": ["SKB-VP-02"],
            "status": "COVERED",
            "waiver_reason": ""
        },
        "SKB-RST-01": {
            "verification_rows": ["SKB-VP-03"],
            "status": "COVERED",
            "waiver_reason": ""
        }
    }


#testam daca lista cerintelor neacoperite este goala atunci cand toate cerintele sunt acoperite
def test_reference_no_uncovered_requirements():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows, {})
    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == []


#testam daca eliminarea unui rand de verificare duce la identificarea cerintei neacoperite
def test_reference_missing_verification_row():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows[:-1], {})
    uncovered = find_uncovered_requirements(matrix)

    assert matrix["SKB-RST-01"]["status"] == "UNCOVERED"
    assert uncovered == ["SKB-RST-01"]


#testam daca toate cerintele sunt neacoperite atunci cand nu avem randuri de verificare
def test_reference_no_verification_rows():
    requirements = read_jsonl(SPEC_PATH)

    matrix = build_matrix(requirements, [], {})
    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "SKB-FUNC-01",
        "SKB-FUNC-02",
        "SKB-RST-01"
    ]


#testam daca matricea de trasabilitate este generata si exportata corect in csv
def test_reference_matrix_csv(tmp_path):
    waivers_path = tmp_path / "waivers.json"
    output_path = tmp_path / "matrix_m2.csv"

    waivers_path.write_text("{}", encoding="utf-8") #cream un fisier fara waiver-uri pentru exemplele de referinta

    generate_matrix(
        SPEC_PATH, VPLAN_PATH, waivers_path, output_path
    )

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id", "verification_rows", "status", "waiver_reason"],
        ["SKB-FUNC-01", "SKB-VP-01", "COVERED", ""],
        ["SKB-FUNC-02", "SKB-VP-02", "COVERED", ""],
        ["SKB-RST-01", "SKB-VP-03", "COVERED", ""]
    ]


#testam daca raportul cerintelor neacoperite este generat corect folosind exemplele de referinta
def test_reference_uncovered_csv(tmp_path):
    waivers_path = tmp_path / "waivers.json"
    output_path = tmp_path / "uncovered.csv"

    waivers_path.write_text("{}", encoding="utf-8") #cream un fisier fara waiver-uri

    uncovered = generate_uncovered_report(
        SPEC_PATH, VPLAN_PATH, waivers_path, output_path
    )

    assert uncovered == []

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"]
    ]


#testam functionarea tuturor componentelor folosind datele reale de la M2
def test_m2_full_integration(tmp_path):
    spec_path = "data/approved.spec.jsonl"
    vplan_path = "results/generated.vplan.jsonl"
    waivers_path = "data/waivers.json"

    matrix_path = tmp_path / "matrix_m2.csv"
    uncovered_path = tmp_path / "uncovered.csv"

    requirements = read_jsonl(spec_path)

    with open(waivers_path, "r", encoding="utf-8") as file:
        waivers = json.load(file)

    matrix = generate_matrix(
        spec_path, vplan_path, waivers_path, matrix_path
    )

    uncovered = generate_uncovered_report(
        spec_path, vplan_path, waivers_path, uncovered_path
    )

    #verificam daca toate cerintele aprobate sunt prezente in matrice
    assert len(requirements) == 21
    assert len(matrix) == 21
    assert set(matrix) == {requirement["id"] for requirement in requirements}

    #numaram cerintele pentru fiecare status
    covered_count = 0
    waived_count = 0
    uncovered_count = 0

    for requirement_id, data in matrix.items():
        if data["status"] == "COVERED":
            covered_count += 1
            assert data["verification_rows"]
            assert data["waiver_reason"] == ""
        elif data["status"] == "WAIVED":
            waived_count += 1
            assert data["waiver_reason"] == waivers[requirement_id]
        elif data["status"] == "UNCOVERED":
            uncovered_count += 1

    #verificam rezultatele asteptate pentru M2
    assert covered_count == 15
    assert waived_count == 6
    assert uncovered_count == 0
    assert uncovered == []

    #verificam daca matricea a fost exportata corect
    with open(matrix_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.DictReader(file))

    assert len(records) == 21

    for record in records:
        data = matrix[record["requirement_id"]]

        assert record["status"] == data["status"]
        assert record["waiver_reason"] == data["waiver_reason"]
        assert record["verification_rows"] == "; ".join(data["verification_rows"])

    #verificam daca raportul contine doar antetul
    with open(uncovered_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [["requirement_id"]]
