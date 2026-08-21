import unittest
from itertools import pairwise

from sofapilot.geometry import transition_is_free
from sofapilot.models import (
    Item,
    Obstacle,
    Pose,
    Scenario,
    ScenarioError,
    SearchConfig,
    World,
)
from sofapilot.solver import SolveStatus, solve


def straight_scenario(*, max_expanded_states: int = 50_000) -> Scenario:
    return Scenario(
        name="straight room",
        units="cm",
        world=World(width=10.0, height=6.0),
        item=Item(name="bench", width=2.0, depth=1.0, clearance=0.1),
        start=Pose(x=1.5, y=3.0, angle_degrees=0.0),
        goal=Pose(x=8.5, y=3.0, angle_degrees=0.0),
        obstacles=(),
        search=SearchConfig(
            xy_step=0.5,
            angle_step_degrees=15.0,
            max_expanded_states=max_expanded_states,
        ),
    )


def l_turn_scenario() -> Scenario:
    return Scenario(
        name="L turn",
        units="cm",
        world=World(width=12.0, height=12.0),
        item=Item(name="sofa", width=4.0, depth=1.5, clearance=0.1),
        start=Pose(x=2.5, y=9.0, angle_degrees=90.0),
        goal=Pose(x=9.0, y=2.5, angle_degrees=0.0),
        obstacles=(
            Obstacle(name="inside corner", x=5.0, y=5.0, width=7.0, height=7.0),
        ),
        search=SearchConfig(
            xy_step=0.5,
            angle_step_degrees=15.0,
            max_expanded_states=100_000,
        ),
    )


def blocked_scenario() -> Scenario:
    return Scenario(
        name="blocked room",
        units="cm",
        world=World(width=10.0, height=6.0),
        item=Item(name="bench", width=2.0, depth=1.0, clearance=0.1),
        start=Pose(x=2.0, y=3.0, angle_degrees=0.0),
        goal=Pose(x=8.0, y=3.0, angle_degrees=0.0),
        obstacles=(
            Obstacle(name="full wall", x=4.5, y=0.0, width=1.0, height=6.0),
        ),
        search=SearchConfig(
            xy_step=0.5,
            angle_step_degrees=15.0,
            max_expanded_states=50_000,
        ),
    )


class SolverTests(unittest.TestCase):
    def test_finds_deterministic_straight_route(self) -> None:
        scenario = straight_scenario()

        first = solve(scenario)
        second = solve(scenario)

        self.assertIs(first.status, SolveStatus.FOUND)
        self.assertEqual(first.path[0], scenario.start)
        self.assertEqual(first.path[-1], scenario.goal)
        self.assertEqual(first.path, second.path)
        self.assertEqual(first.expanded_states, second.expanded_states)

    def test_finds_l_turn_route_that_changes_orientation(self) -> None:
        scenario = l_turn_scenario()

        result = solve(scenario)

        self.assertIs(result.status, SolveStatus.FOUND)
        self.assertTrue(
            any(pose.angle_degrees not in {0.0, 90.0} for pose in result.path)
        )
        for start, end in pairwise(result.path):
            self.assertTrue(transition_is_free(scenario, start, end))

    def test_reports_no_path_when_a_wall_divides_world(self) -> None:
        result = solve(blocked_scenario())

        self.assertIs(result.status, SolveStatus.NO_PATH)
        self.assertEqual(result.path, ())
        self.assertIsNone(result.path_cost)

    def test_reports_search_limit_separately_from_no_path(self) -> None:
        result = solve(straight_scenario(max_expanded_states=1))

        self.assertIs(result.status, SolveStatus.SEARCH_LIMIT_REACHED)
        self.assertEqual(result.expanded_states, 1)

    def test_rejects_colliding_start_pose(self) -> None:
        scenario = blocked_scenario()
        scenario = Scenario(
            name=scenario.name,
            units=scenario.units,
            world=scenario.world,
            item=scenario.item,
            start=Pose(x=4.5, y=3.0, angle_degrees=90.0),
            goal=scenario.goal,
            obstacles=scenario.obstacles,
            search=scenario.search,
        )

        with self.assertRaisesRegex(ScenarioError, "start pose collides"):
            solve(scenario)


if __name__ == "__main__":
    unittest.main()
