"""Fault-injection tests for the Member C evaluation: every check must fire."""
import json

import pytest

from src.build_review_pack import build
from src.eval_review import duplicate_fields, label_review, load_review, schema_errors, semantic_violations
from src.review_common import SHEET_COLUMNS, ReviewError, read_csv, write_csv
from tests.test_eval_review import _all_accepted, _eval, _key, _row, _write_jsonl, mini  # noqa: F401


def _labelled(mini, rows):
    """Run only the diff/consistency step and return its warnings."""
    from src.review_common import index_by_id, load_jsonl
    p = mini["paths"]
    originals = {"v2": index_by_id(load_jsonl(p["v2.vplan.jsonl"])),
                 "v1": index_by_id(load_jsonl(p["v1.vplan.jsonl"]))}
    key = _key(mini)
    review = {r["item"]: r for r in rows}
    _, _, warnings = label_review(review, key, originals, 0.3)
    return warnings


# ----------------------------------------------------- malformed review sheet

def test_unknown_item_is_rejected(mini):
    rows = _all_accepted(mini)
    rows[0]["item"] = "R99"
    assert _eval(mini, rows) == 1


def test_duplicate_item_is_rejected(mini):
    rows = _all_accepted(mini)
    rows[1]["item"] = rows[0]["item"]
    assert _eval(mini, rows) == 1


def test_invalid_row_status_is_rejected(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "looks ok"
    assert _eval(mini, rows) == 1


def test_missing_item_is_rejected(mini):
    rows = _all_accepted(mini)[:-1]
    assert _eval(mini, rows) == 1


def test_missing_column_is_rejected(mini, tmp_path):
    rows = _all_accepted(mini)
    cols = [c for c in SHEET_COLUMNS if c != "check_text"]
    write_csv(tmp_path / "bad.csv", cols, rows)
    with pytest.raises(ReviewError, match="missing columns"):
        load_review(tmp_path / "bad.csv", _key(mini), False, "bad")


def test_empty_sheet_is_rejected(mini, tmp_path):
    write_csv(tmp_path / "empty.csv", SHEET_COLUMNS, [])
    with pytest.raises(ReviewError, match="empty"):
        load_review(tmp_path / "empty.csv", _key(mini), False, "empty")


def test_key_pointing_to_unknown_row_is_rejected(mini):
    key_path = mini["out"] / "m2_review_key.csv"
    key = read_csv(key_path)
    key[0]["row_id"] = "SKB-VP-77"
    write_csv(key_path, list(key[0].keys()), key)
    assert _eval(mini, _all_accepted(mini)) == 1


def test_status_variants_are_normalized(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "Minor-Edit"
    rows[0]["stimulus_text"] = rows[0]["stimulus_text"] + " twice"
    assert _eval(mini, rows) == 0


# ------------------------------------------------ verdict/edit consistency

def test_accepted_with_edit_fires(mini):
    rows = _all_accepted(mini)
    rows[0]["coverage_item_text"] = "cover something else entirely"
    assert any("'accepted' but fields changed" in w for w in _labelled(mini, rows))


def test_edit_status_without_edit_fires(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "major_edit"
    assert any("no field text changed" in w for w in _labelled(mini, rows))


def test_minor_edit_on_meaning_field_fires(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "minor_edit"
    rows[0]["check_text"] = rows[0]["check_text"] + " always"
    assert any("meaning fields changed" in w for w in _labelled(mini, rows))


def test_minor_edit_with_large_rewrite_fires(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "minor_edit"
    rows[0]["stimulus_text"] = "completely different sequence of writes and reads here"
    assert any("changed by more than 2 words" in w for w in _labelled(mini, rows))


def test_rejected_with_rewrite_fires(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "rejected"
    rows[0]["requirement_text"] = "new requirement"
    assert any("'rejected' but fields were rewritten" in w for w in _labelled(mini, rows))


def test_small_minor_edit_does_not_fire(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = "minor_edit"
    rows[0]["stimulus_text"] = rows[0]["stimulus_text"].replace("random", "randomized")
    assert _labelled(mini, rows) == []


# ----------------------------------------------------- automatic checks

def test_schema_check_fires_on_missing_field_and_bad_id():
    bad = _row("SKB-VP-01", "SKB-FUNC-01")
    del bad["check"]
    worse = _row("skb_vp_1", "SKB-FUNC-01")
    errs = schema_errors([bad, worse, _row("SKB-VP-03", "SKB-FUNC-01")])
    assert set(errs) == {"SKB-VP-01", "skb_vp_1"}


def test_cross_ip_leak_fires():
    leaky = _row("SKB-VP-01", "SKB-FUNC-01")
    leaky["observation"] = "read IRQ_STAT over AXI-Lite"
    v = semantic_violations([leaky], {"SKB-FUNC-01": {"ip": "SKB"}})
    assert any(x.startswith("Cross-IP") for x in v["SKB-VP-01"])


def test_duplicate_field_fires():
    r = _row("SKB-VP-01", "SKB-FUNC-01")
    r["observation"] = r["stimulus"]
    assert duplicate_fields(r) == 1


def test_missing_confidence_record_is_reported(mini):
    _write_jsonl(mini["paths"]["conf.jsonl"], [{"id": "SKB-VP-01", "fields": {}, "reasons": {}}])
    assert _eval(mini, _all_accepted(mini)) == 0
    report = (mini["dir"] / "res" / "eval_m2.md").read_text()
    assert "no confidence record for v2 row 'SKB-VP-02'" in report


def test_pack_rejects_row_with_unknown_spec(tmp_path):
    _write_jsonl(tmp_path / "s.jsonl", [{"id": "SKB-FUNC-01", "ip": "SKB", "text": "t"}])
    _write_jsonl(tmp_path / "v2.vplan.jsonl", [_row("SKB-VP-01", "SKB-FUNC-99")])
    with pytest.raises(ReviewError, match="unknown spec"):
        build([tmp_path / "s.jsonl"], tmp_path / "v2.vplan.jsonl", None, tmp_path / "o", 1, (), False)


def test_pack_rejects_duplicate_row_ids(tmp_path):
    _write_jsonl(tmp_path / "s.jsonl", [{"id": "SKB-FUNC-01", "ip": "SKB", "text": "t"}])
    _write_jsonl(tmp_path / "v2.vplan.jsonl", [_row("SKB-VP-01", "SKB-FUNC-01")] * 2)
    with pytest.raises(ReviewError, match="duplicate id"):
        build([tmp_path / "s.jsonl"], tmp_path / "v2.vplan.jsonl", None, tmp_path / "o", 1, (), False)


def test_calibration_needs_a_visible_gap(mini):
    """Equal edit rates for two flag levels must not count as calibrated."""
    from src.review_common import index_by_id, load_jsonl  # noqa: F401
    rows = _all_accepted(mini)
    key = _key(mini)
    # edit one high field in each v2 row and the low 'check' field: high and low rates end up close
    for r in rows:
        if key[r["item"]]["version"] == "v2":
            r["stimulus_text"] = "completely different stimulus text here"
            r["row_status"] = "major_edit"
    assert _eval(mini, rows) == 0
    report = (mini["dir"] / "res" / "eval_m2.md").read_text()
    assert "Calibration (low > medium > high, each by at least 5%): **no**" in report
