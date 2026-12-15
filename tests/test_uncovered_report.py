import csv
import json

from traceability.uncovered_report import (
    find_uncovered_requirements,
    export_uncovered_csv,
    generate_uncovered_report
)


#testam identificarea unei singure cerinte neacoperite
def test_single_uncovered_requirement():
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
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == ["TMR-FUNC-01"]


#testam identificarea mai multor cerinte neacoperite
def test_multiple_uncovered_requirements():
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
        "SKB-FUNC-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "TMR-FUNC-01",
        "SKB-FUNC-01"
    ]


#testam daca lista este goala atunci cand toate cerintele sunt acoperite
def test_all_requirements_associated():
    matrix = {
        "TMR-RST-01": {
            "verification_rows": ["TMR-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        },
        "SKB-FUNC-01": {
            "verification_rows": ["SKB-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == []


#testam daca toate cerintele sunt identificate atunci cand niciuna nu este acoperita
def test_all_requirements_uncovered():
    matrix = {
        "TMR-RST-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        },
        "SKB-FUNC-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "TMR-RST-01",
        "SKB-FUNC-01"
    ]


#testam daca o cerinta cu waiver aprobat este exclusa din raport chiar daca nu are randuri de verificare
def test_waived_requirement_excluded():
    matrix = {
        "TMR-FUNC-102": {
            "verification_rows": [],
            "status": "WAIVED",
            "waiver_reason": "Counter core not delivered"
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == []


#testam daca sunt raportate doar cerintele neacoperite atunci cand avem toate cele trei statusuri
def test_mixed_statuses():
    matrix = {
        "TMR-RST-01": {
            "verification_rows": ["TMR-VP-01"],
            "status": "COVERED",
            "waiver_reason": ""
        },
        "TMR-FUNC-102": {
            "verification_rows": ["TMR-VP-02"],
            "status": "WAIVED",
            "waiver_reason": "Counter core not delivered"
        },
        "SKB-FUNC-01": {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        }
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == ["SKB-FUNC-01"]


#testam daca o matrice goala returneaza o lista goala
def test_empty_matrix():
    uncovered = find_uncovered_requirements({})

    assert uncovered == []


#testam daca cerintele neacoperite sunt exportate corect in fisierul csv
def test_export_uncovered_csv(tmp_path):
    uncovered = [
        "TMR-FUNC-01",
        "SKB-FUNC-01"
    ]

    output_path = tmp_path / "uncovered.csv"

    export_uncovered_csv(uncovered, output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"],
        ["TMR-FUNC-01"],
        ["SKB-FUNC-01"]
    ]


#testam daca fisierul csv contine doar antetul atunci cand nu avem cerinte neacoperite
def test_export_empty_uncovered_csv(tmp_path):
    output_path = tmp_path / "uncovered.csv"

    export_uncovered_csv([], output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"]
    ]


#testam intregul proces de generare a raportului folosind cerintele, planul de verificare si waiver-urile
def test_generate_uncovered_report(tmp_path):
    spec_path = tmp_path / "approved.spec.jsonl"
    vplan_path = tmp_path / "generated.vplan.jsonl"
    waivers_path = tmp_path / "waivers.json"
    output_path = tmp_path / "uncovered.csv"

    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"},
        {"id": "SKB-FUNC-01"},
        {"id": "TMR-FUNC-102"}
    ]

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-RST-01"]
        }
    ]

    waivers = {
        "TMR-FUNC-102": "Counter core not delivered"
    }

    with open(spec_path, "w", encoding="utf-8") as file:
        for requirement in requirements:
            file.write(json.dumps(requirement) + "\n")

    with open(vplan_path, "w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row) + "\n")

    with open(waivers_path, "w", encoding="utf-8") as file:
        json.dump(waivers, file)

    uncovered = generate_uncovered_report(
        spec_path, vplan_path, waivers_path, output_path
    )

    assert uncovered == [
        "TMR-FUNC-01",
        "SKB-FUNC-01"
    ]

    assert output_path.exists()

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"],
        ["TMR-FUNC-01"],
        ["SKB-FUNC-01"]
    ]
