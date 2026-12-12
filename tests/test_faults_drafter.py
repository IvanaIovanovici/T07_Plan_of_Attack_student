import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.drafter import (
    extract_last_json_object,
    score_row_confidence,
    semantic_check_row,
)


def _valid_skb_row() -> dict:
    return {
        "id": "SKB-VP-01",
        "spec_refs": ["SKB-FUNC-01"],
        "requirement": "Once m_valid is high, it stays high until m_ready is high.",
        "fault_model": "m_valid drops before an output handshake completes",
        "coverage_item": "cp_skb_valid_hold: m_valid held high under m_ready backpressure",
        "stimulus": "drive input beat with s_valid=1 and hold m_ready=0 for 3 cycles",
        "observation": "m_valid and m_ready sampled on every rising clock edge",
        "check": "SVA assertion checking m_valid stays high while m_ready is low",
        "signoff": "all backpressure cover bins hit with zero assertion failures",
        "waiver": None,
    }


def _valid_tmr_row() -> dict:
    return {
        "id": "TMR-VP-13",
        "spec_refs": ["TMR-RST-01"],
        "requirement": "All TMR registers hold their reset values while rst_n is low.",
        "fault_model": "register retains stale value or wrong reset constant during rst_n",
        "coverage_item": "cp_tmr_reset: read every TMR register immediately after reset",
        "stimulus": "assert rst_n low, release rst_n, read all TMR registers via AXI-Lite",
        "observation": "AXI-Lite rdata and rresp on R channel",
        "check": "scoreboard compares rdata against TMR register map reset values",
        "signoff": "all reset cover bins hit and zero mismatches on clean RTL",
        "waiver": None,
    }


def test_fault_skb_row_with_tmr_axi_lite_term_rejected():
    bad = _valid_skb_row()
    bad["observation"] = "AXI-Lite R channel rdata and OKAY response"
    violations = semantic_check_row(bad, "SKB")
    assert any("AXI-Lite" in v for v in violations)
    assert any("OKAY" in v for v in violations)


def test_fault_tmr_row_with_skb_signals_rejected():
    bad = _valid_tmr_row()
    bad["check"] = "assert m_valid remains high when m_ready is low"
    violations = semantic_check_row(bad, "TMR")
    assert any("m_valid" in v for v in violations)
    assert any("m_ready" in v for v in violations)


def test_fault_wrong_ip_prefix_in_row_id_rejected():
    bad = _valid_skb_row()
    bad["id"] = "TMR-VP-01"
    violations = semantic_check_row(bad, "SKB")
    assert any("does not match expected IP prefix 'SKB-'" in v for v in violations)


def test_fault_wrong_ip_prefix_in_spec_refs_rejected():
    bad = _valid_skb_row()
    bad["spec_refs"] = ["TMR-RST-01"]
    violations = semantic_check_row(bad, "SKB")
    assert any("does not match IP 'SKB'" in v for v in violations)


def test_fault_empty_spec_refs_rejected():
    bad = _valid_tmr_row()
    bad["spec_refs"] = []
    violations = semantic_check_row(bad, "TMR")
    assert any("empty or invalid spec_refs" in v for v in violations)


def test_fault_empty_required_field_rejected():
    bad = _valid_tmr_row()
    bad["check"] = "   "
    violations = semantic_check_row(bad, "TMR")
    assert any("empty field 'check'" in v for v in violations)


def test_fault_unreplaced_placeholder_rejected():
    bad = _valid_skb_row()
    bad["stimulus"] = "<drive s_valid and m_ready backpressure>"
    violations = semantic_check_row(bad, "SKB")
    assert any("template placeholder in field 'stimulus'" in v for v in violations)


def test_fault_corrupted_model_output_without_json_raises():
    corrupted = "Loading model...\n{\"id\": \"TMR-VP-04\", \"stimulus\": \"CTRL.CTRL = 1, CTRL.CTRL = 1"
    with pytest.raises(ValueError, match="No JSON object found"):
        extract_last_json_object(corrupted)


def test_fault_inline_confidence_field_rejected_by_course_schema(tmp_path):
    bad = _valid_skb_row()
    bad["confidence"] = "high"  # forbidden by additionalProperties: false
    bad_file = tmp_path / "bad_extra_field.vplan.jsonl"
    bad_file.write_text(json.dumps(bad) + "\n", encoding="utf-8")

    proc = subprocess.run(
        [sys.executable, str(ROOT / "common" / "validate.py"), str(bad_file)],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0


def test_fault_low_confidence_fires_on_placeholder_duplicate_and_missing_signals():
    spec = {
        "id": "SKB-FUNC-01",
        "ip": "SKB",
        "category": "function",
        "text": "Once m_valid is high, it stays high until a clock edge where m_ready is high.",
    }
    weak_row = _valid_skb_row()
    weak_row["fault_model"] = "TBD"  # placeholder -> low
    weak_row["observation"] = "Look at the chip pins carefully during simulation."  # no IP/spec signal -> low
    weak_row["check"] = weak_row["stimulus"]  # duplicate of stimulus -> low

    scored = score_row_confidence(weak_row, spec, retried=False)
    assert scored["fields"]["fault_model"] == "low"
    assert scored["fields"]["observation"] == "low"
    assert scored["fields"]["check"] == "low"


def test_fault_waived_row_generic_signoff_flagged_low():
    spec = {
        "id": "TMR-FUNC-106",
        "ip": "TMR",
        "category": "function",
        "text": "When the counter reaches zero, IRQ_STAT.EXPIRE is set.",
    }
    waived_row = _valid_tmr_row()
    waived_row["id"] = "TMR-VP-04"
    waived_row["spec_refs"] = ["TMR-FUNC-106"]
    waived_row["signoff"] = "All bins hit and zero mismatches on clean RTL."
    waived_row["waiver"] = "Waived for TMR-Lite v1.0: counter core is not delivered in RTL."

    scored = score_row_confidence(waived_row, spec, retried=False)
    assert scored["fields"]["signoff"] == "low"


def test_fault_missing_model_logs_snapshot_used_and_validates(tmp_path):
    from src.run_drafter_or_snapshot import run_or_fallback

    out_vplan = tmp_path / "generated.vplan.jsonl"
    out_conf = tmp_path / "confidence.jsonl"
    out_log = tmp_path / "drafter_run.log"

    mode = run_or_fallback(
        spec_path=ROOT / "data" / "approved.spec.jsonl",
        out_path=out_vplan,
        confidence_out=out_conf,
        log_path=out_log,
        waivers_path=ROOT / "data" / "waivers.json",
        prompt_dir=ROOT / "prompts",
        model_path=tmp_path / "missing_model.gguf",
        runtime_path=tmp_path / "missing_llama.exe",
        model_md=ROOT / "docs" / "MODEL.md",
        snapshot_vplan=ROOT / "data" / "draft_m2.vplan.jsonl",
        snapshot_confidence=ROOT / "data" / "confidence_m2.jsonl",
    )
    assert mode == "SNAPSHOT"
    log_text = out_log.read_text(encoding="utf-8")
    assert "MODEL NOT RUN, snapshot used" in log_text
    assert out_vplan.exists() and len(out_vplan.read_text(encoding="utf-8").splitlines()) == 21


def test_fault_corrupted_model_sha256_refuses_live_run_and_uses_snapshot(tmp_path):
    from src.run_drafter_or_snapshot import run_or_fallback

    fake_model = tmp_path / "fake.gguf"
    fake_model.write_bytes(b"corrupted-weights-not-matching-sha256")
    fake_runtime = tmp_path / "llama-cli.exe"
    fake_runtime.write_bytes(b"fake-binary")

    out_vplan = tmp_path / "generated.vplan.jsonl"
    out_conf = tmp_path / "confidence.jsonl"
    out_log = tmp_path / "drafter_run.log"

    mode = run_or_fallback(
        spec_path=ROOT / "data" / "approved.spec.jsonl",
        out_path=out_vplan,
        confidence_out=out_conf,
        log_path=out_log,
        waivers_path=ROOT / "data" / "waivers.json",
        prompt_dir=ROOT / "prompts",
        model_path=fake_model,
        runtime_path=fake_runtime,
        model_md=ROOT / "docs" / "MODEL.md",
        snapshot_vplan=ROOT / "data" / "draft_m2.vplan.jsonl",
        snapshot_confidence=ROOT / "data" / "confidence_m2.jsonl",
    )
    assert mode == "SNAPSHOT"
    log_text = out_log.read_text(encoding="utf-8")
    assert "MODEL NOT RUN, snapshot used" in log_text
    assert "SHA-256 mismatch" in log_text
