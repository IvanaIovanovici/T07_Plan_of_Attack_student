
import csv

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


def test_read_reference_examples():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    assert len(requirements) == 3
    assert len(rows) == 3


def test_reference_traceability_matrix():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows)

    assert matrix == {
        "SKB-FUNC-01": ["SKB-VP-01"],
        "SKB-FUNC-02": ["SKB-VP-02"],
        "SKB-RST-01": ["SKB-VP-03"]
    }


def test_reference_no_uncovered_requirements():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows)
    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == []


def test_reference_missing_verification_row():
    requirements = read_jsonl(SPEC_PATH)
    rows = read_jsonl(VPLAN_PATH)

    matrix = build_matrix(requirements, rows[:-1])
    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == ["SKB-RST-01"]


def test_reference_no_verification_rows():
    requirements = read_jsonl(SPEC_PATH)

    matrix = build_matrix(requirements, [])
    uncovered = find_uncovered_requirements(matrix)

    assert uncovered == [
        "SKB-FUNC-01",
        "SKB-FUNC-02",
        "SKB-RST-01"
    ]


def test_reference_matrix_csv(tmp_path):
    output_path = tmp_path / "traceability_matrix.csv"

    generate_matrix(SPEC_PATH, VPLAN_PATH, output_path)

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id", "verification_rows"],
        ["SKB-FUNC-01", "SKB-VP-01"],
        ["SKB-FUNC-02", "SKB-VP-02"],
        ["SKB-RST-01", "SKB-VP-03"]
    ]


def test_reference_uncovered_csv(tmp_path):
    output_path = tmp_path / "uncovered_requirements.csv"

    uncovered = generate_uncovered_report(
        SPEC_PATH, VPLAN_PATH, output_path
    )

    assert uncovered == []

    with open(output_path, "r", encoding="utf-8",
              newline="") as file:
        records = list(csv.reader(file))

    assert records == [
        ["requirement_id"]
    ]
