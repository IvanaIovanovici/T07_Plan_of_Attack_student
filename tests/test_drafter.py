import json
from pathlib import Path

import jsonschema
import pytest

from src.drafter import (
    build_prompt,
    extract_last_json_object,
    load_waivers,
    normalize_row,
)


def test_build_prompt_replaces_all_placeholders():
    template = "ID=<<ROW_ID>> SPEC=<<SPEC_ID>> IP=<<IP>> CAT=<<CATEGORY>> TXT=<<SPEC_TEXT>>"
    spec = {
        "id": "SKB-FUNC-01",
        "ip": "SKB",
        "category": "function",
        "text": "m_valid stays high until handshake.",
    }
    rendered = build_prompt(template, spec, "SKB-VP-01")
    assert rendered == (
        "ID=SKB-VP-01 SPEC=SKB-FUNC-01 IP=SKB CAT=function "
        "TXT=m_valid stays high until handshake."
    )


def test_extract_last_json_object_from_noisy_output():
    noisy = (
        'llama banner {"ignored": 1}\n'
        'some text before\n'
        '{"requirement": "Output valid stays high", "check": "assert stable"}\n'
        'trailing stats'
    )
    obj = extract_last_json_object(noisy)
    assert obj == {"requirement": "Output valid stays high", "check": "assert stable"}


def test_extract_last_json_object_raises_when_missing():
    with pytest.raises(ValueError):
        extract_last_json_object("no json object anywhere")


def test_normalize_row_sets_waiver_and_spec_refs():
    raw = {
        "requirement": "Counter loads LOAD when enabled.",
        "fault_model": "Counter ignores LOAD on enable.",
        "coverage_item": "Cover enable rising edge with non-zero LOAD.",
        "stimulus": "Write LOAD then set ENABLE.",
        "observation": "COUNT register value.",
        "check": "COUNT equals LOAD on enable.",
        "signoff": "Waived for v1.0.",
        "extra_field_ignored": "should not appear",
    }
    waiver = "Waived for TMR-Lite v1.0: counter core is not delivered in RTL."
    row = normalize_row(raw, "TMR-VP-01", "TMR-FUNC-102", waiver)

    assert row["id"] == "TMR-VP-01"
    assert row["spec_refs"] == ["TMR-FUNC-102"]
    assert row["waiver"] == waiver
    assert "extra_field_ignored" not in row


def test_normalize_row_passes_course_vplan_schema():
    schema = json.loads(
        Path("common/schema/vplan_row.schema.json").read_text(encoding="utf-8")
    )
    raw = {
        "requirement": "m_valid must be low during reset.",
        "fault_model": "m_valid stays high while rst_n is low.",
        "coverage_item": "Cover reset assertion while stalled.",
        "stimulus": "Assert rst_n low with pending beat.",
        "observation": "rst_n and m_valid.",
        "check": "m_valid == 0 while rst_n == 0.",
        "signoff": "Reset assertion passes on clean RTL.",
    }
    row = normalize_row(raw, "SKB-VP-03", "SKB-RST-01", None)
    jsonschema.validate(instance=row, schema=schema)


def test_load_waivers_missing_file_returns_empty_dict(tmp_path):
    assert load_waivers(tmp_path / "does_not_exist.json") == {}


def test_load_waivers_reads_existing_file(tmp_path):
    wf = tmp_path / "waivers.json"
    wf.write_text('{"TMR-FUNC-102": "missing counter core"}', encoding="utf-8")
    assert load_waivers(wf) == {"TMR-FUNC-102": "missing counter core"}