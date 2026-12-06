"""Collect reproducible HighwayEnv episode logs for DAT-001 and DAT-002."""

import argparse
import json
import platform
import subprocess
from collections import Counter
from importlib.metadata import distributions
from pathlib import Path

import gymnasium as gym
import highway_env  # noqa: F401 -- registers HighwayEnv environments

from adlab.triage.state import StateRecorder, json_value
from adlab.triage.taxonomy import TAXONOMY_VERSION, FailureDetector

SCHEMA_VERSION = "0.1"
ENVIRONMENTS = ("highway-v0", "merge-v1")
FAILURE_CONFIG = {
    "near_miss_ttc_s": 1.5,
    "stalled_speed_mps": 1.0,
    "stalled_duration_s": 5.0,
}


def write_record(stream, record):
    stream.write(
        json.dumps(json_value(record), allow_nan=False, sort_keys=True) + "\n"
    )
    stream.flush()


def runtime_metadata():
    root = Path(__file__).resolve().parents[3]

    def git(*args):
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    packages = {
        dist.metadata["Name"]: dist.version
        for dist in distributions()
        if dist.metadata["Name"]
    }

    return {
        "software_versions": {
            "python": platform.python_version(),
            "packages": dict(sorted(packages.items())),
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": bool(git("status", "--porcelain")),
    }


def collect_episode(env_id, episode_id, seed, max_steps, output_dir, metadata):
    common = {
        "schema_version": SCHEMA_VERSION,
        "episode_id": episode_id,
        "env_id": env_id,
    }
    policy_seed = seed + 1_000_000
    env = None
    steps = 0
    duration = 0.0
    total_reward = 0.0
    terminated = False
    truncated = False
    complete = False
    error = None
    end_reason = "collection_error"
    labels = set()
    first_failure_step = None
    minimum_ttc = None

    def observe(result, step_index):
        nonlocal first_failure_step, minimum_ttc
        labels.update(result["failure_labels"])
        if result["failure_labels"] and first_failure_step is None:
            first_failure_step = step_index
        ttc = result["min_ttc_s"]
        if ttc is not None:
            minimum_ttc = ttc if minimum_ttc is None else min(minimum_ttc, ttc)

    path = output_dir / f"{episode_id}.jsonl"
    with path.open("x", encoding="utf-8") as stream:
        try:
            env = gym.make(env_id)
            env.reset(seed=seed)
            env.action_space.seed(policy_seed)
            base = env.unwrapped
            recorder = StateRecorder(base.vehicle)
            detector = FailureDetector(**FAILURE_CONFIG)
            action_mapping = base.action_type.actions

            initial = recorder.capture(base)
            initial_result = detector.evaluate(
                initial["time_s"], initial["ego"], initial["neighbours"]
            )
            observe(initial_result, 0)

            write_record(
                stream,
                {
                    **common,
                    "record_type": "episode_start",
                    "episode_seed": seed,
                    "policy_seed": policy_seed,
                    "policy_name": "seeded_uniform_random",
                    "policy_config": {
                        "sampling": "uniform over the full discrete action space",
                    },
                    "env_config": base.config,
                    "action_mapping": action_mapping,
                    "max_steps": max_steps,
                    "taxonomy_version": TAXONOMY_VERSION,
                    "failure_config": FAILURE_CONFIG,
                    **metadata,
                    **initial,
                    **initial_result,
                },
            )

            previous_time = initial["time_s"]
            end_reason = "collector_max_steps"

            for step_index in range(1, max_steps + 1):
                action = int(env.action_space.sample())
                _, reward, terminated, truncated, _ = env.step(action)
                state = recorder.capture(base)
                result = detector.evaluate(
                    state["time_s"], state["ego"], state["neighbours"]
                )

                write_record(
                    stream,
                    {
                        **common,
                        "record_type": "step",
                        "step_index": step_index,
                        "dt_s": state["time_s"] - previous_time,
                        "action_id": action,
                        "action_name": action_mapping[action],
                        "reward": float(reward),
                        "terminated": bool(terminated),
                        "truncated": bool(truncated),
                        **state,
                        **result,
                    },
                )

                steps = step_index
                duration = state["time_s"] - initial["time_s"]
                previous_time = state["time_s"]
                total_reward += float(reward)
                observe(result, step_index)

                if terminated or truncated:
                    complete = True
                    if state["ego"]["crashed"]:
                        end_reason = "collision"
                    elif env_id == "merge-v1" and state["ego"]["position_m"][0] > 370:
                        end_reason = "merge_completed"
                    elif (
                        env_id == "highway-v0"
                        and base.config["offroad_terminal"]
                        and not state["ego"]["on_road"]
                    ):
                        end_reason = "offroad_termination"
                    elif truncated:
                        end_reason = "environment_time_limit"
                    else:
                        end_reason = "environment_terminated"
                    break

        # Episode boundary: record unexpected errors as incomplete runs.
        except Exception as exc:  # noqa: BLE001
            complete = False
            end_reason = "collection_error"
            error = f"{type(exc).__name__}: {exc}"
        finally:
            if env is not None:
                env.close()

        summary = {
            **common,
            "record_type": "episode_summary",
            "steps": steps,
            "duration_s": duration,
            "total_reward": total_reward,
            "terminated": bool(terminated),
            "truncated": bool(truncated),
            "end_reason": end_reason,
            "failed": bool(labels),
            "failure_labels": sorted(labels),
            "first_failure_step": first_failure_step,
            "min_ttc_s": minimum_ttc,
            "complete": complete,
            "error": error,
        }
        write_record(stream, summary)

    return summary


def aggregate(summaries):
    complete = [item for item in summaries if item["complete"]]
    failed = [item for item in complete if item["failed"]]
    return {
        "episodes": len(summaries),
        "complete": len(complete),
        "incomplete": len(summaries) - len(complete),
        "failed_complete": len(failed),
        "failures_by_type": dict(
            sorted(Counter(label for item in failed for label in item["failure_labels"]).items())
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=200)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-steps", type=int, default=100)
    parser.add_argument("--output", type=Path, default=Path("outputs/triage"))
    args = parser.parse_args()

    if args.episodes < 2 or args.max_steps < 1 or args.seed < 0:
        parser.error("Use episodes >= 2, max-steps >= 1, and seed >= 0.")

    output_dir = args.output.resolve()
    allowed_root = (Path.cwd() / "outputs").resolve()
    if not output_dir.is_relative_to(allowed_root):
        parser.error("--output must be inside the current project's outputs/ directory.")
    if output_dir.exists():
        parser.error("Output directory already exists; choose a new directory to preserve logs.")

    metadata = runtime_metadata()
    output_dir.mkdir(parents=True)
    summaries = []

    for index in range(args.episodes):
        env_id = ENVIRONMENTS[index % len(ENVIRONMENTS)]
        summary = collect_episode(
            env_id=env_id,
            episode_id=f"episode-{index:06d}",
            seed=args.seed + index,
            max_steps=args.max_steps,
            output_dir=output_dir,
            metadata=metadata,
        )
        summaries.append(summary)
        print(
            f"{index + 1}/{args.episodes} {env_id}: "
            f"{summary['end_reason']} labels={summary['failure_labels']}",
            flush=True,
        )

    report = {
        "schema_version": SCHEMA_VERSION,
        "taxonomy_version": TAXONOMY_VERSION,
        "collection_config": {
            "episodes": args.episodes,
            "seed": args.seed,
            "max_steps": args.max_steps,
            "environments": list(ENVIRONMENTS),
        },
        **metadata,
        **aggregate(summaries),
        "by_environment": {
            env_id: aggregate([item for item in summaries if item["env_id"] == env_id])
            for env_id in ENVIRONMENTS
        },
    }
    (output_dir / "report.json").write_text(
        json.dumps(json_value(report), indent=2, allow_nan=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(aggregate(summaries), indent=2))
    print(f"Logs saved to: {output_dir}")

    return 1 if report["incomplete"] else 0


if __name__ == "__main__":
    raise SystemExit(main())