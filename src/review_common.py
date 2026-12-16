"""Shared helpers for the Member C blind review and evaluation (M2).

Standard library only, so the evaluation runs offline with requirements.txt.
"""
import csv
import json
import math
import random
import re
import unicodedata
from pathlib import Path

# Free-text fields that carry confidence flags (same order as src/drafter.py).
FLAG_FIELDS = [
    "requirement",
    "fault_model",
    "coverage_item",
    "stimulus",
    "observation",
    "check",
    "signoff",
]
# Fields shown to and editable by the reviewer.
REVIEW_FIELDS = FLAG_FIELDS + ["waiver"]
# Changing any of these is a meaning change -> the row cannot be "minor_edit".
SEMANTIC_FIELDS = {"fault_model", "check", "signoff"}

ROW_STATUSES = ["accepted", "minor_edit", "major_edit", "rejected"]
ACCEPTABLE = {"accepted", "minor_edit"}
FLAG_LEVELS = ["high", "medium", "low"]
FLAG_SCORE = {"high": 0, "medium": 1, "low": 2}  # higher = more likely edited

# Sheet columns: the reviewer edits the "<field>_text" cells in place.
SHEET_COLUMNS = (
    ["item", "spec_id", "spec_text", "reviewer"]
    + [f"{f}_text" for f in REVIEW_FIELDS]
    + ["row_status", "notes"]
)
KEY_COLUMNS = ["item", "version", "row_id", "spec_id"]


class ReviewError(ValueError):
    """Raised on malformed review inputs (unknown item, bad status, ...)."""


def load_jsonl(path) -> list[dict]:
    rows = []
    with Path(path).open(encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ReviewError(f"{path}:{n}: invalid JSON ({e})") from e
    return rows


def index_by_id(rows: list[dict], path="") -> dict[str, dict]:
    out = {}
    for r in rows:
        rid = r.get("id")
        if not rid:
            raise ReviewError(f"{path}: record without 'id'")
        if rid in out:
            raise ReviewError(f"{path}: duplicate id '{rid}'")
        out[rid] = r
    return out


def read_csv(path) -> list[dict]:
    # utf-8-sig: tolerate the BOM Excel adds when saving CSV.
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, columns, rows, bom=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def normalize(text) -> str:
    """Normalization used to decide whether a field was really edited:
    case, whitespace, punctuation and Unicode look-alikes are ignored."""
    if text is None:
        return ""
    t = unicodedata.normalize("NFKC", str(text)).lower()
    t = t.replace("—", "-").replace("–", "-")
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def word_edit_distance(a, b) -> int:
    """Word-level Levenshtein distance after normalization."""
    x, y = normalize(a).split(), normalize(b).split()
    prev = list(range(len(y) + 1))
    for i, wa in enumerate(x, 1):
        cur = [i]
        for j, wb in enumerate(y, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (wa != wb)))
        prev = cur
    return prev[-1]


def edit_ratio(a, b) -> float:
    """Normalized word-level Levenshtein distance, 0 (same) .. 1 (all changed)."""
    x, y = normalize(a).split(), normalize(b).split()
    if x == y:
        return 0.0
    if not x or not y:
        return 1.0
    return word_edit_distance(a, b) / max(len(x), len(y))


def field_value(row: dict, field: str) -> str:
    v = row.get(field)
    return "" if v is None else str(v)


# ---------------------------------------------------------------- statistics

def auroc(labels: list[int], scores: list[float]) -> float:
    """Probability that an edited field has a higher 'risk' score than an
    unedited one (ties count 1/2). NaN if only one class is present."""
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return float("nan")
    total = 0.0
    for p in pos:
        for q in neg:
            total += 1.0 if p > q else 0.5 if p == q else 0.0
    return total / (len(pos) * len(neg))


def bootstrap_auroc_ci(labels, scores, n_boot=2000, seed=0, alpha=0.05):
    """Percentile bootstrap CI for AUROC, resampling items with replacement."""
    rng = random.Random(seed)
    n = len(labels)
    vals = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        v = auroc([labels[i] for i in idx], [scores[i] for i in idx])
        if not math.isnan(v):
            vals.append(v)
    if len(vals) < n_boot / 2:
        return float("nan"), float("nan")
    vals.sort()
    lo = vals[int(alpha / 2 * (len(vals) - 1))]
    hi = vals[int((1 - alpha / 2) * (len(vals) - 1))]
    return lo, hi


def precision_recall(labels, predicted):
    tp = sum(1 for y, p in zip(labels, predicted) if y and p)
    fp = sum(1 for y, p in zip(labels, predicted) if not y and p)
    fn = sum(1 for y, p in zip(labels, predicted) if y and not p)
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    return prec, rec, tp, fp, fn


def cohen_kappa(a: list[str], b: list[str]) -> float:
    if len(a) != len(b) or not a:
        return float("nan")
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    if pe == 1:
        return 1.0 if po == 1 else float("nan")
    return (po - pe) / (1 - pe)


def fmt(v, pct=False, nd=2) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "n/a"
    return f"{v:.0%}" if pct else f"{v:.{nd}f}"
