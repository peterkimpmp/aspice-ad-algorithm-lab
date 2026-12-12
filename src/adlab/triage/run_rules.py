"""Run fixed rules, then score saved predictions against provisional references."""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

from adlab.triage.baseline import CONFIG, predict
from adlab.triage.metrics import evaluate
from adlab.triage.observations import EpisodeTools


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--subset", choices=("development", "evaluation"), default="development")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("Use a new output directory")
    split = json.loads(args.split.read_text())
    if digest(args.references) != split["reference_sha256"]:
        raise ValueError("Reference hash differs from frozen split")
    if set(split["development_ids"]) & set(split["evaluation_ids"]):
        raise ValueError("Overlapping split")
    ids = split[f"{args.subset}_ids"]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate selected IDs")
    runs, durations, input_hashes = [], {}, {}
    for eid in ids:
        # Only allow IDs of the collection's established format as filenames.
        if not (eid.startswith("episode-") and len(eid) == 14 and eid[8:].isdigit()):
            raise ValueError("Invalid episode ID")
        path = args.observations / f"{eid}.json"
        observation = json.loads(path.read_text())
        if observation["episode_id"] != eid:
            raise ValueError("Observation ID mismatch")
        EpisodeTools(observation)  # Reject unsanitized inputs before inference.
        input_hashes[eid] = digest(path)
        durations[eid] = observation["states"][-1]["time_s"]
        start = perf_counter()
        try:
            prediction = predict(observation)
            status, error = ("ok" if prediction else "abstention"), None
        except (ValueError, KeyError, TypeError, OverflowError) as exc:
            prediction, status, error = None, "error", str(exc)
        runs.append({"episode_id": eid, "status": status, "prediction": prediction, "error": error,
                     "latency_s": perf_counter() - start, "cost_usd": 0.0,
                     "input_tokens": 0, "output_tokens": 0})
    # References enter only the scorer, after every prediction has been made.
    reference_rows = [json.loads(line) for line in args.references.read_text().splitlines() if line.strip()]
    ref_map = {r["episode_id"]: r for r in reference_rows}
    if len(ref_map) != len(reference_rows):
        raise ValueError("Duplicate reference IDs")
    result = evaluate([ref_map[eid] for eid in ids], runs, durations)
    result["metadata"] = {
        "method": "threshold_rules", "model": None, "subset": args.subset,
        "executed_at": datetime.now(ZoneInfo("Asia/Seoul")).isoformat(),
        "config": CONFIG, "reference_sha256": digest(args.references), "split_sha256": digest(args.split),
        "observation_sha256": input_hashes,
        "code_sha256": {p.name: digest(p) for p in Path(__file__).parent.glob("*.py")},
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "git_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()),
        "python": platform.python_version(), "platform": platform.platform(),
        "argv": sys.argv,
        "latency_scope": "predict call including detector and JSON validation; excludes file IO and scoring",
        "cost_scope": "API cost only; local compute cost not measured",
        "reference_status": split["reference_status"], "prior_exposure": split["prior_exposure"],
    }
    args.output.mkdir(parents=True)
    (args.output / "runs.jsonl").write_text(''.join(json.dumps(r, allow_nan=False) + '\n' for r in runs))
    (args.output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({"subset": args.subset, "runs": len(runs),
                      "failure_macro_f1": result["failure_type"]["macro_f1"],
                      "cause_macro_f1": result["likely_cause"]["macro_f1"],
                      "evidence_hit_rate": result["evidence"]["hit_rate"]}, indent=2))


if __name__ == "__main__":
    main()
