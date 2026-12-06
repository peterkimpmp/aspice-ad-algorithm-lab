"""Convert simulator state into the world-frame schema defined by DAT-001."""

import math

import numpy as np


def json_value(value):
    """Convert supported values into strict JSON-compatible values."""
    if isinstance(value, np.ndarray):
        return json_value(value.tolist())
    if isinstance(value, np.generic):
        return json_value(value.item())
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite numbers are not permitted in logs.")
        return value
    if isinstance(value, (list, tuple)):
        return [json_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): json_value(item) for key, item in value.items()}
    raise TypeError(f"Unsupported JSON value: {type(value).__name__}")


class StateRecorder:
    """Assign stable IDs and capture states within one episode."""

    def __init__(self, ego):
        self.ego = ego
        self._entities = []
        self._ids = []

        self._register(ego, "ego")

    def _register(self, entity, name):
        self._entities.append(entity)
        self._ids.append(name)
        return name

    def _entity_id(self, entity, prefix):
        for known, name in zip(self._entities, self._ids, strict=True):
            if known is entity:
                return name

        number = sum(name.startswith(f"{prefix}-") for name in self._ids)
        return self._register(entity, f"{prefix}-{number:04d}")

    def _geometry(self, entity, prefix):
        return {
            "entity_id": self._entity_id(entity, prefix),
            "position_m": json_value(entity.position),
            "heading_rad": float(entity.heading),
            "length_m": float(entity.LENGTH),
            "width_m": float(entity.WIDTH),
        }

    def _vehicle(self, vehicle):
        state = self._geometry(vehicle, "vehicle")
        state.update(
            {
                "velocity_mps": json_value(vehicle.velocity),
                "speed_mps": float(vehicle.speed),
                "lane_index": json_value(vehicle.lane_index),
                "on_road": bool(vehicle.on_road),
                "crashed": bool(vehicle.crashed),
            }
        )

        if vehicle is self.ego:
            state["steering_rad"] = json_value(vehicle.action.get("steering"))
            state["acceleration_mps2"] = json_value(
                vehicle.action.get("acceleration")
            )

        return state

    def capture(self, base):
        """Capture initial or post-action state from an unwrapped environment."""
        neighbours = [
            self._vehicle(vehicle)
            for vehicle in base.road.vehicles
            if vehicle is not self.ego
        ]

        road_objects = []
        for obj in base.road.objects:
            state = self._geometry(obj, "object")
            state["object_type"] = type(obj).__name__
            road_objects.append(state)

        return json_value(
            {
                "time_s": float(base.time),
                "ego": self._vehicle(self.ego),
                "neighbours": neighbours,
                "road_objects": road_objects,
            }
        )