import unittest

from sofapilot.models import ScenarioError, scenario_from_mapping


def valid_mapping() -> dict[str, object]:
    return {
        "name": "simple room",
        "units": "cm",
        "world": {"width": 10, "height": 8},
        "item": {"name": "sofa", "width": 4, "depth": 2, "clearance": 0.1},
        "start": {"x": 3, "y": 4, "angle_degrees": 0},
        "goal": {"x": 7, "y": 4, "angle_degrees": 0},
        "obstacles": [{"name": "column", "x": 4.5, "y": 0, "width": 1, "height": 2}],
        "search": {
            "xy_step": 0.5,
            "angle_step_degrees": 15,
            "max_expanded_states": 50_000,
        },
    }


class ScenarioParsingTests(unittest.TestCase):
    def test_valid_mapping_becomes_typed_scenario(self) -> None:
        scenario = scenario_from_mapping(valid_mapping())

        self.assertEqual(scenario.name, "simple room")
        self.assertEqual(scenario.item.name, "sofa")
        self.assertEqual(scenario.obstacles[0].name, "column")
        self.assertEqual(scenario.search.angle_step_degrees, 15.0)

    def test_angle_step_must_divide_half_turn(self) -> None:
        data = valid_mapping()
        data["search"] = {
            "xy_step": 0.5,
            "angle_step_degrees": 14,
            "max_expanded_states": 50_000,
        }

        with self.assertRaisesRegex(ScenarioError, "search.angle_step_degrees must divide 180"):
            scenario_from_mapping(data)

    def test_start_must_align_to_spatial_grid(self) -> None:
        data = valid_mapping()
        data["start"] = {"x": 3.1, "y": 4, "angle_degrees": 0}

        with self.assertRaisesRegex(ScenarioError, "start.x must align to search.xy_step"):
            scenario_from_mapping(data)

    def test_obstacle_must_stay_inside_world(self) -> None:
        data = valid_mapping()
        data["obstacles"] = [{"name": "outside", "x": 9.5, "y": 0, "width": 1, "height": 2}]

        with self.assertRaisesRegex(ScenarioError, r"obstacles\[0\] must stay inside world"):
            scenario_from_mapping(data)

    def test_booleans_are_not_accepted_as_numbers(self) -> None:
        data = valid_mapping()
        data["world"] = {"width": True, "height": 8}

        with self.assertRaisesRegex(ScenarioError, "world.width must be a number"):
            scenario_from_mapping(data)

    def test_external_search_budget_has_a_hard_upper_bound(self) -> None:
        data = valid_mapping()
        data["search"] = {
            "xy_step": 0.5,
            "angle_step_degrees": 15,
            "max_expanded_states": 500_001,
        }

        with self.assertRaisesRegex(
            ScenarioError, "search.max_expanded_states must be at most 500000"
        ):
            scenario_from_mapping(data)

    def test_external_grid_size_has_a_hard_upper_bound(self) -> None:
        data = valid_mapping()
        data["search"] = {
            "xy_step": 0.001,
            "angle_step_degrees": 1,
            "max_expanded_states": 50_000,
        }

        with self.assertRaisesRegex(ScenarioError, "search grid exceeds 2000000 states"):
            scenario_from_mapping(data)


if __name__ == "__main__":
    unittest.main()
