import pytest
from traceability.jsonl_reader import read_jsonl


def test_instructor_example():
    records = read_jsonl("seed/one_example.vplan.jsonl")

    assert len(records) == 1
    assert records[0]["id"] == "TMR-VP-01"
    assert records[0]["spec_refs"] == ["TMR-RST-01"]
    assert records[0]["waiver"] is None

def test_read_multiple_records(tmp_path):
    file_path = tmp_path / "test.jsonl"

    file_path.write_text(
        '{"id": "TMR-RST-01"}\n'
        '{"id": "TMR-REG-02"}\n',
        encoding="utf-8"
    )

    records = read_jsonl(file_path)

    assert len(records) == 2
    assert records[0]["id"] == "TMR-RST-01"
    assert records[1]["id"] == "TMR-REG-02"

def test_skip_empty_lines(tmp_path):
    file_path = tmp_path / "test.jsonl"

    file_path.write_text(
        '{"id": "TMR-RST-01"}\n'
        '\n'
        '   \n'
        '{"id": "TMR-REG-02"}\n',
        encoding="utf-8"
    )

    records = read_jsonl(file_path)

    assert len(records) == 2

def test_empty_file(tmp_path):
    file_path = tmp_path / "empty.jsonl"

    file_path.write_text("", encoding="utf-8")

    records = read_jsonl(file_path)

    assert records == []

def test_missing_file(tmp_path):
    file_path = tmp_path / "missing.jsonl"

    with pytest.raises(FileNotFoundError):
        read_jsonl(file_path)

def test_invalid_json(tmp_path):
    file_path = tmp_path / "invalid.jsonl"

    file_path.write_text(
        '{"id": "TMR-RST-01"}\n'
        '{"id": }\n',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="line 2"):
        read_jsonl(file_path)

def test_invalid_record_type(tmp_path):
    file_path = tmp_path / "invalid_type.jsonl"

    file_path.write_text(
        '[1, 2, 3]\n',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Expected a JSON object"):
        read_jsonl(file_path)