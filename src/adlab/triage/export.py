"""Export the frozen split as observation-only episode files (offline preparation)."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from adlab.triage.observations import export_observations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    split = json.loads(args.split.read_text(encoding="utf-8"))
    ids = split["development_ids"] + split["evaluation_ids"]
    if len(ids) != len(set(ids)) or not ids:
        raise ValueError("Split must have unique, nonempty episode IDs")
    prepared, hashes = {}, {}
    for eid in ids:
        if not isinstance(eid, str) or not re.fullmatch(r"episode-\d{6}", eid):
            raise ValueError("Invalid episode ID")
        data = (args.source / f"{eid}.jsonl").read_bytes()
        records = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
        summaries = [r for r in records if r.get("record_type") == "episode_summary"]
        if len(summaries) != 1 or summaries[0].get("complete") is not True:
            raise ValueError(f"Incomplete source episode: {eid}")
        observation = export_observations(records)
        if observation["episode_id"] != eid:
            raise ValueError("Filename and episode ID mismatch")
        prepared[eid] = json.dumps(observation, ensure_ascii=False, allow_nan=False) + "\n"
        hashes[eid] = {
            "source_sha256": hashlib.sha256(data).hexdigest(),
            "observation_sha256": hashlib.sha256(prepared[eid].encode()).hexdigest(),
        }
    # Validate every source before creating output; never overwrite an earlier export.
    args.output.mkdir(parents=True, exist_ok=False)
    episodes = args.output / "episodes"
    episodes.mkdir()
    for eid, text in prepared.items():
        (episodes / f"{eid}.json").write_text(text, encoding="utf-8")
    manifest = {"export_version": "0.1", "episode_count": len(ids),
                "split_sha256": hashlib.sha256(args.split.read_bytes()).hexdigest(), "hashes": hashes}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(ids)} episodes to {episodes}; manifest is offline provenance, not tool input.")


if __name__ == "__main__":
    main()
