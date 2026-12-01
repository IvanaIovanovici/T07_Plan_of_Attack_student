import argparse
import json
import subprocess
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


def build_prompt(template: str, spec: dict, row_id: str) -> str:
    return (
        template.replace("<<ROW_ID>>", row_id)
        .replace("<<SPEC_ID>>", spec["id"])
        .replace("<<IP>>", spec["ip"])
        .replace("<<CATEGORY>>", spec["category"])
        .replace("<<SPEC_TEXT>>", spec["text"])
    )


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
        raise ValueError(f"Nu am găsit niciun obiect JSON în output:\n{text}")
    return found[-1]


def run_llama(
    llama_cli: Path,
    model_path: Path,
    schema_path: Path,
    prompt: str,
    max_tokens: int = 400,
) -> dict:
    cmd = [
        str(llama_cli),
        "-m", str(model_path),
        "-p", prompt,
        "-n", str(max_tokens),
        "-c", "2048",
        "--temp", "0",
        "--seed", "42",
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
            f"llama-cli a eșuat (cod {result.returncode}):\n{result.stderr}"
        )

    return extract_last_json_object(result.stdout)


def normalize_row(
    raw: dict, row_id: str, spec_id: str, waiver_reason: str | None
) -> dict:
    row = {
        "id": row_id,
        "spec_refs": [spec_id],
    }
    for field in STRING_FIELDS:
        val = raw.get(field, "")
        row[field] = val if isinstance(val, str) else str(val)
    row["waiver"] = waiver_reason
    return row


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Draft verification-plan rows locally with llama.cpp"
    )
    parser.add_argument(
        "--spec", type=Path, default=Path("outputs/approved.spec.jsonl")
    )
    parser.add_argument(
        "--out", type=Path, default=Path("outputs/generated.vplan.jsonl")
    )
    parser.add_argument(
        "--waivers", type=Path, default=Path("outputs/waivers.json")
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="Process only the first N requirements"
    )
    parser.add_argument(
        "--prompt", type=Path, default=Path("prompts/drafter_v1.txt")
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

    template = args.prompt.read_text(encoding="utf-8-sig")
    specs = load_jsonl(args.spec)
    waivers = load_waivers(args.waivers)
    if args.limit is not None:
        specs = specs[: args.limit]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    counters: dict[str, int] = {}
    drafted = []

    for spec in specs:
        ip_prefix = spec["ip"].upper().replace("-", "_")
        counters[ip_prefix] = counters.get(ip_prefix, 0) + 1
        row_id = f"{ip_prefix}-VP-{counters[ip_prefix]:02d}"

        print(f"Drafting {row_id} for {spec['id']}...")
        prompt = build_prompt(template, spec, row_id)
        raw_row = run_llama(args.llama_cli, args.model, args.schema, prompt)
        waiver_reason = waivers.get(spec["id"], None)
        clean_row = normalize_row(raw_row, row_id, spec["id"], waiver_reason)
        drafted.append(clean_row)

    with args.out.open("w", encoding="utf-8") as f:
        for row in drafted:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Gata! Am salvat {len(drafted)} rand(uri) in {args.out}")


if __name__ == "__main__":
    main()