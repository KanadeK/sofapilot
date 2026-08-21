import unittest

from sofapilot.geometry import oriented_corners, pose_is_free, transition_is_free
from sofapilot.models import Item, Obstacle, Pose, Scenario, SearchConfig, World


def scenario_with(*obstacles: Obstacle, clearance: float = 0.0) -> Scenario:
    return Scenario(
        name="geometry test",
        units="cm",
        world=World(width=10.0, height=8.0),
        item=Item(name="sofa", width=4.0, depth=2.0, clearance=clearance),
        start=Pose(x=3.0, y=4.0, angle_degrees=0.0),
        goal=Pose(x=7.0, y=4.0, angle_degrees=0.0),
        obstacles=tuple(obstacles),
        search=SearchConfig(
            xy_step=1.0,
            angle_step_degrees=15.0,
            max_expanded_states=10_000,
        ),
    )


class OrientedRectangleTests(unittest.TestCase):
    def test_zero_degree_corners(self) -> None:
        corners = oriented_corners(
            Item(name="table", width=4.0, depth=2.0, clearance=0.0),
            Pose(x=5.0, y=4.0, angle_degrees=0.0),
        )

        self.assertEqual(
            {(round(x, 6), round(y, 6)) for x, y in corners},
            {(3.0, 3.0), (7.0, 3.0), (7.0, 5.0), (3.0, 5.0)},
        )

    def test_ninety_degree_corners(self) -> None:
        corners = oriented_corners(
            Item(name="table", width=4.0, depth=2.0, clearance=0.0),
            Pose(x=5.0, y=4.0, angle_degrees=90.0),
        )

        self.assertEqual(
            {(round(x, 6), round(y, 6)) for x, y in corners},
            {(4.0, 2.0), (6.0, 2.0), (6.0, 6.0), (4.0, 6.0)},
        )


class CollisionTests(unittest.TestCase):
    def test_contact_with_obstacle_is_collision(self) -> None:
        scenario = scenario_with(
            Obstacle(name="wall", x=5.0, y=2.0, width=1.0, height=4.0)
        )

        self.assertFalse(
            pose_is_free(scenario, Pose(x=3.0, y=4.0, angle_degrees=0.0))
        )

    def test_clear_pose_stays_free(self) -> None:
        scenario = scenario_with(
            Obstacle(name="wall", x=6.0, y=2.0, width=1.0, height=4.0)
        )

        self.assertTrue(
            pose_is_free(scenario, Pose(x=3.0, y=4.0, angle_degrees=0.0))
        )

    def test_clearance_envelope_can_create_collision(self) -> None:
        obstacle = Obstacle(name="wall", x=5.4, y=2.0, width=1.0, height=4.0)

        self.assertTrue(
            pose_is_free(
                scenario_with(obstacle, clearance=0.0),
                Pose(x=3.0, y=4.0, angle_degrees=0.0),
            )
        )
        self.assertFalse(
            pose_is_free(
                scenario_with(obstacle, clearance=0.5),
                Pose(x=3.0, y=4.0, angle_degrees=0.0),
            )
        )

    def test_rotated_item_must_stay_inside_world(self) -> None:
        scenario = scenario_with()

        self.assertFalse(
            pose_is_free(scenario, Pose(x=1.0, y=1.0, angle_degrees=45.0))
        )

    def test_transition_sampling_prevents_tunneling(self) -> None:
        scenario = Scenario(
            name="thin wall",
            units="cm",
            world=World(width=8.0, height=4.0),
            item=Item(name="box", width=0.5, depth=0.5, clearance=0.0),
            start=Pose(x=2.0, y=2.0, angle_degrees=0.0),
            goal=Pose(x=4.0, y=2.0, angle_degrees=0.0),
            obstacles=(
                Obstacle(name="thin wall", x=2.9, y=0.0, width=0.2, height=4.0),
            ),
            search=SearchConfig(
                xy_step=2.0,
                angle_step_degrees=15.0,
                max_expanded_states=1_000,
            ),
        )

        self.assertTrue(pose_is_free(scenario, scenario.start))
        self.assertTrue(pose_is_free(scenario, scenario.goal))
        self.assertFalse(transition_is_free(scenario, scenario.start, scenario.goal))


if __name__ == "__main__":
    unittest.main()

