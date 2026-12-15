import csv
import json
from pathlib import Path

CAT_MAP = {
    "FUNC": "function",
    "TIM": "timing",
    "REG": "register",
    "ERR": "error",
    "RST": "reset",
}

existing = {}
approved_path = Path("data/approved.spec.jsonl")
if approved_path.exists():
    for line in approved_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            existing[rec["id"]] = rec

rows = []
with open("scope/in_scope.csv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        spec_id = r["spec_id"].strip()
        if spec_id in existing:
            rows.append(existing[spec_id])
            continue
        parts = spec_id.split("-")
        ip = parts[0]
        cat = CAT_MAP[parts[1]]
        quote = r["quote"].strip()
        rows.append({
            "id": spec_id,
            "ip": ip,
            "category": cat,
            "text": quote,
            "source": {
                "file": r["source_file"].strip(),
                "page": int(r["page"]),
                "section": "3 Functional description" if ip == "SKB" else "Functional description",
                "quote": quote,
            },
        })

with open(approved_path, "w", encoding="utf-8", newline="\n") as f:
    for rec in rows:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

print(f"Wrote {len(rows)} records to {approved_path}")
