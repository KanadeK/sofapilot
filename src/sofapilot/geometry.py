"""Rotated-rectangle collision and transition checks."""

from __future__ import annotations

import math

from sofapilot.models import Item, Obstacle, Pose, Scenario

Point = tuple[float, float]
Axis = tuple[float, float]
_EPSILON = 1e-9


def oriented_corners(item: Item, pose: Pose) -> tuple[Point, Point, Point, Point]:
    """Return clockwise corners for the item's rectangular clearance envelope."""

    half_width = item.width / 2 + item.clearance
    half_depth = item.depth / 2 + item.clearance
    radians = math.radians(pose.angle_degrees)
    cosine = math.cos(radians)
    sine = math.sin(radians)
    corners: list[Point] = []
    for local_x, local_y in (
        (-half_width, -half_depth),
        (half_width, -half_depth),
        (half_width, half_depth),
        (-half_width, half_depth),
    ):
        corners.append(
            (
                pose.x + local_x * cosine - local_y * sine,
                pose.y + local_x * sine + local_y * cosine,
            )
        )
    return corners[0], corners[1], corners[2], corners[3]


def _obstacle_corners(obstacle: Obstacle) -> tuple[Point, Point, Point, Point]:
    return (
        (obstacle.x, obstacle.y),
        (obstacle.x + obstacle.width, obstacle.y),
        (obstacle.x + obstacle.width, obstacle.y + obstacle.height),
        (obstacle.x, obstacle.y + obstacle.height),
    )


def _projection(points: tuple[Point, ...], axis: Axis) -> tuple[float, float]:
    values = tuple(x * axis[0] + y * axis[1] for x, y in points)
    return min(values), max(values)


def _overlaps_obstacle(
    item_corners: tuple[Point, Point, Point, Point],
    obstacle: Obstacle,
) -> bool:
    first_edge = (
        item_corners[1][0] - item_corners[0][0],
        item_corners[1][1] - item_corners[0][1],
    )
    edge_length = math.hypot(*first_edge)
    item_axis = (first_edge[0] / edge_length, first_edge[1] / edge_length)
    axes: tuple[Axis, ...] = (
        (1.0, 0.0),
        (0.0, 1.0),
        item_axis,
        (-item_axis[1], item_axis[0]),
    )
    obstacle_corners = _obstacle_corners(obstacle)
    for axis in axes:
        item_min, item_max = _projection(item_corners, axis)
        obstacle_min, obstacle_max = _projection(obstacle_corners, axis)
        if item_max < obstacle_min - _EPSILON or obstacle_max < item_min - _EPSILON:
            return False
    return True


def pose_is_free(scenario: Scenario, pose: Pose) -> bool:
    """Return whether a pose's clearance envelope is inside and obstacle-free."""

    corners = oriented_corners(scenario.item, pose)
    if any(
        x < -_EPSILON
        or y < -_EPSILON
        or x > scenario.world.width + _EPSILON
        or y > scenario.world.height + _EPSILON
        for x, y in corners
    ):
        return False
    return not any(_overlaps_obstacle(corners, obstacle) for obstacle in scenario.obstacles)


def shortest_rectangle_angle_delta(start: float, end: float) -> float:
    """Return the signed shortest turn for an orientation with 180° symmetry."""

    return (end - start + 90.0) % 180.0 - 90.0


def transition_is_free(scenario: Scenario, start: Pose, end: Pose) -> bool:
    """Sample a search edge finely enough to catch between-state collisions."""

    distance = math.hypot(end.x - start.x, end.y - start.y)
    angle_delta = shortest_rectangle_angle_delta(
        start.angle_degrees, end.angle_degrees
    )
    translation_samples = math.ceil(distance / (scenario.search.xy_step / 2))
    rotation_samples = math.ceil(
        abs(angle_delta) / (scenario.search.angle_step_degrees / 2)
    )
    sample_count = max(1, translation_samples, rotation_samples)
    for index in range(sample_count + 1):
        fraction = index / sample_count
        pose = Pose(
            x=start.x + (end.x - start.x) * fraction,
            y=start.y + (end.y - start.y) * fraction,
            angle_degrees=(start.angle_degrees + angle_delta * fraction) % 180.0,
        )
        if not pose_is_free(scenario, pose):
            return False
    return True
