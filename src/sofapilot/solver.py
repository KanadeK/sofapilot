"""Deterministic A* search over discretized furniture poses."""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass
from enum import StrEnum

from sofapilot.geometry import (
    pose_is_free,
    shortest_rectangle_angle_delta,
    transition_is_free,
)
from sofapilot.models import Pose, Scenario, ScenarioError

State = tuple[int, int, int]
Motion = tuple[int, int, int]
_EPSILON = 1e-9
_TRANSLATIONS: tuple[tuple[int, int], ...] = (
    (1, 0),
    (0, 1),
    (-1, 0),
    (0, -1),
    (1, 1),
    (-1, 1),
    (-1, -1),
    (1, -1),
)
_MOTIONS: tuple[Motion, ...] = (
    *((x, y, 0) for x, y in _TRANSLATIONS),
    (0, 0, 1),
    (0, 0, -1),
    *((x, y, turn) for turn in (1, -1) for x, y in _TRANSLATIONS),
)


class SolveStatus(StrEnum):
    FOUND = "found"
    NO_PATH = "no_path"
    SEARCH_LIMIT_REACHED = "search_limit_reached"


@dataclass(frozen=True, slots=True)
class SolveResult:
    status: SolveStatus
    path: tuple[Pose, ...]
    expanded_states: int
    discovered_states: int
    path_cost: float | None


def _pose_to_state(scenario: Scenario, pose: Pose) -> State:
    return (
        round(pose.x / scenario.search.xy_step),
        round(pose.y / scenario.search.xy_step),
        round(pose.angle_degrees / scenario.search.angle_step_degrees),
    )


def _state_to_pose(scenario: Scenario, state: State) -> Pose:
    return Pose(
        x=state[0] * scenario.search.xy_step,
        y=state[1] * scenario.search.xy_step,
        angle_degrees=(state[2] * scenario.search.angle_step_degrees) % 180.0,
    )


def _item_radius(scenario: Scenario) -> float:
    return math.hypot(
        scenario.item.width / 2 + scenario.item.clearance,
        scenario.item.depth / 2 + scenario.item.clearance,
    )


def _pose_cost(scenario: Scenario, start: Pose, end: Pose) -> float:
    translation = math.hypot(end.x - start.x, end.y - start.y)
    turn = math.radians(
        abs(shortest_rectangle_angle_delta(start.angle_degrees, end.angle_degrees))
    )
    return translation + _item_radius(scenario) * turn


def _heuristic(scenario: Scenario, current: Pose) -> float:
    return _pose_cost(scenario, current, scenario.goal)


def _neighbors(scenario: Scenario, state: State) -> tuple[State, ...]:
    max_x = math.floor(scenario.world.width / scenario.search.xy_step)
    max_y = math.floor(scenario.world.height / scenario.search.xy_step)
    angle_count = round(180.0 / scenario.search.angle_step_degrees)
    neighbors: list[State] = []
    for delta_x, delta_y, delta_angle in _MOTIONS:
        candidate = (
            state[0] + delta_x,
            state[1] + delta_y,
            (state[2] + delta_angle) % angle_count,
        )
        if 0 <= candidate[0] <= max_x and 0 <= candidate[1] <= max_y:
            neighbors.append(candidate)
    return tuple(neighbors)


def _reconstruct_path(
    scenario: Scenario, parents: dict[State, State], goal: State
) -> tuple[Pose, ...]:
    states = [goal]
    current = goal
    while current in parents:
        current = parents[current]
        states.append(current)
    states.reverse()
    return tuple(_state_to_pose(scenario, state) for state in states)


def validate_motion_scenario(scenario: Scenario) -> None:
    """Validate semantic constraints that require collision geometry."""

    if not pose_is_free(scenario, scenario.start):
        raise ScenarioError("start pose collides with an obstacle or world boundary")
    if not pose_is_free(scenario, scenario.goal):
        raise ScenarioError("goal pose collides with an obstacle or world boundary")


def solve(scenario: Scenario) -> SolveResult:
    """Find a collision-checked path at the scenario's configured resolution."""

    validate_motion_scenario(scenario)

    start_state = _pose_to_state(scenario, scenario.start)
    goal_state = _pose_to_state(scenario, scenario.goal)
    start_heuristic = _heuristic(scenario, scenario.start)
    frontier: list[tuple[float, float, float, State]] = [
        (start_heuristic, start_heuristic, 0.0, start_state)
    ]
    costs = {start_state: 0.0}
    parents: dict[State, State] = {}
    expanded_states = 0

    while frontier:
        _, _, current_cost, current_state = heapq.heappop(frontier)
        if current_cost > costs[current_state] + _EPSILON:
            continue
        if current_state == goal_state:
            return SolveResult(
                status=SolveStatus.FOUND,
                path=_reconstruct_path(scenario, parents, current_state),
                expanded_states=expanded_states,
                discovered_states=len(costs),
                path_cost=current_cost,
            )
        if expanded_states >= scenario.search.max_expanded_states:
            return SolveResult(
                status=SolveStatus.SEARCH_LIMIT_REACHED,
                path=(),
                expanded_states=expanded_states,
                discovered_states=len(costs),
                path_cost=None,
            )

        expanded_states += 1
        current_pose = _state_to_pose(scenario, current_state)
        for neighbor_state in _neighbors(scenario, current_state):
            neighbor_pose = _state_to_pose(scenario, neighbor_state)
            if not transition_is_free(scenario, current_pose, neighbor_pose):
                continue
            candidate_cost = current_cost + _pose_cost(
                scenario, current_pose, neighbor_pose
            )
            if candidate_cost + _EPSILON >= costs.get(neighbor_state, math.inf):
                continue
            costs[neighbor_state] = candidate_cost
            parents[neighbor_state] = current_state
            heuristic = _heuristic(scenario, neighbor_pose)
            heapq.heappush(
                frontier,
                (
                    candidate_cost + heuristic,
                    heuristic,
                    candidate_cost,
                    neighbor_state,
                ),
            )

    return SolveResult(
        status=SolveStatus.NO_PATH,
        path=(),
        expanded_states=expanded_states,
        discovered_states=len(costs),
        path_cost=None,
    )
