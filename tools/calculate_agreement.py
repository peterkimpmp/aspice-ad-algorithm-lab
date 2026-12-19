"""Compare saved annotations by episode ID; use only the Python standard library."""

import argparse
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path


def read_records(path):
    records = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        episode_id = row["episode_id"]
        if episode_id in records:
            raise ValueError(f"Duplicate episode ID in {path}: {episode_id}")
        records[episode_id] = row
    return records


def agreement(first, review, first_field, review_field):
    pairs, excluded = [], []
    for episode_id, row in review.items():
        a, b = first[episode_id][first_field], row[review_field]
        if a is None or b is None or a == "" or b == "":
            excluded.append(episode_id)
        else:
            pairs.append((episode_id, a, b))
    n = len(pairs)
    left = Counter(a for _, a, _ in pairs)
    right = Counter(b for _, _, b in pairs)
    matches = sum(a == b for _, a, b in pairs)
    observed = Fraction(matches, n) if n else None
    expected = sum((Fraction(left[c] * right[c], n * n) for c in left), Fraction()) if n else None
    kappa = (observed - expected) / (1 - expected) if n and expected != 1 else None
    return {
        "valid_pairs": n,
        "matches": matches,
        "observed_agreement": float(observed) if observed is not None else None,
        "expected_agreement": float(expected) if expected is not None else None,
        "kappa": float(kappa) if kappa is not None else None,
        "kappa_undefined_reason": "no_valid_pairs" if not n else (
            "expected_agreement_equals_one" if expected == 1 else None
        ),
        "first_category_counts": dict(sorted(left.items())),
        "review_category_counts": dict(sorted(right.items())),
        "excluded_ids": excluded,
        "disagreements": [
            {"episode_id": eid, "first": a, "review": b} for eid, a, b in pairs if a != b
        ],
    }


def calculate(root):
    paths = [root / "first-pass.jsonl", root / "ai-assisted/ai-assisted-review.jsonl"]
    first, review = map(read_records, paths)
    missing = sorted(set(review) - set(first))
    if missing:
        raise ValueError(f"Review IDs missing from first pass: {missing}")
    return {
        "first_count": len(first),
        "review_count": len(review),
        "independent_blind_repeat": False,
        "method": "Unweighted Cohen's kappa; missing values excluded per field; uncertain is a category.",
        "input_sha256": {
            str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths
        },
        "primary_factor": agreement(first, review, "primary_factor", "primary_factor"),
        "failure_type": agreement(first, review, "focal_failure_type", "failure_type"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", type=Path, default=Path(__file__).resolve().parents[1]
                        / "annotations/triage-v0")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(calculate(args.annotations), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
