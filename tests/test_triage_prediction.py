import json

import pytest

from adlab.triage.prediction import validate_prediction

pytestmark = pytest.mark.req("MLR-001")


def prediction(**changes):
    return json.dumps(dict(failure_type="collision", likely_cause="uncertain", evidence=[0, 5], **changes))


def test_valid_boundary_window():
    assert validate_prediction(prediction(), 5)["evidence"] == [0, 5]


@pytest.mark.parametrize("field,value", [
    ("failure_type", "rear_end"), ("likely_cause", "driver_inattention"),
    ("evidence", [True, 5]), ("evidence", [0, float("inf")]),
    ("evidence", [float("nan"), 5]), ("evidence", [-1, 5]),
    ("evidence", [4, 3]), ("evidence", [0, 6]), ("evidence", [0]),
])
def test_reject_invalid_fields(field, value):
    data = json.loads(prediction())
    data[field] = value
    with pytest.raises(ValueError):
        validate_prediction(json.dumps(data), 5)


@pytest.mark.parametrize("text", [
    '{}', '[]', '```json\n{}\n```',
    '{"failure_type":"collision","failure_type":"near_miss","likely_cause":"uncertain","evidence":[0,1]}',
])
def test_reject_invalid_json_contract(text):
    with pytest.raises(ValueError):
        validate_prediction(text, 5)


def test_reject_extra_key():
    with pytest.raises(ValueError):
        validate_prediction(prediction(explanation="extra"), 5)
