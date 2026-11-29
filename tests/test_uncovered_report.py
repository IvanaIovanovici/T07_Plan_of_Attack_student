
import csv
import json

from traceability.uncovered_report import (
    find_uncovered_requirements,
    export_uncovered_csv,
    generate_uncovered_report
)


def test_single_uncovered_requirement():
    matrix = {
        "TMR-RST-01": ["TMR-VP-01"],
        "TMR-FUNC-01": []
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == ["TMR-FUNC-01"]


def test_multiple_uncovered_requirements():
    matrix = {
        "TMR-RST-01": ["TMR-VP-01"],
        "TMR-FUNC-01": [],
        "SKB-FUNC-01": []
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "TMR-FUNC-01",
        "SKB-FUNC-01"
    ]


def test_all_requirements_associated():
    matrix = {
        "TMR-RST-01": ["TMR-VP-01"],
        "SKB-FUNC-01": ["SKB-VP-01"]
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == []


def test_all_requirements_uncovered():
    matrix = {
        "TMR-RST-01": [],
        "SKB-FUNC-01": []
    }

    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "TMR-RST-01",
        "SKB-FUNC-01"
    ]


def test_empty_matrix():
    uncovered = find_uncovered_requirements({})

    assert uncovered == []


def test_export_uncovered_csv(tmp_path):
    uncovered = [
        "TMR-FUNC-01",
        "SKB-FUNC-01"
    ]

    output_path = tmp_path / "uncovered_requirements.csv"

    export_uncovered_csv(uncovered, output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"],
        ["TMR-FUNC-01"],
        ["SKB-FUNC-01"]
    ]


def test_export_empty_uncovered_csv(tmp_path):
    output_path = tmp_path / "uncovered_requirements.csv"

    export_uncovered_csv([], output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"]
    ]


def test_generate_uncovered_report(tmp_path):
    spec_path = tmp_path / "approved.spec.jsonl"
    vplan_path = tmp_path / "generated.vplan.jsonl"
    output_path = tmp_path / "uncovered_requirements.csv"

    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"},
        {"id": "SKB-FUNC-01"}
    ]

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-RST-01"]
        }
    ]

    with open(spec_path, "w", encoding="utf-8") as file:
        for requirement in requirements:
            file.write(json.dumps(requirement) + "\n")

    with open(vplan_path, "w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row) + "\n")

    uncovered = generate_uncovered_report(
        spec_path, vplan_path, output_path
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
