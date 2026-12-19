from copy import deepcopy

import pytest

from adlab.triage.observations import EpisodeTools, export_observations

pytestmark = pytest.mark.req("DAT-003")


def records():
    ego = {"entity_id": "ego", "position_m": [0, 4], "velocity_mps": [20, 0],
           "speed_mps": 20, "heading_rad": 0, "length_m": 5, "width_m": 2,
           "lane_index": ["a", "b", 1], "on_road": True, "crashed": False}
    common = {"episode_id": "episode-000001", "env_id": "merge-v1"}
    start = {**common, "record_type": "episode_start", "time_s": 0,
             "ego": ego, "neighbours": [dict(ego, entity_id="vehicle-0000")],
             "road_objects": [dict(ego, entity_id="object-0000", object_type="Obstacle")]}
    step = deepcopy(start)
    step.update(record_type="step", step_index=1, time_s=1, action_name="LANE_RIGHT")
    step["ego"].update(position_m=[20, 7.4], lane_index=["a", "b", 2])
    return [start, step, {**common, "record_type": "episode_summary", "complete": True}]


def test_recursive_allowlist_removes_labels_at_every_entity_level():
    original = records()
    polluted = deepcopy(original)
    secret = {"human_cause": "secret", "failure_labels": ["collision"], "min_ttc_s": 0.1,
              "reward": 7, "evidence": [0, 1], "confidence": "high", "unknown_future_field": "secret"}
    for r in polluted:
        r.update(secret)
        if "ego" in r:
            for entity in [r["ego"], *r["neighbours"], *r["road_objects"]]:
                entity.update(secret)
    clean = export_observations(original)
    assert export_observations(polluted) == clean
    a, b = EpisodeTools(clean), EpisodeTools(export_observations(polluted))
    assert a.get_episode_summary() == b.get_episode_summary()
    assert a.get_states_between(0, 1) == b.get_states_between(0, 1)


def test_nested_data_in_allowed_scalar_is_rejected():
    raw = records()
    raw[0]["ego"]["speed_mps"] = {"label": "secret"}
    with pytest.raises(ValueError):
        export_observations(raw)


def test_summary_is_observational_and_returns_copies():
    tools = EpisodeTools(export_observations(records()))
    summary = tools.get_episode_summary()
    assert summary["duration_s"] == 1
    assert summary["ego_speed_range_mps"] == [20, 20]
    assert len(summary["lane_index_transitions"]) == 1
    summary["final_ego"]["crashed"] = True
    assert tools.get_episode_summary()["final_ego"]["crashed"] is False


def test_queries_are_inclusive_and_do_not_mutate_input():
    observation = export_observations(records())
    tools = EpisodeTools(observation)
    observation["states"][0]["ego"]["speed_mps"] = 999
    selected = tools.get_states_between(0, 0)["states"]
    assert len(selected) == 1 and selected[0]["ego"]["speed_mps"] == 20
    selected.clear()
    assert len(tools.get_states_between(0, 1)["states"]) == 2
    assert tools.get_states_between(0.2, 0.8)["states"] == []


@pytest.mark.parametrize("start,end", [(-1, 1), (1, 0), (0, 2), (True, 1), (0, float("nan"))])
def test_invalid_queries_rejected(start, end):
    with pytest.raises(ValueError):
        EpisodeTools(export_observations(records())).get_states_between(start, end)


def test_query_limits_fail_explicitly_without_silent_truncation():
    observation = export_observations(records())
    with pytest.raises(ValueError, match="Too many states"):
        EpisodeTools(observation, max_states=1).get_states_between(0, 1)
    with pytest.raises(ValueError, match="too wide"):
        EpisodeTools(observation, max_window_s=0.5).get_states_between(0, 1)


def test_tools_reject_unexpected_export_fields():
    observation = export_observations(records())
    observation["states"][0]["ego"]["human_label"] = "collision"
    with pytest.raises(ValueError, match="unmodified"):
        EpisodeTools(observation)


@pytest.mark.parametrize("mutation", ["time", "episode", "index"])
def test_bad_episode_sequence_rejected(mutation):
    raw = records()
    if mutation == "time":
        raw[1]["time_s"] = 0
    elif mutation == "episode":
        raw[1]["episode_id"] = "episode-000002"
    else:
        raw[1]["step_index"] = 4
    with pytest.raises(ValueError):
        export_observations(raw)
