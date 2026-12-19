"""Freeze a reproducible exploratory split of the 20 existing references."""

import argparse
import hashlib
import json
from pathlib import Path


def make_split(source, seed=11):
    rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = [row["episode_id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate episode IDs")
    groups = {env: [] for env in ("highway-v0", "merge-v1")}
    for row in rows:
        if row["env_id"] not in groups:
            raise ValueError("Unknown environment")
        groups[row["env_id"]].append(row["episode_id"])
    if any(len(group) != 10 for group in groups.values()):
        raise ValueError("Expected ten episodes per environment")
    development, evaluation = [], []
    for group in groups.values():
        ordered = sorted(group, key=lambda eid: (hashlib.sha256(f"{seed}:{eid}".encode()).hexdigest(), eid))
        development.extend(ordered[:5])
        evaluation.extend(ordered[5:])
    return {
        "version": "0.1", "seed": seed,
        "method": "Per-environment SHA-256(seed:episode_id) rank; first five development, next five evaluation",
        "reference_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "reference_status": "provisional_ai_assisted",
        "prior_exposure": "All 20 episodes previously inspected; evaluation is exploratory, not unseen",
        "development_ids": development, "evaluation_ids": evaluation,
    }


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=root / "annotations/triage-v0/first-pass.jsonl")
    parser.add_argument("--output", type=Path, default=root / "annotations/triage-v0/a3-split.json")
    args = parser.parse_args()
    result = json.dumps(make_split(args.source), ensure_ascii=False, indent=2) + "\n"
    if args.output.exists():
        if args.output.read_text(encoding="utf-8") != result:
            raise ValueError("Existing split differs; preserve it and create a separately versioned output")
    else:
        args.output.write_text(result, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
