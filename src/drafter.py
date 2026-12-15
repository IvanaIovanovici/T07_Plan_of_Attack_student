import argparse
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

STRING_FIELDS = [
    "requirement",
    "fault_model",
    "coverage_item",
    "stimulus",
    "observation",
    "check",
    "signoff",
]

FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "requirement": ("requirement", "req", "description"),
    "fault_model": ("fault_model", "fault_models", "fault", "bug_model"),
    "coverage_item": ("coverage_item", "coverage_items", "coverage", "coverpoint", "cover_item"),
    "stimulus": ("stimulus", "stimuli", "sequence", "test_stimulus"),
    "observation": ("observation", "observations", "observe", "observability"),
    "check": ("check", "checks", "checker", "assertion"),
    "signoff": ("signoff", "sign_off", "sign-off", "closure"),
}

FORBIDDEN_BY_IP: dict[str, list[tuple[str, str]]] = {
    "SKB": [
        ("AXI-Lite", r"\baxi[- ]?lite\b"),
        ("TMR", r"\btmr\b"),
        ("CTRL", r"\bctrl(?:\.[a-z0-9_]+)?\b"),
        ("LOAD.VALUE", r"\bload\.value\b|\bload\s+register\b"),
        ("PRESCALE", r"\bprescale(?:\.[a-z0-9_]+)?\b"),
        ("IRQ_STAT", r"\birq_stat(?:\.[a-z0-9_]+)?\b"),
        ("IRQ_EN", r"\birq_en\b"),
        ("STATUS.IDLE", r"\bstatus\.idle\b"),
        ("SLVERR", r"\bslverr\b"),
        ("OKAY", r"\bokay\b"),
        ("rdata", r"\brdata\b"),
        ("wdata", r"\bwdata\b"),
        ("byte strobe", r"\bbyte strobes?\b"),
        ("register map", r"\bregister map\b"),
        ("timer counter", r"\b(?:timer\s+counter|prescaled\s+counter|counter\s+core|counter\s+decrements?)\b"),
        ("kills M1/H3 boilerplate", r"\bkills\s+m\d+\b|\bh3\b"),
    ],
    "TMR": [
        ("SKB", r"\bskb\b"),
        ("skid buffer", r"\bskid[- ]?buffer\b"),
        ("m_valid", r"\bm_valid\b"),
        ("m_ready", r"\bm_ready\b"),
        ("m_data", r"\bm_data\b"),
        ("m_last", r"\bm_last\b"),
        ("s_valid", r"\bs_valid\b"),
        ("s_ready", r"\bs_ready\b"),
        ("s_data", r"\bs_data\b"),
        ("s_last", r"\bs_last\b"),
        ("beat", r"\b(?:input|output|two)\s+beats?\b"),
    ],
}

IP_VOCAB: dict[str, set[str]] = {
    "TMR": {
        "axi", "axi-lite", "ctrl", "load", "prescale", "irq", "irq_stat",
        "irq_en", "status", "rst_n", "okay", "slverr", "rdata", "wdata",
        "wstrb", "rresp", "bresp", "strobe", "strobes", "register",
        "registers", "counter", "reset", "address", "unmapped", "read-only",
        "zero", "div", "periodic", "idle", "expire",
    },
    "SKB": {
        "s_valid", "s_ready", "s_data", "s_last", "m_valid", "m_ready",
        "m_data", "m_last", "rst_n", "handshake", "beat", "beats", "buffer",
        "backpressure", "empty", "full", "reset", "order", "stream",
        "valid", "ready", "clock",
    },
}

GENERIC_PLACEHOLDERS = {"tbd", "n/a", "none", "todo", "x", "test", "check"}


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_waivers(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_prompt(template: str, spec: dict, row_id: str) -> str:
    return (
        template.replace("<<ROW_ID>>", row_id)
        .replace("<<SPEC_ID>>", spec["id"])
        .replace("<<IP>>", spec["ip"])
        .replace("<<CATEGORY>>", spec["category"])
        .replace("<<SPEC_TEXT>>", spec["text"])
    )


def select_prompt_template(
    spec: dict, prompt_path: Path, prompt_dir: Path | None
) -> tuple[str, Path]:
    if prompt_dir is not None:
        ip_lower = spec["ip"].strip().lower()
        candidate = prompt_dir / f"drafter_v2_{ip_lower}.txt"
        if candidate.exists():
            return candidate.read_text(encoding="utf-8-sig"), candidate
    return prompt_path.read_text(encoding="utf-8-sig"), prompt_path


def extract_last_json_object(text: str) -> dict:
    decoder = json.JSONDecoder()
    found = []
    idx = 0
    while idx < len(text):
        start = text.find("{", idx)
        if start == -1:
            break
        try:
            obj, end = decoder.raw_decode(text, start)
            if isinstance(obj, dict):
                found.append(obj)
            idx = end
        except json.JSONDecodeError:
            idx = start + 1

    if not found:
        raise ValueError(f"No JSON object found in model output:\n{text}")

    vplan_like = [
        obj for obj in found
        if sum(1 for k in STRING_FIELDS if k in obj) >= 3 or "spec_refs" in obj
    ]
    return vplan_like[-1] if vplan_like else found[-1]


def run_llama(
    llama_cli: Path,
    model_path: Path,
    schema_path: Path,
    prompt: str,
    max_tokens: int = 500,
    repeat_penalty: float = 1.08,
    temp: float = 0.0,
    seed: int = 42,
) -> dict:
    cmd = [
        str(llama_cli),
        "-m", str(model_path),
        "-p", prompt,
        "-n", str(max_tokens),
        "-c", "2048",
        "--temp", str(temp),
        "--seed", str(seed),
        "--repeat-penalty", str(repeat_penalty),
        "--repeat-last-n", "64",
        "--single-turn",
    ]

    result = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"llama-cli failed (code {result.returncode}):\n{result.stderr}"
        )

    return extract_last_json_object(result.stdout)


def normalize_row(
    raw: dict, row_id: str, spec_id: str, waiver_reason: str | None
) -> dict:
    raw_lower = {str(k).strip().lower(): v for k, v in raw.items()}
    row = {
        "id": row_id,
        "spec_refs": [spec_id],
    }
    for field in STRING_FIELDS:
        val = ""
        for alias in FIELD_ALIASES.get(field, (field,)):
            if alias in raw and raw[alias] is not None and str(raw[alias]).strip():
                val = raw[alias]
                break
            if alias in raw_lower and raw_lower[alias] is not None and str(raw_lower[alias]).strip():
                val = raw_lower[alias]
                break
        if isinstance(val, list):
            val = "; ".join(str(x) for x in val)
        elif isinstance(val, dict):
            val = "; ".join(f"{k}: {v}" for k, v in val.items())
        elif not isinstance(val, str):
            val = str(val)
        row[field] = val.strip()
    row["waiver"] = waiver_reason
    return row


def semantic_check_row(row: dict, expected_ip: str) -> list[str]:
    """Return a list of semantic violations for a verification-plan row."""
    ip = expected_ip.strip().upper()
    violations: list[str] = []

    row_id = str(row.get("id", ""))
    if not row_id.upper().startswith(f"{ip}-"):
        violations.append(
            f"Row id '{row_id}' does not match expected IP prefix '{ip}-'"
        )

    spec_refs = row.get("spec_refs", [])
    if not isinstance(spec_refs, list) or not spec_refs:
        violations.append(f"Row '{row_id}' has empty or invalid spec_refs")
    else:
        for ref in spec_refs:
            if not str(ref).upper().startswith(f"{ip}-"):
                violations.append(
                    f"Spec ref '{ref}' in row '{row_id}' does not match IP '{ip}'"
                )

    for field in STRING_FIELDS:
        val = str(row.get(field, "")).strip()
        if not val:
            violations.append(f"Row '{row_id}' has empty field '{field}'")
        elif "<" in val and ">" in val:
            violations.append(f"Row '{row_id}' left template placeholder in field '{field}'")

    forbidden_rules = FORBIDDEN_BY_IP.get(ip, [])
    for field in STRING_FIELDS:
        val = str(row.get(field, ""))
        for label, pattern in forbidden_rules:
            if re.search(pattern, val, flags=re.IGNORECASE):
                violations.append(
                    f"Cross-IP term '{label}' found in {ip} row '{row_id}' (field '{field}')"
                )

    return violations


def _extract_spec_keywords(spec_text: str) -> set[str]:
    tokens = set(re.findall(r"[A-Za-z][A-Za-z0-9_.]*", spec_text))
    keywords: set[str] = set()
    for tok in tokens:
        if "_" in tok or "." in tok or (tok.isupper() and len(tok) >= 2):
            keywords.add(tok.lower())
            for part in re.split(r"[._]", tok):
                if len(part) >= 2:
                    keywords.add(part.lower())
    for word in ("reset", "zero", "empty", "read-only", "unmapped", "strobes", "order", "two"):
        if word in spec_text.lower():
            keywords.add(word)
    return keywords


def score_row_confidence(
    row: dict, spec: dict, retried: bool = False
) -> dict:
    """Compute per-field confidence flags (high/medium/low) for sidecar storage."""
    ip = spec["ip"].strip().upper()
    spec_kw = _extract_spec_keywords(spec["text"])
    ip_vocab = IP_VOCAB.get(ip, set())
    is_waived = row.get("waiver") is not None

    field_flags: dict[str, str] = {}
    field_reasons: dict[str, str] = {}
    seen_values: dict[str, str] = {}

    for field in STRING_FIELDS:
        val = str(row.get(field, "")).strip()
        val_low = val.lower()
        words = set(re.findall(r"[a-z0-9_.-]+", val_low))

        spec_hits = sum(1 for kw in spec_kw if kw in val_low)
        ip_hits = len(words & ip_vocab)

        if len(val) < 18 or val_low in GENERIC_PLACEHOLDERS:
            flag, reason = "low", "too_short_or_placeholder"
        elif val_low in seen_values:
            flag, reason = "low", f"duplicate_of_{seen_values[val_low]}"
        elif retried and field in ("observation", "check", "stimulus"):
            flag, reason = "low", "required_retry"
        elif is_waived and field == "signoff" and "waiv" not in val_low and "counter" not in val_low:
            flag, reason = "low", "waived_row_signoff_needs_waiver_check"
        elif field in ("observation", "check", "stimulus") and spec_hits == 0 and ip_hits == 0:
            flag, reason = "low", "no_ip_or_spec_signal_reference"
        elif (
            len(val) >= 25
            and not retried
            and (
                (field == "requirement" and spec_hits >= 1)
                or (field == "fault_model" and (spec_hits >= 1 or ip_hits >= 1))
                or (
                    field == "coverage_item"
                    and (spec_hits >= 1 or ip_hits >= 1)
                    and any(k in val_low for k in ("cp_", "cover", "bin", "cross"))
                )
                or (field in ("stimulus", "observation") and spec_hits >= 1 and ip_hits >= 1)
                or (
                    field == "check"
                    and spec_hits >= 1
                    and any(k in val_low for k in ("assert", "sva", "scoreboard", "compare", "check", "==", "match"))
                )
                or (
                    field == "signoff"
                    and not is_waived
                    and any(k in val_low for k in ("zero", "0", "all", "pass", "hit", "seed"))
                )
            )
        ):
            flag, reason = "high", "grounded_in_spec_and_ip_vocab"
        else:
            flag, reason = "medium", "plausible_but_partially_generic"

        seen_values[val_low] = field
        field_flags[field] = flag
        field_reasons[field] = reason

    return {
        "id": row["id"],
        "spec_id": spec["id"],
        "ip": ip,
        "waived": is_waived,
        "retried": retried,
        "fields": field_flags,
        "reasons": field_reasons,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Draft verification-plan rows locally with llama.cpp"
    )
    parser.add_argument(
        "--spec", type=Path, default=Path("data/approved.spec.jsonl")
    )
    parser.add_argument(
        "--out", type=Path, default=Path("results/generated.vplan.jsonl")
    )
    parser.add_argument(
        "--confidence-out",
        type=Path,
        default=None,
        help="Optional sidecar JSONL path for per-field confidence flags",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Optional model run log file path",
    )
    parser.add_argument(
        "--waivers", type=Path, default=Path("data/waivers.json")
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="Process only the first N requirements"
    )
    parser.add_argument(
        "--only", type=str, default=None, help="Process only one specific spec ID (for quick tests)"
    )
    parser.add_argument(
        "--prompt", type=Path, default=Path("prompts/drafter_v1.txt")
    )
    parser.add_argument(
        "--prompt-dir",
        type=Path,
        default=None,
        help="Directory with IP-specific templates (drafter_v2_<ip>.txt)",
    )
    parser.add_argument(
        "--no-semantic-check",
        action="store_true",
        help="Disable semantic cross-IP check (for v1 baseline runs only)",
    )
    parser.add_argument(
        "--repeat-penalty",
        type=float,
        default=1.08,
        help="Repetition penalty passed to llama-cli",
    )
    parser.add_argument(
        "--schema", type=Path, default=Path("common/schema/vplan_row.schema.json")
    )
    parser.add_argument(
        "--llama-cli", type=Path, default=Path("tools/llama/llama-cli.exe")
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/qwen2.5-1.5b-instruct-q4_k_m.gguf"),
    )
    args = parser.parse_args()

    specs = load_jsonl(args.spec)
    waivers = load_waivers(args.waivers)
    if args.only is not None:
        specs = [s for s in specs if s["id"] == args.only]
    elif args.limit is not None:
        specs = specs[: args.limit]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.confidence_out is not None:
        args.confidence_out.parent.mkdir(parents=True, exist_ok=True)
    if args.log is not None:
        args.log.parent.mkdir(parents=True, exist_ok=True)

    model_sha = compute_sha256(args.model) if args.model.exists() else "MISSING"
    log_lines = [
        f"MODEL: {args.model}",
        f"MODEL_SHA256: {model_sha}",
        f"RUNTIME: {args.llama_cli}",
        f"PARAMS: --temp 0 --seed 42 --repeat-penalty {args.repeat_penalty} --repeat-last-n 64 -c 2048 -n 500 --single-turn",
        f"SPEC_FILE: {args.spec} ({len(specs)} requirements)",
        f"SEMANTIC_CHECK: {'DISABLED (baseline)' if args.no_semantic_check else 'ENABLED'}",
        "",
    ]

    counters: dict[str, int] = {}
    drafted = []
    confidence_rows = []
    total_retries = 0
    total_violations_detected = 0

    try:
        for spec in specs:
            ip_prefix = spec["ip"].upper().replace("-", "_")
            counters[ip_prefix] = counters.get(ip_prefix, 0) + 1
            row_id = f"{ip_prefix}-VP-{counters[ip_prefix]:02d}"

            template, used_prompt = select_prompt_template(spec, args.prompt, args.prompt_dir)
            base_prompt = build_prompt(template, spec, row_id)
            waiver_reason = waivers.get(spec["id"], None)

            print(f"Drafting {row_id} for {spec['id']} ({used_prompt.name})...")
            t0 = time.perf_counter()
            retried = False
            clean_row = None
            violations: list[str] = []

            attempt_configs = [
                (0.0, 42, args.repeat_penalty, 500),
                (0.15, 43, min(args.repeat_penalty + 0.02, 1.12), 550),
                (0.20, 44, min(args.repeat_penalty + 0.04, 1.14), 550),
                (0.25, 45, 1.10, 600),
            ]

            last_issue = ""
            for attempt_idx, (temp, seed, rep_pen, max_tok) in enumerate(attempt_configs):
                if attempt_idx == 0:
                    cur_prompt = base_prompt
                else:
                    retried = True
                    total_retries += 1
                    cur_prompt = (
                        base_prompt
                        + f"\n\nFix this issue from the previous draft: {last_issue}. "
                        + f"Return one complete JSON object for {spec['ip']} with all 10 keys non-empty."
                    )

                try:
                    raw_row = run_llama(
                        args.llama_cli,
                        args.model,
                        args.schema,
                        cur_prompt,
                        max_tokens=max_tok,
                        repeat_penalty=rep_pen,
                        temp=temp,
                        seed=seed,
                    )
                except ValueError:
                    last_issue = "truncated or missing JSON object"
                    log_lines.append(
                        f"[RETRY {attempt_idx + 1}] {row_id} ({spec['id']}): {last_issue}"
                    )
                    continue

                clean_row = normalize_row(raw_row, row_id, spec["id"], waiver_reason)
                violations = semantic_check_row(clean_row, spec["ip"])

                if not violations or args.no_semantic_check:
                    break

                total_violations_detected += len(violations)
                last_issue = "; ".join(violations)
                log_lines.append(
                    f"[RETRY {attempt_idx + 1}] {row_id} ({spec['id']}): rejected -> {last_issue}"
                )

            if clean_row is None:
                log_lines.append(f"[FAIL] {row_id} ({spec['id']}): no valid JSON after retries")
                raise ValueError(f"Failed to produce valid JSON for {row_id} ({spec['id']})")

            if violations and not args.no_semantic_check:
                log_lines.append(
                    f"[FAIL] {row_id} ({spec['id']}): still failed semantic check -> {'; '.join(violations)}"
                )
                raise ValueError(
                    f"Semantic check rejected {row_id} ({spec['id']}) after retries: {violations}"
                )

            dt = time.perf_counter() - t0
            status = (
                "RETRIED_OK"
                if retried
                else ("PASS" if not violations else f"BASELINE_LEAK({len(violations)})")
            )
            log_lines.append(
                f"[{status}] {row_id} <- {spec['id']} | prompt={used_prompt.name} | waived={waiver_reason is not None} | {dt:.1f}s"
            )

            drafted.append(clean_row)
            confidence_rows.append(score_row_confidence(clean_row, spec, retried=retried))

        with args.out.open("w", encoding="utf-8", newline="\n") as f:
            for row in drafted:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        if args.confidence_out is not None:
            with args.confidence_out.open("w", encoding="utf-8", newline="\n") as f:
                for crow in confidence_rows:
                    f.write(json.dumps(crow, ensure_ascii=False) + "\n")

        log_lines.extend([
            "",
            f"SUMMARY: drafted={len(drafted)}, retries={total_retries}, initial_violations={total_violations_detected}",
        ])
        print(f"Done! Saved {len(drafted)} row(s) to {args.out}")
    finally:
        if args.log is not None:
            args.log.write_text("\n".join(log_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
