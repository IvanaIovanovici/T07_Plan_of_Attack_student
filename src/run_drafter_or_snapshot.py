import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.drafter import compute_sha256, load_jsonl, semantic_check_row


def read_expected_sha256(model_md: Path) -> str:
    if not model_md.exists():
        raise FileNotFoundError(f"Missing model documentation file: {model_md}")
    for line in model_md.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"^\s*SHA-256:\s*([0-9a-fA-F]{64})\s*$", line)
        if m:
            return m.group(1).lower()
    raise ValueError(f"Could not find a valid 'SHA-256: <64-hex>' line in {model_md}")


def resolve_runtime(runtime_path: Path) -> Path | None:
    if runtime_path.exists():
        return runtime_path
    alt = runtime_path.with_suffix("") if runtime_path.suffix == ".exe" else runtime_path.with_suffix(".exe")
    if alt.exists():
        return alt
    return None


def run_or_fallback(
    spec_path: Path,
    out_path: Path,
    confidence_out: Path,
    log_path: Path,
    waivers_path: Path,
    prompt_dir: Path,
    model_path: Path,
    runtime_path: Path,
    model_md: Path,
    snapshot_vplan: Path,
    snapshot_confidence: Path,
) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    confidence_out.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    expected_sha = read_expected_sha256(model_md)
    found_runtime = resolve_runtime(runtime_path)

    reason = None
    actual_sha = None
    if not model_path.exists():
        reason = f"model file not found at {model_path}"
    else:
        actual_sha = compute_sha256(model_path).lower()
        if actual_sha != expected_sha:
            reason = f"SHA-256 mismatch (expected {expected_sha}, got {actual_sha})"
        elif found_runtime is None:
            reason = f"llama-cli runtime not found at {runtime_path}"

    if reason is None and found_runtime is not None:
        print(f"Model verified (SHA-256={actual_sha}) - running src/drafter.py live...")
        cmd = [
            sys.executable,
            str(ROOT / "src" / "drafter.py"),
            "--spec", str(spec_path),
            "--out", str(out_path),
            "--confidence-out", str(confidence_out),
            "--log", str(log_path),
            "--waivers", str(waivers_path),
            "--prompt-dir", str(prompt_dir),
            "--llama-cli", str(found_runtime),
            "--model", str(model_path),
        ]
        proc = subprocess.run(cmd, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"Live drafter run failed with exit code {proc.returncode}")
        return "LIVE"

    if not snapshot_vplan.exists():
        raise FileNotFoundError(f"Committed snapshot missing: {snapshot_vplan}")

    shutil.copyfile(snapshot_vplan, out_path)
    if snapshot_confidence.exists():
        shutil.copyfile(snapshot_confidence, confidence_out)

    # Verify committed snapshot passes semantic checks offline
    specs_by_id = {s["id"]: s for s in load_jsonl(spec_path)}
    rows = load_jsonl(out_path)
    violations = []
    for row in rows:
        spec_id = row.get("spec_refs", [""])[0]
        ip = specs_by_id[spec_id]["ip"] if spec_id in specs_by_id else row.get("id", "").split("-")[0]
        violations.extend(semantic_check_row(row, ip))

    if violations:
        raise ValueError(f"Committed snapshot failed semantic check: {violations}")

    lines = [
        "MODEL NOT RUN, snapshot used",
        f"REASON: {reason}",
        f"EXPECTED_SHA256: {expected_sha}",
        f"SNAPSHOT_VPLAN: {snapshot_vplan} -> {out_path} ({len(rows)} rows, 0 semantic violations)",
        f"SNAPSHOT_CONFIDENCE: {snapshot_confidence} -> {confidence_out}",
    ]
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return "SNAPSHOT"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify model SHA-256 and run drafter live, or fall back to committed snapshot."
    )
    parser.add_argument("--spec", type=Path, default=Path("data/approved.spec.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("results/generated.vplan.jsonl"))
    parser.add_argument("--confidence-out", type=Path, default=Path("results/confidence.jsonl"))
    parser.add_argument("--log", type=Path, default=Path("logs/drafter_run.log"))
    parser.add_argument("--waivers", type=Path, default=Path("data/waivers.json"))
    parser.add_argument("--prompt-dir", type=Path, default=Path("prompts"))
    parser.add_argument("--model", type=Path, default=Path("models/qwen2.5-1.5b-instruct-q4_k_m.gguf"))
    parser.add_argument("--llama-cli", type=Path, default=Path("tools/llama/llama-cli.exe"))
    parser.add_argument("--model-md", type=Path, default=Path("docs/MODEL.md"))
    parser.add_argument("--snapshot-vplan", type=Path, default=Path("data/draft_m2.vplan.jsonl"))
    parser.add_argument("--snapshot-confidence", type=Path, default=Path("data/confidence_m2.jsonl"))
    args = parser.parse_args()

    run_or_fallback(
        spec_path=args.spec,
        out_path=args.out,
        confidence_out=args.confidence_out,
        log_path=args.log,
        waivers_path=args.waivers,
        prompt_dir=args.prompt_dir,
        model_path=args.model,
        runtime_path=args.llama_cli,
        model_md=args.model_md,
        snapshot_vplan=args.snapshot_vplan,
        snapshot_confidence=args.snapshot_confidence,
    )


if __name__ == "__main__":
    main()
