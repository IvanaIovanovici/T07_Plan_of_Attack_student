"""Build the M2 blind-review handoff (Member C).

Mixes the v2 drafter rows and the v1 baseline rows for the same 21 approved
requirements, gives them anonymous item ids (R01, R02, ...) in a seeded random
order, and writes:

  review/m2_review_pack.md     readable pack (spec quote + all fields per item)
  review/m2_review_sheet.csv   sheet the reviewer fills in -> saved as review/review_m2.csv
  review/m2_review_key.csv     item -> version/row id  (NOT sent to the reviewer)
  review/m2_pilot_sheet.csv    calibration pilot (3 hand-labelled + 3 M1 rows, not measured)
  review/m2_pilot_key.csv

The reviewer edits each "<field>_text" cell in place; edits are detected by
diffing against the original rows, so the reviewer never has to list fields.
No confidence flags, version labels or row ids appear in anything sent out.

Usage:
  python src/build_review_pack.py --spec data/approved.spec.jsonl \
      --v2 data/draft_m2.vplan.jsonl --baseline data/baseline_v1_m2.vplan.jsonl \
      --out-dir review --seed 2026
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.review_common import (  # noqa: E402
    KEY_COLUMNS,
    REVIEW_FIELDS,
    SHEET_COLUMNS,
    ReviewError,
    field_value,
    index_by_id,
    load_jsonl,
    write_csv,
)


def make_items(rows_by_version: dict[str, list[dict]], specs: dict[str, dict], seed: int, prefix: str):
    entries = []
    for version, rows in rows_by_version.items():
        for r in rows:
            refs = r.get("spec_refs") or []
            if not refs:
                raise ReviewError(f"{version} row '{r.get('id')}' has no spec_refs")
            sid = refs[0]
            if sid not in specs:
                raise ReviewError(f"{version} row '{r.get('id')}' references unknown spec '{sid}'")
            entries.append((version, r, specs[sid]))
    # Sort first so the shuffle depends only on the seed, not on file order.
    entries.sort(key=lambda e: (e[0], e[1]["id"]))
    random.Random(seed).shuffle(entries)

    width = max(2, len(str(len(entries))))
    sheet, key = [], []
    for i, (version, r, spec) in enumerate(entries, 1):
        item = f"{prefix}{i:0{width}d}"
        line = {"item": item, "spec_id": spec["id"], "spec_text": spec["text"], "reviewer": ""}
        for f in REVIEW_FIELDS:
            line[f"{f}_text"] = field_value(r, f)
        line["row_status"] = ""
        line["notes"] = ""
        sheet.append(line)
        key.append({"item": item, "version": version, "row_id": r["id"], "spec_id": spec["id"]})
    return sheet, key


def write_pack_md(path: Path, sheet: list[dict], specs: dict[str, dict], title: str):
    out = [
        f"# {title}",
        "",
        "Read `REVIEWER_GUIDE.md` first. Edit the matching cells in the CSV sheet; this file is only for reading.",
        "Rows are in random order. Several items may target the same requirement; judge each item on its own.",
        "",
    ]
    for line in sheet:
        spec = specs[line["spec_id"]]
        src = spec.get("source", {})
        where = f"{src.get('file', '?')} p.{src.get('page', '?')}" if src else "spec"
        out.append(f"## {line['item']} - `{line['spec_id']}`")
        out.append(f"- **Spec ({where}):** \"{spec['text']}\"")
        for f in REVIEW_FIELDS:
            val = line[f"{f}_text"] or "(none)"
            out.append(f"- **{f}:** {val}")
        out.append("")
    path.write_text("\n".join(out), encoding="utf-8")


def build(spec_paths, v2_path, baseline_path, out_dir, seed, pilot_paths=(), include_baseline=True):
    specs = {}
    for p in spec_paths:
        for s in load_jsonl(p):
            specs.setdefault(s["id"], s)
    v2 = load_jsonl(v2_path)
    index_by_id(v2, v2_path)
    versions = {"v2": v2}
    if include_baseline:
        base = load_jsonl(baseline_path)
        index_by_id(base, baseline_path)
        versions["v1"] = base

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sheet, key = make_items(versions, specs, seed, "R")
    write_csv(out / "m2_review_sheet.csv", SHEET_COLUMNS, sheet, bom=True)
    write_csv(out / "m2_review_key.csv", KEY_COLUMNS, key)
    write_pack_md(out / "m2_review_pack.md", sheet, specs, "M2 Blind Review Pack - Topic 7 (Plan of Attack)")

    pilot_n = 0
    if pilot_paths:
        pilot_versions = {}
        for label, p in pilot_paths:
            pilot_versions[label] = load_jsonl(p)
        psheet, pkey = make_items(pilot_versions, specs, seed, "P")
        write_csv(out / "m2_pilot_sheet.csv", SHEET_COLUMNS, psheet, bom=True)
        write_csv(out / "m2_pilot_key.csv", KEY_COLUMNS, pkey)
        write_pack_md(out / "m2_pilot_pack.md", psheet, specs, "M2 Pilot Pack - calibration only (not measured)")
        pilot_n = len(psheet)
    return len(sheet), pilot_n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", nargs="+", default=["data/approved.spec.jsonl", "data/seed/hand_labelled.spec.jsonl"])
    ap.add_argument("--v2", default="data/draft_m2.vplan.jsonl", help="frozen v2 snapshot that was sent to review")
    ap.add_argument("--baseline", default="data/baseline_v1_m2.vplan.jsonl")
    ap.add_argument("--no-baseline", action="store_true", help="review only the v2 rows")
    ap.add_argument("--pilot-gold", default="data/seed/hand_labelled.vplan.jsonl")
    ap.add_argument("--pilot-m1", default="data/draft_m1.vplan.jsonl")
    ap.add_argument("--out-dir", default="review")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()

    pilots = [(lbl, p) for lbl, p in (("gold", a.pilot_gold), ("m1", a.pilot_m1)) if p and Path(p).exists()]
    try:
        n, pn = build(a.spec, a.v2, a.baseline, a.out_dir, a.seed, pilots, not a.no_baseline)
    except ReviewError as e:
        sys.exit(f"ERROR: {e}")
    print(f"Review items: {n} (sheet: {a.out_dir}/m2_review_sheet.csv); pilot items: {pn}")
    print(f"Keep {a.out_dir}/m2_review_key.csv private until the review is returned.")


if __name__ == "__main__":
    main()
