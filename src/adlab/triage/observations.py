"""Build observation-only inputs and bounded tools without reference access."""

import math
from copy import deepcopy
from itertools import pairwise


def number(value):
    if type(value) not in (int, float):
        raise ValueError("Expected a finite number")
    try:
        valid = math.isfinite(value)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError("Expected a finite number")
    return value


def string(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Expected a nonempty string")
    return value


def vector(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("Expected a two-number vector")
    return [number(v) for v in value]


def geometry(entity):
    # Construct each field; never copy arbitrary nested objects.
    result = {"entity_id": string(entity["entity_id"]), "position_m": vector(entity["position_m"])}
    for key in ("heading_rad", "length_m", "width_m"):
        result[key] = number(entity[key])
    if result["length_m"] <= 0 or result["width_m"] <= 0:
        raise ValueError("Entity dimensions must be positive")
    return result


def vehicle(entity):
    result = geometry(entity)
    result["velocity_mps"] = vector(entity["velocity_mps"])
    result["speed_mps"] = number(entity["speed_mps"])
    lane = entity["lane_index"]
    if lane is not None:
        if not isinstance(lane, list) or len(lane) != 3:
            raise ValueError("Invalid lane index")
        if any(type(v) not in (str, int) for v in lane[:2]) or type(lane[2]) is not int:
            raise ValueError("Invalid lane index components")
    result["lane_index"] = deepcopy(lane)
    for key in ("on_road", "crashed"):
        if type(entity[key]) is not bool:
            raise ValueError("State flags must be booleans")
        result[key] = entity[key]
    return result


def state(record, index):
    action = "RESET" if index == 0 else record["action_name"]
    if action not in ("RESET", "LANE_LEFT", "LANE_RIGHT", "FASTER", "SLOWER", "IDLE"):
        raise ValueError("Unknown action")
    objects = []
    for obj in record["road_objects"]:
        objects.append({**geometry(obj), "object_type": string(obj["object_type"])})
    return {
        "step_index": index, "time_s": number(record["time_s"]), "action_name": action,
        "ego": vehicle(record["ego"]), "neighbours": [vehicle(v) for v in record["neighbours"]],
        "road_objects": objects,
    }


def export_observations(records):
    """Drop all metadata/labels except the explicitly reconstructed observation fields."""
    records = list(records)
    if not records or records[0].get("record_type") != "episode_start":
        raise ValueError("Expected episode_start first")
    if sum(r.get("record_type") == "episode_start" for r in records) != 1:
        raise ValueError("Expected one episode_start")
    episode_id, env_id = (string(records[0][k]) for k in ("episode_id", "env_id"))
    if env_id not in ("highway-v0", "merge-v1"):
        raise ValueError("Unsupported environment")
    states = []
    ended = False
    for record in records:
        if record.get("episode_id") != episode_id or record.get("env_id") != env_id:
            raise ValueError("Mixed episode metadata")
        kind = record.get("record_type")
        if kind == "episode_summary":
            if ended:
                raise ValueError("Duplicate summary")
            ended = True
            continue  # Never use summary values, even to choose a window.
        if ended or kind not in ("episode_start", "step"):
            raise ValueError("Unexpected record order/type")
        index = len(states)
        if index and (type(record["step_index"]) is not int or record["step_index"] != index):
            raise ValueError("Nonconsecutive step index")
        current = state(record, index)
        if current["time_s"] < 0 or (states and current["time_s"] <= states[-1]["time_s"]):
            raise ValueError("Times must increase and be nonnegative")
        states.append(current)
    if states[0]["time_s"] != 0:
        raise ValueError("Expected simulation time zero at reset")
    return {"episode_id": episode_id, "env_id": env_id, "states": states}


class EpisodeTools:
    """Bind one sanitized episode in memory; expose no filesystem or reference lookup."""

    def __init__(self, observation, max_states=64, max_window_s=60):
        if type(max_states) is not int or max_states < 1 or number(max_window_s) <= 0:
            raise ValueError("Invalid query limits")
        records = [
            {**s, "record_type": "episode_start" if i == 0 else "step",
             "episode_id": observation["episode_id"], "env_id": observation["env_id"]}
            for i, s in enumerate(observation["states"])
        ]
        clean = export_observations(records)
        if clean != observation:
            raise ValueError("Tool input must be an unmodified observation export")
        self._observation = deepcopy(clean)
        self._max_states = max_states
        self._max_window_s = max_window_s

    def get_episode_summary(self):
        states = self._observation["states"]
        speeds = [s["ego"]["speed_mps"] for s in states]
        transitions = [
            {"t_start": a["time_s"], "t_end": b["time_s"],
             "from_lane": a["ego"]["lane_index"], "to_lane": b["ego"]["lane_index"],
             "from_position_m": a["ego"]["position_m"], "to_position_m": b["ego"]["position_m"]}
            for a, b in pairwise(states) if a["ego"]["lane_index"] != b["ego"]["lane_index"]
        ]
        return deepcopy({
            "episode_id": self._observation["episode_id"], "env_id": self._observation["env_id"],
            "duration_s": states[-1]["time_s"], "state_count": len(states),
            "ego_speed_range_mps": [min(speeds), max(speeds)],
            "initial_ego": states[0]["ego"], "final_ego": states[-1]["ego"],
            "lane_index_transitions": transitions,
        })

    def get_states_between(self, t_start, t_end):
        start, end = number(t_start), number(t_end)
        states = self._observation["states"]
        if not 0 <= start <= end <= states[-1]["time_s"]:
            raise ValueError("Invalid query bounds")
        if end - start > self._max_window_s:
            raise ValueError(f"Query window too wide; maximum is {self._max_window_s} seconds")
        selected = [s for s in states if start <= s["time_s"] <= end]
        if len(selected) > self._max_states:
            raise ValueError("Too many states; request smaller intervals")
        return deepcopy({"t_start": start, "t_end": end, "states": selected})
