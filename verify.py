"""Recompute the paired comparisons using only Python's standard library."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCORES = ("fresh", "routed_parts", "ordinary_parts", "routed_full")


def validate(rows):
    lock = json.loads((ROOT / "research/lock.json").read_text())
    if len(rows) != lock["n"] or {r["id"] for r in rows} != set(lock["ids"]):
        raise ValueError("Missing or repeated question ID")
    if len({r["group"] for r in rows if r["group"]}) != len(rows):
        raise ValueError("Expected distinct question groups")
    for row in rows:
        for key in ("ordinary", "routed"):
            if len(row[key]) != 3 or set(row[key]) - set("CWX"):
                raise ValueError(f"Invalid candidate codes for {row['id']}")
        if any(row[key] not in ("0", "1") for key in SCORES):
            raise ValueError(f"Invalid final score for {row['id']}")


def read_rows():
    with (ROOT / "results/phase1.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    validate(rows)
    return rows


def compare(rows, baseline):
    pairs = [(int(r["routed_parts"]), int(r[baseline])) for r in rows]
    wins, losses = pairs.count((1, 0)), pairs.count((0, 1))
    n = wins + losses
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(min(wins, losses) + 1)) / 2**n)
    return sum(a for a, _ in pairs), sum(b for _, b in pairs), wins, losses, p


if __name__ == "__main__":
    rows = read_rows()
    www = [r for r in rows if r["routed"] == "WWW"]
    audit = json.loads((ROOT / "research/fase2/results/audit.json").read_text())
    for key, subset, base in (("WWW", www, "fresh"), ("H2", rows, "ordinary_parts")):
        a, b, w, l, p = compare(subset, base)
        delta = 100 * (a - b) / len(subset)
        ref = audit[key]
        table = [len(subset) - w - l - (a - w), l, w, a - w]
        if table != ref["table"] or not math.isclose(p, ref["p"]):
            raise ValueError("Mismatch with independent re-scoring")
        print(f"{key} vs {base} | n={len(subset)} | {a} vs {b} correct | "
              f"{w} wins, {l} losses | {delta:+.2f} pp | exact p={p:.5f}")
