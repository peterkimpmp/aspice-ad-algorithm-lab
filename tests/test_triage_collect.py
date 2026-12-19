import json

import pytest

pytest.importorskip("highway_env")

from adlab.triage.collect import aggregate, collect_episode


def read_records(path):
    def reject_nonfinite(value):
        raise ValueError(f"Non-standard JSON number: {value}")

    return [
        json.loads(line, parse_constant=reject_nonfinite)
        for line in path.read_text(encoding="utf-8").splitlines()
    ]


def run_episode(output_dir, env_id, max_steps=100):
    output_dir.mkdir()
    summary = collect_episode(
        env_id=env_id,
        episode_id="test-episode",
        seed=0,
        max_steps=max_steps,
        output_dir=output_dir,
        metadata={},
    )
    records = read_records(output_dir / "test-episode.jsonl")
    return summary, records


@pytest.mark.req("DAT-001")
@pytest.mark.parametrize("env_id", ["highway-v0", "merge-v1"])
def test_log_structure_and_summary(tmp_path, env_id):
    summary, records = run_episode(tmp_path / "logs", env_id)

    assert summary["complete"], summary["error"]
    assert records[0]["record_type"] == "episode_start"
    assert records[-1] == summary
    steps = records[1:-1]
    assert all(record["record_type"] == "step" for record in steps)
    assert len(steps) == summary["steps"]
    assert [record["step_index"] for record in steps] == list(
        range(1, len(steps) + 1)
    )
    assert summary["total_reward"] == pytest.approx(
        sum(record["reward"] for record in steps)
    )

    previous_time = records[0]["time_s"]
    for record in steps:
        assert record["time_s"] > previous_time
        assert record["dt_s"] == pytest.approx(record["time_s"] - previous_time)
        previous_time = record["time_s"]

        ids = [record["ego"]["entity_id"]] + [
            neighbour["entity_id"] for neighbour in record["neighbours"]
        ]
        assert len(ids) == len(set(ids))
        assert record["ego"]["entity_id"] == "ego"

    assert summary["duration_s"] == pytest.approx(
        steps[-1]["time_s"] - records[0]["time_s"]
    )

    labels = set()
    first_failure = None
    for index, record in enumerate(records[:-1]):
        labels.update(record["failure_labels"])
        if record["failure_labels"] and first_failure is None:
            first_failure = index

    assert summary["failure_labels"] == sorted(labels)
    assert summary["failed"] == bool(labels)
    assert summary["first_failure_step"] == first_failure


@pytest.mark.req("DAT-001")
@pytest.mark.parametrize("env_id", ["highway-v0", "merge-v1"])
def test_same_seeds_reproduce_records(tmp_path, env_id):
    first_summary, first_records = run_episode(tmp_path / "first", env_id)
    second_summary, second_records = run_episode(tmp_path / "second", env_id)

    assert first_summary["complete"], first_summary["error"]
    assert second_summary["complete"], second_summary["error"]
    assert first_records == second_records


@pytest.mark.req("DAT-001")
def test_step_limit_marks_episode_incomplete(tmp_path):
    summary, records = run_episode(tmp_path / "limited", "highway-v0", max_steps=1)

    assert not summary["complete"]
    assert summary["end_reason"] == "collector_max_steps"
    assert summary["steps"] == 1
    assert len(records) == 3


@pytest.mark.req("DAT-001")
def test_invalid_environment_records_error_summary(tmp_path):
    summary, records = run_episode(tmp_path / "error", "missing-triage-env-v0")

    assert not summary["complete"]
    assert summary["end_reason"] == "collection_error"
    assert summary["error"]
    assert summary["steps"] == 0
    assert records == [summary]


@pytest.mark.req("DAT-002")
def test_aggregate_counts_unique_complete_failed_episodes():
    summaries = [
        {
            "complete": True,
            "failed": True,
            "failure_labels": ["collision", "near_miss"],
        },
        {
            "complete": True,
            "failed": False,
            "failure_labels": [],
        },
        {
            "complete": False,
            "failed": True,
            "failure_labels": ["collision"],
        },
    ]

    result = aggregate(summaries)

    assert result["episodes"] == 3
    assert result["complete"] == 2
    assert result["incomplete"] == 1
    assert result["failed_complete"] == 1
    assert result["failures_by_type"] == {"collision": 1, "near_miss": 1}