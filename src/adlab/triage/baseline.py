"""Fixed-threshold baseline; no reference labels or learned model inputs."""

import json
from math import cos, sin

from adlab.triage.prediction import validate_prediction
from adlab.triage.taxonomy import FailureDetector

CONFIG = {
    "version": "0.1", "near_miss_ttc_s": 1.5, "stalled_speed_mps": 1.0,
    "stalled_duration_s": 5.0, "lateral_motion_m": 1.0,
    "closing_speed_mps": 0.5, "leader_distance_m": 30.0,
    "evidence_before_s": 5.0, "evidence_after_s": 2.0,
}


def predict(observation):
    states = observation["states"]
    detector = FailureDetector(CONFIG["near_miss_ttc_s"], CONFIG["stalled_speed_mps"],
                               CONFIG["stalled_duration_s"])
    events = [(i, label) for i, s in enumerate(states)
              for label in detector.evaluate(s["time_s"], s["ego"], s["neighbours"])["failure_labels"]]
    collisions = [(i, label) for i, label in events if label == "collision"]
    if not events:
        return None
    i, failure = (collisions or events)[0]
    focal = states[i]
    # Only pre-event states determine contributing factors: collision response
    # motion/deceleration must not be mistaken for pre-collision behaviour.
    before = states[max(0, i - 2):i]
    lateral = closing = False
    if len(before) == 2:
        a, b = (s["ego"] for s in before)
        dx, dy = (b["position_m"][j] - a["position_m"][j] for j in range(2))
        lateral = abs(-sin(a["heading_rad"]) * dx + cos(a["heading_rad"]) * dy) >= CONFIG["lateral_motion_m"]
    if before:
        previous = before[-1]
        ego = previous["ego"]
        hx, hy = cos(ego["heading_rad"]), sin(ego["heading_rad"])
        for other in previous["neighbours"]:
            if ego["lane_index"] is None or ego["lane_index"] != other["lane_index"]:
                continue
            distance = sum((other["position_m"][j] - ego["position_m"][j]) * h
                           for j, h in enumerate((hx, hy)))
            speed = sum((ego["velocity_mps"][j] - other["velocity_mps"][j]) * h
                        for j, h in enumerate((hx, hy)))
            closing |= 0 < distance <= CONFIG["leader_distance_m"] and speed > CONFIG["closing_speed_mps"]
    cause = "uncertain"
    if failure == "off_road":
        cause = "road_boundary_conflict"
    elif failure == "stalled":
        cause = "sustained_low_speed"
    elif lateral != closing:
        cause = "ego_lane_change_conflict" if lateral else "longitudinal_closing"
    result = {"failure_type": failure, "likely_cause": cause,
              "evidence": [max(0, focal["time_s"] - CONFIG["evidence_before_s"]),
                           min(states[-1]["time_s"], focal["time_s"] + CONFIG["evidence_after_s"])]}
    return validate_prediction(json.dumps(result), states[-1]["time_s"])
