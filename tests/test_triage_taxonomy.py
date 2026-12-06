import pytest

from adlab.triage.taxonomy import FailureDetector, forward_ttc

pytestmark = pytest.mark.req("DAT-002")


def vehicle(entity_id="ego", x=0.0, speed=10.0, lane=("a", "b", 0), **changes):
    state = {
        "entity_id": entity_id,
        "position_m": [x, 0.0],
        "velocity_mps": [speed, 0.0],
        "speed_mps": speed,
        "heading_rad": 0.0,
        "length_m": 5.0,
        "lane_index": lane,
        "on_road": True,
        "crashed": False,
    }
    state.update(changes)
    return state


def test_ttc_selects_minimum_valid_leader():
    ego = vehicle(speed=20.0)
    neighbours = [
        vehicle("far", x=35.0, speed=10.0),
        vehicle("near", x=15.0, speed=10.0),
    ]
    ttc, target = forward_ttc(ego, neighbours)
    assert ttc == pytest.approx(1.0)
    assert target == "near"


@pytest.mark.parametrize(
    "other",
    [
        vehicle("behind", x=-10.0),
        vehicle("overlap", x=4.0, speed=0.0),
        vehicle("touching", x=5.0, speed=0.0),
        vehicle("receding", x=20.0, speed=30.0),
        vehicle("same_speed", x=20.0, speed=20.0),
        vehicle("other_lane", x=20.0, speed=0.0, lane=("a", "b", 1)),
    ],
)
def test_invalid_ttc_candidates_are_excluded(other):
    assert forward_ttc(vehicle(speed=20.0), [other]) == (None, None)


def test_no_neighbours():
    assert forward_ttc(vehicle(), []) == (None, None)


def test_ttc_uses_heading_projection():
    ego = vehicle(
        speed=20.0, heading_rad=1.5707963267948966, velocity_mps=[0.0, 20.0]
    )
    other = vehicle(
        "leader", speed=10.0, position_m=[0.0, 15.0], velocity_mps=[0.0, 10.0]
    )
    ttc, target = forward_ttc(ego, [other])
    assert ttc == pytest.approx(1.0)
    assert target == "leader"


@pytest.mark.parametrize(
    ("leader_x", "expected"),
    [(19.0, ["near_miss"]), (20.0, []), (21.0, [])],
)
def test_near_miss_threshold(leader_x, expected):
    result = FailureDetector().evaluate(
        0.0, vehicle(speed=20.0), [vehicle("leader", x=leader_x, speed=10.0)]
    )
    assert result["failure_labels"] == expected


def test_collision_and_offroad_overlap_without_near_miss():
    result = FailureDetector().evaluate(
        0.0,
        vehicle(speed=20.0, crashed=True, on_road=False),
        [vehicle("leader", x=15.0, speed=10.0)],
    )
    assert result["failure_labels"] == ["collision", "off_road"]


def test_stalled_duration_boundary():
    detector = FailureDetector()
    for time_s in range(5):
        assert detector.evaluate(time_s, vehicle(speed=0.0), [])["failure_labels"] == []
    assert detector.evaluate(5.0, vehicle(speed=0.0), [])["failure_labels"] == ["stalled"]


def test_stalled_speed_boundary_resets_timer():
    detector = FailureDetector()
    detector.evaluate(0.0, vehicle(speed=0.0), [])
    detector.evaluate(4.0, vehicle(speed=1.0), [])
    assert detector.evaluate(5.0, vehicle(speed=0.0), [])["failure_labels"] == []
    assert detector.evaluate(9.0, vehicle(speed=0.0), [])["failure_labels"] == []
    assert detector.evaluate(10.0, vehicle(speed=0.0), [])["failure_labels"] == ["stalled"]


@pytest.mark.parametrize("changes", [{"crashed": True}, {"on_road": False}])
def test_collision_or_offroad_resets_stalled_timer(changes):
    detector = FailureDetector()
    detector.evaluate(0.0, vehicle(speed=0.0), [])
    detector.evaluate(4.0, vehicle(speed=0.0, **changes), [])
    assert detector.evaluate(5.0, vehicle(speed=0.0), [])["failure_labels"] == []


def test_repeated_time_is_rejected():
    detector = FailureDetector()
    detector.evaluate(0.0, vehicle(), [])
    with pytest.raises(ValueError, match="strictly increase"):
        detector.evaluate(0.0, vehicle(), [])


def test_new_episode_has_fresh_timer():
    first = FailureDetector()
    first.evaluate(0.0, vehicle(speed=0.0), [])
    first.evaluate(5.0, vehicle(speed=0.0), [])
    second = FailureDetector()
    assert second.evaluate(0.0, vehicle(speed=0.0), [])["failure_labels"] == []