import pytest

from adlab.triage.baseline import predict

pytestmark = pytest.mark.req("MLR-001")


def state(t, *, crashed=False, y=0, leader=True, speed=20, on_road=True):
    ego = {"entity_id": "ego", "position_m": [20 * t, y], "velocity_mps": [speed, 0],
           "speed_mps": speed, "heading_rad": 0, "length_m": 5,
           "lane_index": ["a", "b", 0], "on_road": on_road, "crashed": crashed}
    other = dict(ego, entity_id="other", position_m=[20 * t + 15, y], velocity_mps=[10, 0])
    return {"time_s": t, "ego": ego, "neighbours": [other] if leader else []}


def test_later_collision_takes_priority_over_earlier_near_miss():
    result = predict({"states": [state(0), state(1), state(2, crashed=True)]})
    assert result == {"failure_type": "collision", "likely_cause": "longitudinal_closing", "evidence": [0, 2]}


def test_collision_response_motion_does_not_create_lane_change_cause():
    result = predict({"states": [state(0), state(1), state(2, crashed=True, y=4)]})
    assert result["likely_cause"] == "longitudinal_closing"


def test_competing_thresholds_return_uncertain():
    result = predict({"states": [state(0), state(1, y=2), state(2, crashed=True, y=4)]})
    assert result["likely_cause"] == "uncertain"


def test_no_failure_abstains():
    assert predict({"states": [state(0, leader=False), state(1, leader=False)]}) is None


def test_stalled_uses_duration_boundary():
    result = predict({"states": [state(t, leader=False, speed=0) for t in range(6)]})
    assert result["failure_type"] == "stalled"
    assert result["likely_cause"] == "sustained_low_speed"


def test_earliest_noncollision_event_and_tie_order():
    result = predict({"states": [state(0, on_road=False), state(1)]})
    assert result["failure_type"] == "off_road"
