"""SIMULATED reviewer, for dry runs and tests of src/eval_review.py only.

Fills a copy of review/m2_review_sheet.csv with random but internally
consistent edits. Results produced from this file mean NOTHING and must never
be reported. The output name always starts with SIMULATED_.

Usage:
  python src/simulate_review.py --sheet review/m2_review_sheet.csv \
      --key review/m2_review_key.csv --confidence data/confidence_m2.jsonl \
      --out review/SIMULATED_review_m2.csv
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.review_common import (  # noqa: E402
    REVIEW_FIELDS,
    SEMANTIC_FIELDS,
    SHEET_COLUMNS,
    index_by_id,
    load_jsonl,
    read_csv,
    write_csv,
)

# Probability that a field is edited, by confidence flag (v2) or flat (v1).
P_EDIT = {"high": 0.10, "medium": 0.30, "low": 0.60}
P_EDIT_V1 = 0.35


def simulate(sheet_rows, key_rows, confidence, seed=0, p_reject=0.05, reviewer="SIMULATED"):
    rng = random.Random(seed)
    key = {k["item"]: k for k in key_rows}
    out = []
    for r in sheet_rows:
        r = dict(r)
        r["reviewer"] = reviewer
        k = key[r["item"]]
        if rng.random() < p_reject:
            r["row_status"] = "rejected"
            out.append(r)
            continue
        flags = confidence.get(k["row_id"], {}).get("fields", {}) if k["version"] == "v2" else {}
        edited = []
        for f in REVIEW_FIELDS:
            p = P_EDIT.get(flags.get(f), P_EDIT_V1 if f != "waiver" else 0.05)
            if rng.random() < p:
                words = (r[f"{f}_text"] or "").split()
                # small rewording for most fields, larger change for meaning fields
                if f in SEMANTIC_FIELDS or not words:
                    r[f"{f}_text"] = (r[f"{f}_text"] + " (revised by reviewer)").strip()
                else:
                    words[-1] = words[-1] + "s"  # one-word rewording
                    r[f"{f}_text"] = " ".join(words)
                edited.append(f)
        if not edited:
            r["row_status"] = "accepted"
        elif SEMANTIC_FIELDS & set(edited):
            r["row_status"] = "major_edit"
        else:
            r["row_status"] = "minor_edit"
        out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet", default="review/m2_review_sheet.csv")
    ap.add_argument("--key", default="review/m2_review_key.csv")
    ap.add_argument("--confidence", default="data/confidence_m2.jsonl", help="frozen flags matching --v2")
    ap.add_argument("--out", default="review/SIMULATED_review_m2.csv")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    if not Path(a.out).name.startswith("SIMULATED_"):
        sys.exit("ERROR: simulated output must be named SIMULATED_*.csv")
    conf = index_by_id(load_jsonl(a.confidence), a.confidence)
    rows = simulate(read_csv(a.sheet), read_csv(a.key), conf, a.seed)
    write_csv(a.out, SHEET_COLUMNS, rows, bom=True)
    print(f"wrote {a.out} ({len(rows)} SIMULATED items)")


if __name__ == "__main__":
    main()
