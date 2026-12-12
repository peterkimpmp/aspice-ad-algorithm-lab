import pytest

from adlab.triage.metrics import classification, evaluate, interval_iou
from adlab.triage.prediction import FAILURE_TYPES

pytestmark = pytest.mark.req("MLR-002")


def ref(eid):
    return {"episode_id": eid, "focal_failure_type": "collision", "primary_factor": "uncertain",
            "evidence_start_s": 5, "evidence_end_s": 7}


def run(eid):
    return {"episode_id": eid, "status": "ok", "prediction": {
        "failure_type": "collision", "likely_cause": "uncertain", "evidence": [5, 7]},
        "latency_s": 1, "cost_usd": 0, "input_tokens": 0, "output_tokens": 0}


def test_fixed_macro_does_not_hide_absent_classes():
    result = classification([("collision", "collision")], FAILURE_TYPES)
    assert result["macro_f1"] == 0.25
    assert result["supported_class_macro_f1"] == 1


def test_missing_run_is_false_negative_and_miss_not_dropped():
    result = evaluate([ref("a"), ref("b")], [run("a")], {"a": 10, "b": 10})
    assert result["failure_type"]["per_class"]["collision"]["f1"] == pytest.approx(2 / 3)
    assert result["failure_type"]["confusion_matrix"][0][-1] == 1
    assert result["evidence"]["hit_rate"] == 0.5
    assert result["accounting"]["cost_usd"]["total"] is None
    assert result["accounting"]["latency_s"]["unknown_runs"] == 1


@pytest.mark.parametrize("status", ["error", "abstention", "ok"])
def test_invalid_predictions_count_as_misses_but_costs_remain(status):
    r = run("a")
    r.update(status=status, cost_usd=0.1)
    r["prediction"]["evidence"] = [9, 2]
    result = evaluate([ref("a")], [r], {"a": 10})
    assert result["invalid_or_missing_ids"] == ["a"]
    assert result["evidence"]["hit_rate"] == 0
    assert result["accounting"]["cost_usd"]["total"] == 0.1


@pytest.mark.parametrize("a,b,expected", [
    ([5, 7], [6, 8], 1 / 3), ([5, 7], [5, 9], 0.5),
    ([5, 7], [0, 20], 0.1), ([1, 1], [1, 1], 1),
    ([1, 1], [0, 2], 0), ([0, 1], [1, 2], 0),
])
def test_iou_boundaries(a, b, expected):
    assert interval_iou(a, b) == pytest.approx(expected)


def test_missing_reference_window_is_excluded_only_from_evidence():
    label = ref("a")
    label["evidence_start_s"] = None
    result = evaluate([label], [run("a")], {"a": 10})
    assert result["evidence"]["denominator"] == 0
    assert result["evidence"]["hit_rate"] is None
    assert result["failure_type"]["valid_references"] == 1


def test_duplicate_run_rejected():
    with pytest.raises(ValueError):
        evaluate([ref("a")], [run("a"), run("a")], {"a": 10})
