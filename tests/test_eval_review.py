"""Unit and integration tests for the Member C review pack and evaluation."""
import csv
import json
import math
from pathlib import Path

import pytest

from src.build_review_pack import build
from src.eval_review import main as eval_main
from src.review_common import (
    REVIEW_FIELDS,
    SHEET_COLUMNS,
    auroc,
    bootstrap_auroc_ci,
    cohen_kappa,
    edit_ratio,
    normalize,
    precision_recall,
    read_csv,
    write_csv,
)
from src.simulate_review import simulate

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- fixtures

def _row(rid, spec, text="x", waiver=None):
    return {"id": rid, "spec_refs": [spec],
            "requirement": f"{text} requirement for {spec} is restated clearly",
            "fault_model": f"{text} bug where the output is wrong",
            "coverage_item": f"cp_{text}_bins all hit",
            "stimulus": f"drive {text} sequence with random data",
            "observation": f"observe {text} output signal at clock edge",
            "check": f"assert {text} output matches the reference model",
            "signoff": "all bins hit and zero check failures",
            "waiver": waiver}


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


@pytest.fixture
def mini(tmp_path):
    """Two requirements, v1 + v2 rows, confidence sidecar, generated pack."""
    specs = [
        {"id": "SKB-FUNC-01", "ip": "SKB", "text": "m_valid stays high until handshake."},
        {"id": "SKB-RST-01", "ip": "SKB", "text": "m_valid is low during reset."},
    ]
    v2 = [_row("SKB-VP-01", "SKB-FUNC-01", "v2a"), _row("SKB-VP-02", "SKB-RST-01", "v2b")]
    v1 = [_row("SKB-VP-01", "SKB-FUNC-01", "v1a"), _row("SKB-VP-02", "SKB-RST-01", "v1b")]
    conf = [
        {"id": "SKB-VP-01", "fields": {f: "high" for f in REVIEW_FIELDS[:-1]},
         "reasons": {f: "grounded_in_spec_and_ip_vocab" for f in REVIEW_FIELDS[:-1]}},
        {"id": "SKB-VP-02", "fields": {**{f: "high" for f in REVIEW_FIELDS[:-1]}, "check": "low"},
         "reasons": {f: "r" for f in REVIEW_FIELDS[:-1]}},
    ]
    p = {k: tmp_path / k for k in ("spec.jsonl", "v2.vplan.jsonl", "v1.vplan.jsonl", "conf.jsonl")}
    _write_jsonl(p["spec.jsonl"], specs)
    _write_jsonl(p["v2.vplan.jsonl"], v2)
    _write_jsonl(p["v1.vplan.jsonl"], v1)
    _write_jsonl(p["conf.jsonl"], conf)
    out = tmp_path / "review"
    build([p["spec.jsonl"]], p["v2.vplan.jsonl"], p["v1.vplan.jsonl"], out, seed=1)
    return {"dir": tmp_path, "paths": p, "out": out}


def _eval(mini, review_rows, *extra):
    review = mini["out"] / "review_m2.csv"
    write_csv(review, SHEET_COLUMNS, review_rows)
    p = mini["paths"]
    args = ["--spec", str(p["spec.jsonl"]), "--v2", str(p["v2.vplan.jsonl"]),
            "--baseline", str(p["v1.vplan.jsonl"]), "--confidence", str(p["conf.jsonl"]),
            "--gold", "", "--matrix", str(mini["dir"] / "none.csv"),
            "--log-v1", "", "--log-v2", "",
            "--review", str(review), "--key", str(mini["out"] / "m2_review_key.csv"),
            "--second", "", "--out-dir", str(mini["dir"] / "res"), "--log", "",
            "--boot", "200", *extra]
    return eval_main(args)


def _sheet(mini):
    return read_csv(mini["out"] / "m2_review_sheet.csv")


def _key(mini):
    return {k["item"]: k for k in read_csv(mini["out"] / "m2_review_key.csv")}


def _metric(mini, section, version, field, metric):
    for r in read_csv(mini["dir"] / "res" / "eval_m2.csv"):
        if (r["section"], r["version"], r["field"], r["metric"]) == (section, version, field, metric):
            return r["value"]
    raise KeyError((section, version, field, metric))


def _all_accepted(mini):
    rows = _sheet(mini)
    for r in rows:
        r["row_status"] = "accepted"
    return rows


# ------------------------------------------------------------ statistics

def test_auroc_perfect_random_and_inverse():
    assert auroc([0, 0, 1, 1], [0, 0, 2, 2]) == 1.0
    assert auroc([0, 0, 1, 1], [2, 2, 0, 0]) == 0.0
    assert auroc([0, 1, 0, 1], [1, 1, 1, 1]) == 0.5
    assert math.isnan(auroc([1, 1], [0, 2]))


def test_bootstrap_ci_contains_point_estimate():
    y = [0] * 10 + [1] * 10
    s = [0] * 8 + [2] * 2 + [2] * 7 + [0] * 3
    a = auroc(y, s)
    lo, hi = bootstrap_auroc_ci(y, s, n_boot=500, seed=3)
    assert lo <= a <= hi


def test_cohen_kappa_known_values():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == 0.0


def test_precision_recall():
    p, r, tp, fp, fn = precision_recall([1, 1, 0, 0], [True, False, True, False])
    assert (p, r, tp, fp, fn) == (0.5, 0.5, 1, 1, 1)


def test_normalization_ignores_case_whitespace_punctuation():
    assert normalize("  Assert  m_valid==1. ") == normalize("assert m_valid 1")
    assert edit_ratio("cover all bins", "Cover all bins.") == 0.0
    assert edit_ratio("a b c d", "a b c e") == 0.25


# ------------------------------------------------------------ review pack

def test_pack_mixes_versions_and_hides_identity(mini):
    sheet, key = _sheet(mini), _key(mini)
    assert len(sheet) == 4
    assert sorted(k["version"] for k in key.values()) == ["v1", "v1", "v2", "v2"]
    text = (mini["out"] / "m2_review_sheet.csv").read_text(encoding="utf-8-sig")
    text += (mini["out"] / "m2_review_pack.md").read_text(encoding="utf-8")
    assert "SKB-VP-" not in text  # no row ids
    header = text.splitlines()[0]
    for leak in ("flag", "confidence", "version", "row_id"):
        assert leak not in header, leak


def test_pack_is_deterministic_for_a_seed(mini, tmp_path):
    p = mini["paths"]
    other = tmp_path / "again"
    build([p["spec.jsonl"]], p["v2.vplan.jsonl"], p["v1.vplan.jsonl"], other, seed=1)
    assert (other / "m2_review_key.csv").read_text() == (mini["out"] / "m2_review_key.csv").read_text()


def test_real_repo_pack_has_42_items_and_no_flags(tmp_path):
    n, pilot = build([ROOT / "data/approved.spec.jsonl", ROOT / "data/seed/hand_labelled.spec.jsonl"],
                     ROOT / "data/draft_m2.vplan.jsonl", ROOT / "data/baseline_v1_m2.vplan.jsonl",
                     tmp_path, seed=2026,
                     pilot_paths=[("gold", ROOT / "data/seed/hand_labelled.vplan.jsonl"),
                                  ("m1", ROOT / "data/draft_m1.vplan.jsonl")])
    assert (n, pilot) == (42, 6)
    header = (tmp_path / "m2_review_sheet.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    assert "flag" not in header and "version" not in header and "row_id" not in header


# ------------------------------------------------------------ evaluation

def test_all_accepted_gives_full_acceptance(mini):
    assert _eval(mini, _all_accepted(mini)) == 0
    assert float(_metric(mini, "acceptance", "v2", "", "accept_rate_declared")) == 1.0
    assert float(_metric(mini, "edit_rate", "v2", "check", "edit_rate")) == 0.0


def test_edit_detected_by_diff_and_counted_per_field(mini):
    rows, key = _all_accepted(mini), _key(mini)
    for r in rows:
        if key[r["item"]]["version"] == "v2" and key[r["item"]]["row_id"] == "SKB-VP-02":
            r["check_text"] = "assert m_valid == 0 whenever rst_n is low"
            r["row_status"] = "major_edit"
    assert _eval(mini, rows) == 0
    assert float(_metric(mini, "edit_rate", "v2", "check", "edit_rate")) == 0.5
    assert float(_metric(mini, "acceptance", "v2", "", "accept_rate_declared")) == 0.5
    # the only "low" flag sits on the only edited field -> perfect precision and recall
    assert float(_metric(mini, "flags", "v2", "ALL", "precision_low")) == 1.0
    assert float(_metric(mini, "flags", "v2", "ALL", "recall_low")) == 1.0


def test_whitespace_or_case_change_is_not_an_edit(mini):
    rows = _all_accepted(mini)
    rows[0]["stimulus_text"] = "  " + rows[0]["stimulus_text"].upper() + " "
    assert _eval(mini, rows) == 0
    log = (mini["dir"] / "res" / "eval_m2.md").read_text()
    assert "Consistency warnings (0)" in log


def test_review_pending_runs_automatic_part_only(mini, tmp_path):
    p = mini["paths"]
    rc = eval_main(["--spec", str(p["spec.jsonl"]), "--v2", str(p["v2.vplan.jsonl"]),
                    "--baseline", str(p["v1.vplan.jsonl"]), "--gold", "", "--matrix", "",
                    "--log-v1", "", "--log-v2", "", "--review", str(tmp_path / "missing.csv"),
                    "--out-dir", str(tmp_path / "res"), "--log", ""])
    assert rc == 0
    report = (tmp_path / "res" / "eval_m2.md").read_text()
    assert "Part A" in report and "Pending" in report


def test_partial_review_allowed_only_with_flag(mini):
    rows = _all_accepted(mini)
    rows[0]["row_status"] = ""
    assert _eval(mini, rows) == 1
    assert _eval(mini, rows, "--allow-partial") == 0


def test_second_reviewer_kappa(mini):
    rows = _all_accepted(mini)
    write_csv(mini["dir"] / "second.csv", SHEET_COLUMNS, rows)
    review = mini["out"] / "review_m2.csv"
    write_csv(review, SHEET_COLUMNS, rows)
    p = mini["paths"]
    eval_main(["--spec", str(p["spec.jsonl"]), "--v2", str(p["v2.vplan.jsonl"]),
               "--baseline", str(p["v1.vplan.jsonl"]), "--confidence", str(p["conf.jsonl"]),
               "--gold", "", "--matrix", "", "--log-v1", "", "--log-v2", "",
               "--review", str(review), "--key", str(mini["out"] / "m2_review_key.csv"),
               "--second", str(mini["dir"] / "second.csv"), "--out-dir", str(mini["dir"] / "res"),
               "--log", "", "--boot", "50"])
    assert float(_metric(mini, "agreement", "", "", "row_status_raw_agreement")) == 1.0


def test_simulated_review_runs_end_to_end_on_repo_data(tmp_path):
    build([ROOT / "data/approved.spec.jsonl"], ROOT / "data/draft_m2.vplan.jsonl",
          ROOT / "data/baseline_v1_m2.vplan.jsonl", tmp_path, seed=2026)
    conf = {json.loads(l)["id"]: json.loads(l)
            for l in (ROOT / "data/confidence_m2.jsonl").read_text(encoding="utf-8-sig").splitlines() if l.strip()}
    rows = simulate(read_csv(tmp_path / "m2_review_sheet.csv"), read_csv(tmp_path / "m2_review_key.csv"), conf, seed=0)
    write_csv(tmp_path / "SIMULATED_review_m2.csv", SHEET_COLUMNS, rows)
    rc = eval_main(["--spec", str(ROOT / "data/approved.spec.jsonl"),
                    "--v2", str(ROOT / "data/draft_m2.vplan.jsonl"),
                    "--baseline", str(ROOT / "data/baseline_v1_m2.vplan.jsonl"),
                    "--confidence", str(ROOT / "data/confidence_m2.jsonl"),
                    "--gold", str(ROOT / "data/seed/hand_labelled.vplan.jsonl"),
                    "--matrix", str(ROOT / "results/matrix_m2.csv"),
                    "--log-v1", str(ROOT / "logs/baseline_v1_m2.log"), "--log-v2", str(ROOT / "logs/drafter_m2.log"),
                    "--review", str(tmp_path / "SIMULATED_review_m2.csv"),
                    "--key", str(tmp_path / "m2_review_key.csv"), "--second", "",
                    "--out-dir", str(tmp_path / "res"), "--log", "", "--boot", "200"])
    assert rc == 0
    for name in ("eval_m2.csv", "eval_m2.md", "eval_m2_items.csv", "eval_m2_fields.csv"):
        assert (tmp_path / "res" / name).exists()
    items = read_csv(tmp_path / "res" / "eval_m2_items.csv")
    assert len(items) == 42
