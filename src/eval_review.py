"""M2 evaluation script (Member C): baseline v1 vs drafter v2, and confidence flags.

Part A - automatic, always runs (no human input needed):
  * schema validity (common/schema/vplan_row.schema.json)
  * semantic violations and cross-IP leakage (src.drafter.semantic_check_row)
  * duplicated field text inside a row
  * similarity to the 3 hand-labelled gold rows (word-level F1 per field)
  * drafting time per row, parsed from the drafter logs
  * requirement coverage from the traceability matrix

Part B - human, runs when the blind review sheet exists (review/review_m2.csv):
  * row acceptance (accepted + minor_edit) per version, target >= 70 % for v2
  * per-field edit rate per version (edits found by diffing, not self-reported)
  * confidence-flag evaluation on v2: edit rate per flag level, precision/recall
    of "low" and "low+medium", AUROC with bootstrap CI, edit rate per heuristic reason
  * per-field decision: auto / assisted / human
  * consistency warnings (row_status vs actual edits), optional Cohen's kappa

Outputs (in --out-dir, default results/):
  eval_m2.csv          long table: section, version, field, metric, value, n
  eval_m2.md           readable report (tables + decisions)
  eval_m2_items.csv    one line per reviewed item            (Part B only)
  eval_m2_fields.csv   one line per reviewed (item, field)   (Part B only)
and a log (default logs/eval_m2.log).

Usage:
  python src/eval_review.py                       # defaults match the repo layout
  python src/eval_review.py --review review/review_m2.csv --second review/review_m2_second.csv
"""
import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.review_common import (  # noqa: E402
    ACCEPTABLE,
    FLAG_FIELDS,
    FLAG_LEVELS,
    FLAG_SCORE,
    REVIEW_FIELDS,
    ROW_STATUSES,
    SEMANTIC_FIELDS,
    ReviewError,
    auroc,
    bootstrap_auroc_ci,
    cohen_kappa,
    edit_ratio,
    field_value,
    fmt,
    index_by_id,
    load_jsonl,
    normalize,
    word_edit_distance,
    precision_recall,
    read_csv,
    write_csv,
)

NAN = float("nan")
MINOR_MAX_WORDS = 2  # a change of at most 2 words is always compatible with minor_edit


class Metrics:
    """Collects metric lines for eval_m2.csv."""

    def __init__(self):
        self.rows = []

    def add(self, section, version, field, metric, value, n=""):
        if isinstance(value, float) and not math.isnan(value):
            value = round(value, 4)
        elif isinstance(value, float):
            value = "n/a"
        self.rows.append({"section": section, "version": version, "field": field,
                          "metric": metric, "value": value, "n": n})


# ======================================================== Part A: automatic

def schema_errors(rows):
    """Return {row_id: [messages]} for rows failing vplan_row.schema.json."""
    from jsonschema import Draft202012Validator

    schema_path = Path(__file__).resolve().parents[1] / "common" / "schema" / "vplan_row.schema.json"
    validator = Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
    out = {}
    for r in rows:
        errs = [e.message for e in validator.iter_errors(r)]
        if errs:
            out[r.get("id", "?")] = errs
    return out


def semantic_violations(rows, specs):
    from src.drafter import semantic_check_row

    out = {}
    for r in rows:
        ref = (r.get("spec_refs") or [""])[0]
        ip = specs.get(ref, {}).get("ip") or str(r.get("id", "")).split("-")[0]
        out[r.get("id", "?")] = semantic_check_row(r, ip)
    return out


def duplicate_fields(row):
    """Number of flag fields whose text repeats another field of the same row."""
    seen, dups = set(), 0
    for f in FLAG_FIELDS:
        v = normalize(field_value(row, f))
        if v and v in seen:
            dups += 1
        seen.add(v)
    return dups


def word_f1(a, b):
    x, y = Counter(normalize(a).split()), Counter(normalize(b).split())
    if not x or not y:
        return NAN
    common = sum((x & y).values())
    if common == 0:
        return 0.0
    p, r = common / sum(x.values()), common / sum(y.values())
    return 2 * p * r / (p + r)


_TIME_RE = re.compile(r"^\[(?:PASS|RETRIED_OK|BASELINE_LEAK\(\d+\))\]\s+(\S+).*\|\s*([\d.]+)s\s*$")


def parse_times(log_path):
    """Seconds per drafted row from a drafter log; {} if the log is missing."""
    p = Path(log_path) if log_path else None
    if p is None or not p.is_file():
        return {}
    out = {}
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        m = _TIME_RE.match(line.strip())
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def part_a(versions, specs, gold, matrix_path, logs, M):
    report = ["## Part A - automatic comparison (baseline v1 vs drafter v2)", ""]
    header = "| metric | " + " | ".join(versions) + " |"
    report += [header, "|---|" + "---|" * len(versions)]
    table = defaultdict(dict)

    for v, rows in versions.items():
        n = len(rows)
        s_err = schema_errors(rows)
        sem = semantic_violations(rows, specs)
        leaks = {rid: [x for x in vs if x.startswith("Cross-IP")] for rid, vs in sem.items()}
        n_sem_rows = sum(1 for vs in sem.values() if vs)
        n_leak_rows = sum(1 for vs in leaks.values() if vs)
        n_leak_terms = sum(len(vs) for vs in leaks.values())
        dups = sum(duplicate_fields(r) for r in rows)
        words = [len(normalize(field_value(r, f)).split()) for r in rows for f in FLAG_FIELDS]

        M.add("auto", v, "", "rows", n, n)
        M.add("auto", v, "", "schema_valid_rate", (n - len(s_err)) / n if n else NAN, n)
        M.add("auto", v, "", "rows_with_semantic_violations", n_sem_rows, n)
        M.add("auto", v, "", "rows_with_cross_ip_leak", n_leak_rows, n)
        M.add("auto", v, "", "cross_ip_leak_terms", n_leak_terms, n)
        M.add("auto", v, "", "duplicated_fields", dups, n * len(FLAG_FIELDS))
        M.add("auto", v, "", "mean_words_per_field", sum(words) / len(words) if words else NAN, len(words))

        table["rows"][v] = str(n)
        table["schema-valid rows"][v] = f"{n - len(s_err)}/{n}"
        table["rows with semantic violations"][v] = f"{n_sem_rows}/{n}"
        table["rows with cross-IP leakage"][v] = f"{n_leak_rows}/{n} ({n_leak_terms} terms)"
        table["duplicated field texts"][v] = str(dups)
        table["mean words per field"][v] = fmt(sum(words) / len(words) if words else NAN, nd=1)

        # Similarity to the hand-labelled gold rows (same spec ref).
        by_spec = {(r.get("spec_refs") or [""])[0]: r for r in rows}
        f1s_all = []
        for g in gold:
            gref = (g.get("spec_refs") or [""])[0]
            r = by_spec.get(gref)
            if r is None:
                continue
            for f in FLAG_FIELDS:
                s = word_f1(field_value(r, f), field_value(g, f))
                if not math.isnan(s):
                    f1s_all.append(s)
                    M.add("gold", v, f, f"word_f1[{gref}]", s, 1)
        mean_f1 = sum(f1s_all) / len(f1s_all) if f1s_all else NAN
        M.add("gold", v, "", "mean_word_f1_vs_gold", mean_f1, len(f1s_all))
        table["word-F1 vs gold rows (3 specs)"][v] = fmt(mean_f1)

        times = parse_times(logs.get(v, "")) if logs.get(v) else {}
        if times:
            t = list(times.values())
            M.add("timing", v, "", "mean_seconds_per_row", sum(t) / len(t), len(t))
            M.add("timing", v, "", "total_seconds", sum(t), len(t))
            table["seconds per row (CPU log)"][v] = f"{sum(t) / len(t):.1f} (total {sum(t):.0f})"
        else:
            table["seconds per row (CPU log)"][v] = "n/a"

    for metric, vals in table.items():
        report.append(f"| {metric} | " + " | ".join(vals.get(v, "n/a") for v in versions) + " |")
    report.append("")
    report.append("Word-F1 compares each drafted field with the hand-labelled gold row for the same "
                  "requirement (3 SKB requirements only); it is a weak automatic proxy, not a quality score.")
    report.append("")

    # Coverage (success metric 2).
    mp = Path(matrix_path) if matrix_path else None
    if mp is not None and mp.is_file():
        statuses = Counter(r["status"] for r in read_csv(mp))
        total = sum(statuses.values())
        ok = statuses.get("COVERED", 0) + statuses.get("WAIVED", 0)
        M.add("coverage", "v2", "", "covered_or_waived_rate", ok / total if total else NAN, total)
        for s, c in sorted(statuses.items()):
            M.add("coverage", "v2", "", f"count_{s}", c, total)
        verdict = "MET" if total and ok == total else "NOT MET"
        report += ["### Coverage (from the traceability matrix)", "",
                   f"{ok}/{total} requirements covered or waived ({dict(statuses)}) -> target 100 %: **{verdict}**", ""]
    return report


# ========================================================= Part B: human

def load_review(path, key_by_item, allow_partial, label):
    rows = read_csv(path)
    if not rows:
        raise ReviewError(f"{label}: review sheet is empty")
    need = {"item", "row_status"} | {f"{f}_text" for f in REVIEW_FIELDS}
    missing_cols = need - set(rows[0].keys())
    if missing_cols:
        raise ReviewError(f"{label}: missing columns {sorted(missing_cols)}")
    out = {}
    for r in rows:
        item = (r.get("item") or "").strip()
        if item not in key_by_item:
            raise ReviewError(f"{label}: unknown item '{item}'")
        if item in out:
            raise ReviewError(f"{label}: item '{item}' appears twice")
        status = (r.get("row_status") or "").strip().lower().replace(" ", "_").replace("-", "_")
        if status not in ROW_STATUSES:
            if allow_partial and not status:
                continue
            raise ReviewError(f"{label}: item '{item}' has invalid row_status '{r.get('row_status')}' "
                              f"(allowed: {', '.join(ROW_STATUSES)})")
        r["row_status"] = status
        out[item] = r
    missing = set(key_by_item) - set(out)
    if missing and not allow_partial:
        raise ReviewError(f"{label}: {len(missing)} item(s) not reviewed, e.g. {sorted(missing)[:3]} "
                          f"(use --allow-partial for an interim run)")
    return out


def label_review(review, key_by_item, originals, minor_ratio):
    """Diff the reviewed sheet against the original rows."""
    items, fields, warnings = [], [], []
    for item, r in sorted(review.items()):
        k = key_by_item[item]
        orig = originals[k["version"]].get(k["row_id"])
        if orig is None:
            raise ReviewError(f"key maps item '{item}' to unknown {k['version']} row '{k['row_id']}'")
        status = r["row_status"]
        edited, max_r, big = [], 0.0, False
        for f in REVIEW_FIELDS:
            o, new = field_value(orig, f), r.get(f"{f}_text") or ""
            ratio = edit_ratio(o, new)
            is_edit = int(normalize(o) != normalize(new))
            if is_edit:
                edited.append(f)
                max_r = max(max_r, ratio)
                # "big" = more than MINOR_MAX_WORDS words AND more than minor_ratio of the field changed
                if word_edit_distance(o, new) > MINOR_MAX_WORDS and ratio > minor_ratio:
                    big = True
            fields.append({"item": item, "version": k["version"], "row_id": k["row_id"], "spec_id": k["spec_id"],
                           "field": f, "row_status": status, "edited": is_edit, "edit_ratio": round(ratio, 3)})
        # Status implied by the edits themselves (sanity check of the reviewer's verdict).
        if status == "rejected":
            computed = "rejected"
        elif not edited:
            computed = "accepted"
        elif SEMANTIC_FIELDS & set(edited) or big:
            computed = "major_edit"
        else:
            computed = "minor_edit"

        if status == "accepted" and edited:
            warnings.append(f"{item}: 'accepted' but fields changed: {edited}")
        if status in ("minor_edit", "major_edit") and not edited:
            warnings.append(f"{item}: '{status}' but no field text changed")
        if status == "minor_edit" and SEMANTIC_FIELDS & set(edited):
            warnings.append(f"{item}: 'minor_edit' but meaning fields changed: {sorted(SEMANTIC_FIELDS & set(edited))}")
        if status == "minor_edit" and big:
            warnings.append(f"{item}: 'minor_edit' but a field changed by more than {MINOR_MAX_WORDS} words "
                            f"and more than {minor_ratio:.0%} of its words (max {max_r:.0%})")
        if status == "rejected" and edited:
            warnings.append(f"{item}: 'rejected' but fields were rewritten: {edited}")

        items.append({"item": item, "version": k["version"], "row_id": k["row_id"], "spec_id": k["spec_id"],
                      "row_status": status, "computed_status": computed, "n_edited": len(edited),
                      "edited_fields": ";".join(edited), "max_edit_ratio": round(max_r, 3)})
    return items, fields, warnings


def field_decision(rate, auc, lo, flag_counts, auto_max, auc_min):
    top_share = max(flag_counts.values()) / sum(flag_counts.values()) if flag_counts else 1.0
    if not math.isnan(rate) and rate < auto_max:
        return "auto", f"edited in {rate:.0%} of rows (< {auto_max:.0%})"
    if top_share >= 0.9:
        return "human", "edited often; flag is almost constant, so it cannot point the reviewer anywhere"
    if not math.isnan(auc) and auc >= auc_min and not math.isnan(lo) and lo > 0.5:
        return "assisted", f"flag predicts edits (AUROC {auc:.2f}, CI low {lo:.2f})"
    return "human", "edited often and the flag does not reliably predict which rows"


def part_b(review, key_by_item, originals, confidence, args, M, second=None):
    items, fields, warnings = label_review(review, key_by_item, originals, args.minor_ratio)
    report = [f"## Part B - {args.review_label}", ""]
    if args.review_label != "blind human review":
        report += [f"> **{args.review_label}.** These numbers do not measure the success metric, "
                   "which requires an independent human reviewer.", ""]
    versions = sorted({i["version"] for i in items}, reverse=True)  # v2 first

    # --- acceptance
    report += ["### Row acceptance", "",
               "| version | rows | accepted | minor_edit | major_edit | rejected | accepted + minor (declared) | same, from diff |",
               "|---|---|---|---|---|---|---|---|"]
    for v in versions:
        vi = [i for i in items if i["version"] == v]
        n = len(vi)
        c = Counter(i["row_status"] for i in vi)
        acc = sum(c[s] for s in ACCEPTABLE) / n if n else NAN
        acc_c = sum(1 for i in vi if i["computed_status"] in ACCEPTABLE) / n if n else NAN
        for s in ROW_STATUSES:
            M.add("acceptance", v, "", f"count_{s}", c[s], n)
        M.add("acceptance", v, "", "accept_rate_declared", acc, n)
        M.add("acceptance", v, "", "accept_rate_from_diff", acc_c, n)
        report.append(f"| {v} | {n} | " + " | ".join(str(c[s]) for s in ROW_STATUSES)
                      + f" | {fmt(acc, pct=True)} | {fmt(acc_c, pct=True)} |")
    v2 = [i for i in items if i["version"] == "v2"]
    if v2:
        acc = sum(1 for i in v2 if i["row_status"] in ACCEPTABLE) / len(v2)
        report += ["", f"Target for v2: >= {args.target:.0%} accepted with at most minor edits -> "
                       f"**{'MET' if acc >= args.target else 'NOT MET'}** ({acc:.0%})."]
    report.append("")

    # --- per-field edit rate (rejected rows excluded unless --include-rejected)
    def usable(f):
        return args.include_rejected or f["row_status"] != "rejected"

    def edited_val(f):
        return 1 if (args.include_rejected and f["row_status"] == "rejected") else f["edited"]

    report += ["### Edit rate per field", "", "| field | " + " | ".join(versions) + " |",
               "|---|" + "---|" * len(versions)]
    for fld in REVIEW_FIELDS:
        cells = []
        for v in versions:
            sel = [edited_val(f) for f in fields if f["version"] == v and f["field"] == fld and usable(f)]
            rate = sum(sel) / len(sel) if sel else NAN
            M.add("edit_rate", v, fld, "edit_rate", rate, len(sel))
            cells.append(f"{fmt(rate, pct=True)} ({sum(sel)}/{len(sel)})")
        report.append(f"| {fld} | " + " | ".join(cells) + " |")
    report += ["", f"Rejected rows are {'counted as fully edited' if args.include_rejected else 'excluded'}.", ""]

    # --- confidence flags (v2 only, 7 flagged fields)
    conf_rows = [f for f in fields if f["version"] == "v2" and f["field"] in FLAG_FIELDS and usable(f)]
    labelled = []
    for f in conf_rows:
        c = confidence.get(f["row_id"])
        if c is None:
            warnings.append(f"no confidence record for v2 row '{f['row_id']}'")
            continue
        flag = c.get("fields", {}).get(f["field"])
        if flag not in FLAG_SCORE:
            warnings.append(f"row '{f['row_id']}' field '{f['field']}': unknown flag '{flag}'")
            continue
        f["flag"] = flag
        f["reason"] = c.get("reasons", {}).get(f["field"], "")
        labelled.append(f)

    if labelled:
        report += ["### Confidence flags (v2)", "", "Edit rate per flag level (pooled over the 7 flagged fields):", "",
                   "| flag | fields | edited | edit rate |", "|---|---|---|---|"]
        rates = {}
        for lvl in FLAG_LEVELS:
            sel = [edited_val(f) for f in labelled if f["flag"] == lvl]
            rates[lvl] = sum(sel) / len(sel) if sel else NAN
            M.add("flags", "v2", "ALL", f"edit_rate_{lvl}", rates[lvl], len(sel))
            report.append(f"| {lvl} | {len(sel)} | {sum(sel)} | {fmt(rates[lvl], pct=True)} |")
        gap = 0.05  # levels closer than 5 points are treated as indistinguishable
        mono = (all(not math.isnan(rates[x]) for x in FLAG_LEVELS)
                and rates["low"] >= rates["medium"] + gap and rates["medium"] >= rates["high"] + gap)
        M.add("flags", "v2", "ALL", "monotonic_low_gt_medium_gt_high", int(mono), len(labelled))
        report += ["", f"Calibration (low > medium > high, each by at least {gap:.0%}): **{'yes' if mono else 'no'}**.", ""]

        y_all = [edited_val(f) for f in labelled]
        s_all = [FLAG_SCORE[f["flag"]] for f in labelled]
        a_all = auroc(y_all, s_all)
        lo_all, hi_all = bootstrap_auroc_ci(y_all, s_all, args.boot, args.seed)
        M.add("flags", "v2", "ALL", "auroc", a_all, len(y_all))
        M.add("flags", "v2", "ALL", "auroc_ci_low", lo_all, len(y_all))
        M.add("flags", "v2", "ALL", "auroc_ci_high", hi_all, len(y_all))
        for name, pred in (("low", lambda f: f["flag"] == "low"),
                           ("low_or_medium", lambda f: f["flag"] in ("low", "medium"))):
            p, r, *_ = precision_recall(y_all, [pred(f) for f in labelled])
            M.add("flags", "v2", "ALL", f"precision_{name}", p, len(y_all))
            M.add("flags", "v2", "ALL", f"recall_{name}", r, len(y_all))

        report += ["Per field (AUROC: 0.5 = no better than chance; CI = 95 % bootstrap):", "",
                   "| field | edit rate | flags h/m/l | AUROC [CI] | low: P / R | low+med: P / R | decision |",
                   "|---|---|---|---|---|---|---|"]
        decisions = []
        for fld in FLAG_FIELDS + ["ALL"]:
            sel = labelled if fld == "ALL" else [f for f in labelled if f["field"] == fld]
            if not sel:
                continue
            y = [edited_val(f) for f in sel]
            s = [FLAG_SCORE[f["flag"]] for f in sel]
            rate = sum(y) / len(y)
            a = auroc(y, s)
            lo, hi = bootstrap_auroc_ci(y, s, args.boot, args.seed) if fld != "ALL" else (lo_all, hi_all)
            pl, rl, *_ = precision_recall(y, [f["flag"] == "low" for f in sel])
            pm, rm, *_ = precision_recall(y, [f["flag"] != "high" for f in sel])
            counts = Counter(f["flag"] for f in sel)
            if fld != "ALL":
                M.add("flags", "v2", fld, "auroc", a, len(y))
                M.add("flags", "v2", fld, "auroc_ci_low", lo, len(y))
                M.add("flags", "v2", fld, "auroc_ci_high", hi, len(y))
                M.add("flags", "v2", fld, "precision_low", pl, len(y))
                M.add("flags", "v2", fld, "recall_low", rl, len(y))
                dec, why = field_decision(rate, a, lo, counts, args.auto_max, args.auc_min)
                M.add("decision", "v2", fld, dec, why, len(y))
                decisions.append((fld, dec, why))
            else:
                dec = ""
            ci = "n/a" if math.isnan(a) else f"{a:.2f} [{fmt(lo)}, {fmt(hi)}]"
            report.append(f"| {fld} | {fmt(rate, pct=True)} | {counts['high']}/{counts['medium']}/{counts['low']} | "
                          f"{ci} | {fmt(pl, pct=True)} / {fmt(rl, pct=True)} | {fmt(pm, pct=True)} / {fmt(rm, pct=True)} | {dec} |")

        report += ["", "Edit rate per heuristic reason (which rules in `score_row_confidence()` carry signal):", "",
                   "| reason | flag | fields | edit rate |", "|---|---|---|---|"]
        by_reason = defaultdict(list)
        for f in labelled:
            by_reason[(f["reason"], f["flag"])].append(edited_val(f))
        for (reason, flag), ys in sorted(by_reason.items(), key=lambda kv: -len(kv[1])):
            M.add("flags_reason", "v2", flag, reason, sum(ys) / len(ys), len(ys))
            report.append(f"| {reason} | {flag} | {len(ys)} | {sum(ys) / len(ys):.0%} |")

        report += ["", "### Decision per field", "",
                   f"Rules: auto if edit rate < {args.auto_max:.0%}; assisted if the flag reaches AUROC >= "
                   f"{args.auc_min} with CI lower bound > 0.5; otherwise human-written.", ""]
        report += [f"- **{fld}**: {dec} - {why}" for fld, dec, why in decisions]
        report.append("")

    # --- second reviewer agreement
    if second:
        common = sorted(set(second) & set(review))
        if len(common) >= 2:
            k = cohen_kappa([review[i]["row_status"] for i in common], [second[i]["row_status"] for i in common])
            agree = sum(review[i]["row_status"] == second[i]["row_status"] for i in common) / len(common)
            M.add("agreement", "", "", "row_status_raw_agreement", agree, len(common))
            M.add("agreement", "", "", "row_status_cohen_kappa", k, len(common))
            report += ["### Inter-reviewer agreement", "",
                       f"{len(common)} items reviewed twice: raw agreement {agree:.0%}, Cohen's kappa {fmt(k)}.", ""]

    for f in fields:
        f.setdefault("flag", "")
        f.setdefault("reason", "")
        if f["field"] in FLAG_FIELDS and f["version"] == "v2" and not f["flag"]:
            c = confidence.get(f["row_id"], {})
            f["flag"] = c.get("fields", {}).get(f["field"], "")
            f["reason"] = c.get("reasons", {}).get(f["field"], "")

    report += [f"### Consistency warnings ({len(warnings)})", ""]
    report += [f"- {w}" for w in warnings] or ["- none"]
    report.append("")
    return report, items, fields, warnings


# ================================================================== main

def run(args):
    specs = index_by_id(load_jsonl(args.spec), args.spec)
    versions = {"v2": load_jsonl(args.v2)}
    if args.baseline and Path(args.baseline).is_file():
        versions = {"v1": load_jsonl(args.baseline), "v2": versions["v2"]}
    originals = {v: index_by_id(rows, v) for v, rows in versions.items()}
    gold = load_jsonl(args.gold) if args.gold and Path(args.gold).is_file() else []
    logs = {"v1": args.log_v1, "v2": args.log_v2}

    M = Metrics()
    report = ["# M2 evaluation - Topic 7 (Plan of Attack)", "",
              "Generated by `src/eval_review.py`; do not edit by hand.", ""]
    report += part_a(versions, specs, gold, args.matrix, logs, M)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    status = "automatic part only (blind review not returned yet)"
    review_path = Path(args.review) if args.review else None
    if review_path is not None and review_path.is_file():
        key = read_csv(args.key)
        key_by_item = {k["item"]: k for k in key}
        if len(key_by_item) != len(key):
            raise ReviewError(f"{args.key}: duplicate items in key")
        review = load_review(review_path, key_by_item, args.allow_partial, str(review_path))
        second = None
        if args.second and Path(args.second).is_file():
            second = load_review(args.second, key_by_item, True, args.second)
        confidence = index_by_id(load_jsonl(args.confidence), args.confidence)
        rep_b, items, fields, warnings = part_b(review, key_by_item, originals, confidence, args, M, second)
        report += rep_b
        write_csv(out / "eval_m2_items.csv", list(items[0].keys()), items)
        write_csv(out / "eval_m2_fields.csv",
                  ["item", "version", "row_id", "spec_id", "field", "row_status", "edited", "edit_ratio", "flag", "reason"],
                  fields)
        status = f"automatic + {args.review_label} ({len(items)} items, {len(warnings)} warnings)"
    else:
        report += ["## Part B - blind human review", "",
                   f"Pending: `{args.review}` not found. Acceptance rate and confidence-flag evaluation "
                   "will be added when the reviewer returns the sheet.", ""]

    write_csv(out / "eval_m2.csv", ["section", "version", "field", "metric", "value", "n"], M.rows)
    (out / "eval_m2.md").write_text("\n".join(report), encoding="utf-8")
    return status, report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", default="data/approved.spec.jsonl")
    ap.add_argument("--v2", default="data/draft_m2.vplan.jsonl", help="frozen v2 snapshot that was sent to review")
    ap.add_argument("--baseline", default="data/baseline_v1_m2.vplan.jsonl")
    ap.add_argument("--confidence", default="data/confidence_m2.jsonl", help="frozen flags matching --v2")
    ap.add_argument("--gold", default="data/seed/hand_labelled.vplan.jsonl")
    ap.add_argument("--matrix", default="results/matrix_m2.csv")
    ap.add_argument("--log-v1", default="logs/baseline_v1_m2.log")
    ap.add_argument("--log-v2", default="logs/drafter_m2.log")
    ap.add_argument("--review", default="review/review_m2.csv")
    ap.add_argument("--key", default="review/m2_review_key.csv")
    ap.add_argument("--second", default="review/review_m2_second.csv", help="optional second reviewer sheet")
    ap.add_argument("--review-label", default="blind human review",
                    help="heading for Part B, e.g. 'AI proxy review (Claude), not independent'")
    ap.add_argument("--allow-partial", action="store_true", help="accept a sheet with unreviewed items")
    ap.add_argument("--include-rejected", action="store_true")
    ap.add_argument("--minor-ratio", type=float, default=0.3, help="max share of changed words for minor_edit")
    ap.add_argument("--target", type=float, default=0.70)
    ap.add_argument("--auto-max", type=float, default=0.15)
    ap.add_argument("--auc-min", type=float, default=0.70)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out-dir", default="results")
    ap.add_argument("--log", default="logs/eval_m2.log")
    args = ap.parse_args(argv)

    try:
        status, report = run(args)
    except ReviewError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    text = f"Evaluation: {status}\nWrote {args.out_dir}/eval_m2.csv and {args.out_dir}/eval_m2.md\n"
    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        Path(args.log).write_text(text + "\n" + "\n".join(report) + "\n", encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
