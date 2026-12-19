"""Operational failure labels defined by DAT-002."""

from math import cos, isfinite, sin

TAXONOMY_VERSION = "0.1"


def forward_ttc(ego, neighbours):
    """Return minimum valid forward TTC and its target ID, or (None, None)."""
    hx = cos(ego["heading_rad"])
    hy = sin(ego["heading_rad"])
    best_ttc = None
    target_id = None

    for other in neighbours:
        if ego["lane_index"] is None or other["lane_index"] is None:
            continue
        if tuple(other["lane_index"]) != tuple(ego["lane_index"]):
            continue

        dx = other["position_m"][0] - ego["position_m"][0]
        dy = other["position_m"][1] - ego["position_m"][1]
        distance = dx * hx + dy * hy
        gap = distance - (ego["length_m"] + other["length_m"]) / 2

        dvx = ego["velocity_mps"][0] - other["velocity_mps"][0]
        dvy = ego["velocity_mps"][1] - other["velocity_mps"][1]
        closing_speed = dvx * hx + dvy * hy

        if distance <= 0 or gap <= 0 or closing_speed <= 1e-6:
            continue

        ttc = gap / closing_speed
        if best_ttc is None or ttc < best_ttc:
            best_ttc = ttc
            target_id = other["entity_id"]

    return best_ttc, target_id


class FailureDetector:
    """Track failure labels at initial and post-action recorded states."""

    def __init__(self, near_miss_ttc_s=1.5, stalled_speed_mps=1.0, stalled_duration_s=5.0):
        values = (near_miss_ttc_s, stalled_speed_mps, stalled_duration_s)
        if not all(isfinite(value) and value > 0 for value in values):
            raise ValueError("Failure thresholds must be finite and positive.")

        self.near_miss_ttc_s = near_miss_ttc_s
        self.stalled_speed_mps = stalled_speed_mps
        self.stalled_duration_s = stalled_duration_s
        self._slow_since = None
        self._last_time = None

    def evaluate(self, time_s, ego, neighbours):
        """Evaluate one state; times must increase within an episode."""
        if not isfinite(time_s) or time_s < 0:
            raise ValueError("Simulation time must be finite and non-negative.")
        if self._last_time is not None and time_s <= self._last_time:
            raise ValueError("Simulation time must strictly increase.")
        self._last_time = time_s

        ttc, target_id = forward_ttc(ego, neighbours)
        labels = []

        if ego["crashed"]:
            labels.append("collision")
        if not ego["on_road"]:
            labels.append("off_road")
        if not ego["crashed"] and ttc is not None and 0 < ttc < self.near_miss_ttc_s:
            labels.append("near_miss")

        slow = (
            ego["on_road"]
            and not ego["crashed"]
            and ego["speed_mps"] < self.stalled_speed_mps
        )
        if slow:
            if self._slow_since is None:
                self._slow_since = time_s
            if time_s - self._slow_since >= self.stalled_duration_s:
                labels.append("stalled")
        else:
            self._slow_since = None

        return {
            "min_ttc_s": ttc,
            "ttc_target_id": target_id,
            "failure_labels": labels,
        }