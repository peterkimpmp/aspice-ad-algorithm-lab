"""Strict prediction contract for successful triage runs (MLR-001)."""

import json
import math

FAILURE_TYPES = ("collision", "off_road", "near_miss", "stalled")
CAUSE_TYPES = (
    "longitudinal_closing", "ego_lane_change_conflict", "other_vehicle_path_conflict",
    "road_boundary_conflict", "sustained_low_speed", "uncertain",
)


def _finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def validate_prediction(text, duration_s):
    """Parse one JSON object; never coerce invalid values into a diagnosis."""
    if not _finite_number(duration_s) or duration_s < 0:
        raise ValueError("Duration must be finite and nonnegative")
    try:
        result = json.loads(text, object_pairs_hook=_unique_keys)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Prediction must be JSON") from exc
    if not isinstance(result, dict) or set(result) != {"failure_type", "likely_cause", "evidence"}:
        raise ValueError("Prediction must contain exactly the three required keys")
    if result["failure_type"] not in FAILURE_TYPES:
        raise ValueError("Unknown failure_type")
    if result["likely_cause"] not in CAUSE_TYPES:
        raise ValueError("Unknown likely_cause")
    window = result["evidence"]
    if not isinstance(window, list) or len(window) != 2 or not all(map(_finite_number, window)):
        raise ValueError("Evidence must contain two finite numbers")
    if not 0 <= window[0] <= window[1] <= duration_s:
        raise ValueError("Evidence outside episode bounds or reversed")
    return result
