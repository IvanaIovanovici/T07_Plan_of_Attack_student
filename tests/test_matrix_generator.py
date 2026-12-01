
import csv
import json

from traceability.matrix_generator import (
    build_matrix,
    export_matrix_csv,
    generate_matrix
)


def test_single_mapping():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows)

    assert matrix == {
        "TMR-RST-01": ["TMR-VP-01"]
    }


def test_multiple_rows_per_requirement():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]},
        {"id": "TMR-VP-02", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows)

    assert matrix == {
        "TMR-RST-01": ["TMR-VP-01", "TMR-VP-02"]
    }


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

    matrix = build_matrix(requirements, rows)

    assert matrix == {
        "TMR-RST-01": ["TMR-VP-01"],
        "TMR-FUNC-01": ["TMR-VP-01"]
    }


def test_uncovered_requirement():
    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "TMR-FUNC-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]}
    ]

    matrix = build_matrix(requirements, rows)

    assert matrix["TMR-FUNC-01"] == []


def test_empty_requirements():
    matrix = build_matrix([], [])

    assert matrix == {}


def test_empty_verification_rows():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    matrix = build_matrix(requirements, [])

    assert matrix == {
        "TMR-RST-01": []
    }


def test_unknown_reference():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-99"]}
    ]

    matrix = build_matrix(requirements, rows)

    assert matrix == {
        "TMR-RST-01": []
    }


def test_export_matrix_csv(tmp_path):
    matrix = {
        "TMR-RST-01": ["TMR-VP-01", "TMR-VP-02"],
        "TMR-FUNC-01": []
    }

    output_path = tmp_path / "matrix.csv"

    export_matrix_csv(matrix, output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id", "verification_rows"],
        ["TMR-RST-01", "TMR-VP-01; TMR-VP-02"],
        ["TMR-FUNC-01", ""]
    ]


def test_generate_matrix(tmp_path):
    spec_path = tmp_path / "approved.spec.jsonl"
    vplan_path = tmp_path / "generated.vplan.jsonl"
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

    matrix = generate_matrix(
        spec_path, vplan_path, output_path
    )

    assert matrix == {
        "TMR-RST-01": ["TMR-VP-01"],
        "TMR-FUNC-01": []
    }

    assert output_path.exists()
