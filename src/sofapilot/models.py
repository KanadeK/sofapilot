"""Typed scenario model and JSON-boundary validation."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_EXPANDED_STATES = 500_000
MAX_GRID_STATES = 2_000_000


class ScenarioError(ValueError):
    """Raised when external scenario data violates the v0.1 contract."""


@dataclass(frozen=True, slots=True)
class World:
    width: float
    height: float


@dataclass(frozen=True, slots=True)
class Item:
    name: str
    width: float
    depth: float
    clearance: float


@dataclass(frozen=True, slots=True)
class Pose:
    x: float
    y: float
    angle_degrees: float


@dataclass(frozen=True, slots=True)
class Obstacle:
    name: str
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True, slots=True)
class SearchConfig:
    xy_step: float
    angle_step_degrees: float
    max_expanded_states: int


@dataclass(frozen=True, slots=True)
class Scenario:
    name: str
    units: str
    world: World
    item: Item
    start: Pose
    goal: Pose
    obstacles: tuple[Obstacle, ...]
    search: SearchConfig


def _mapping(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ScenarioError(f"{path} must be an object")
    return value


def _required(mapping: Mapping[str, object], key: str, path: str) -> object:
    if key not in mapping:
        raise ScenarioError(f"{path}.{key} is required")
    return mapping[key]


def _text(mapping: Mapping[str, object], key: str, path: str) -> str:
    value = _required(mapping, key, path)
    if not isinstance(value, str) or not value.strip():
        raise ScenarioError(f"{path}.{key} must be a non-empty string")
    return value


def _number(mapping: Mapping[str, object], key: str, path: str) -> float:
    value = _required(mapping, key, path)
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ScenarioError(f"{path}.{key} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ScenarioError(f"{path}.{key} must be finite")
    return result


def _positive(mapping: Mapping[str, object], key: str, path: str) -> float:
    value = _number(mapping, key, path)
    if value <= 0:
        raise ScenarioError(f"{path}.{key} must be greater than zero")
    return value


def _non_negative(mapping: Mapping[str, object], key: str, path: str) -> float:
    value = _number(mapping, key, path)
    if value < 0:
        raise ScenarioError(f"{path}.{key} must be zero or greater")
    return value


def _pose(mapping: Mapping[str, object], path: str) -> Pose:
    angle = _number(mapping, "angle_degrees", path)
    if not 0 <= angle < 180:
        raise ScenarioError(f"{path}.angle_degrees must be in [0, 180)")
    return Pose(
        x=_number(mapping, "x", path),
        y=_number(mapping, "y", path),
        angle_degrees=angle,
    )


def _is_aligned(value: float, step: float) -> bool:
    return math.isclose(value / step, round(value / step), abs_tol=1e-9)


def scenario_from_mapping(value: object) -> Scenario:
    """Validate an external mapping and return an immutable scenario."""

    root = _mapping(value, "scenario")
    world_data = _mapping(_required(root, "world", "scenario"), "world")
    world = World(
        width=_positive(world_data, "width", "world"),
        height=_positive(world_data, "height", "world"),
    )

    item_data = _mapping(_required(root, "item", "scenario"), "item")
    item = Item(
        name=_text(item_data, "name", "item"),
        width=_positive(item_data, "width", "item"),
        depth=_positive(item_data, "depth", "item"),
        clearance=_non_negative(item_data, "clearance", "item"),
    )

    search_data = _mapping(_required(root, "search", "scenario"), "search")
    max_expanded = _required(search_data, "max_expanded_states", "search")
    if isinstance(max_expanded, bool) or not isinstance(max_expanded, int):
        raise ScenarioError("search.max_expanded_states must be an integer")
    if max_expanded <= 0:
        raise ScenarioError("search.max_expanded_states must be greater than zero")
    if max_expanded > MAX_EXPANDED_STATES:
        raise ScenarioError(f"search.max_expanded_states must be at most {MAX_EXPANDED_STATES}")
    search = SearchConfig(
        xy_step=_positive(search_data, "xy_step", "search"),
        angle_step_degrees=_positive(search_data, "angle_step_degrees", "search"),
        max_expanded_states=max_expanded,
    )
    if not _is_aligned(180.0, search.angle_step_degrees):
        raise ScenarioError("search.angle_step_degrees must divide 180")
    grid_states = (
        (math.floor(world.width / search.xy_step) + 1)
        * (math.floor(world.height / search.xy_step) + 1)
        * round(180.0 / search.angle_step_degrees)
    )
    if grid_states > MAX_GRID_STATES:
        raise ScenarioError(f"search grid exceeds {MAX_GRID_STATES} states")

    start = _pose(_mapping(_required(root, "start", "scenario"), "start"), "start")
    goal = _pose(_mapping(_required(root, "goal", "scenario"), "goal"), "goal")
    for label, pose in (("start", start), ("goal", goal)):
        for coordinate, coordinate_value in (("x", pose.x), ("y", pose.y)):
            if not _is_aligned(coordinate_value, search.xy_step):
                raise ScenarioError(f"{label}.{coordinate} must align to search.xy_step")
        if not _is_aligned(pose.angle_degrees, search.angle_step_degrees):
            raise ScenarioError(f"{label}.angle_degrees must align to search.angle_step_degrees")

    obstacles_value = _required(root, "obstacles", "scenario")
    if isinstance(obstacles_value, str | bytes) or not isinstance(obstacles_value, Sequence):
        raise ScenarioError("scenario.obstacles must be an array")
    obstacles: list[Obstacle] = []
    for index, raw_obstacle in enumerate(obstacles_value):
        path = f"obstacles[{index}]"
        data = _mapping(raw_obstacle, path)
        obstacle = Obstacle(
            name=_text(data, "name", path),
            x=_non_negative(data, "x", path),
            y=_non_negative(data, "y", path),
            width=_positive(data, "width", path),
            height=_positive(data, "height", path),
        )
        if obstacle.x + obstacle.width > world.width or obstacle.y + obstacle.height > world.height:
            raise ScenarioError(f"{path} must stay inside world")
        obstacles.append(obstacle)

    return Scenario(
        name=_text(root, "name", "scenario"),
        units=_text(root, "units", "scenario"),
        world=world,
        item=item,
        start=start,
        goal=goal,
        obstacles=tuple(obstacles),
        search=search,
    )


def load_scenario(path: Path) -> Scenario:
    """Load and validate a UTF-8 JSON scenario file."""

    try:
        value: Any = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ScenarioError(
            f"{path}: invalid JSON at line {error.lineno}, column {error.colno}"
        ) from error
    return scenario_from_mapping(value)
