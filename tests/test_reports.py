import json
import unittest

from sofapilot.demo_scenarios import demo_scenarios
from sofapilot.reports import render_html, render_json, render_svg
from sofapilot.solver import SolveStatus, solve


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.scenario = demo_scenarios()[0]
        cls.result = solve(cls.scenario)

    def test_json_report_has_stable_public_shape(self) -> None:
        document = json.loads(render_json(self.scenario, self.result))

        self.assertEqual(document["schema_version"], "1.0")
        self.assertEqual(document["scenario"]["name"], self.scenario.name)
        self.assertEqual(document["result"]["status"], SolveStatus.FOUND)
        self.assertGreater(len(document["result"]["path"]), 1)
        self.assertEqual(
            render_json(self.scenario, self.result),
            render_json(self.scenario, self.result),
        )

    def test_svg_contains_world_obstacles_and_route(self) -> None:
        svg = render_svg(self.scenario, self.result)

        self.assertIn("<svg", svg)
        self.assertIn('data-layer="obstacles"', svg)
        self.assertIn('data-layer="route"', svg)
        self.assertIn("<polyline", svg)
        self.assertIn(self.scenario.item.name, svg)

    def test_html_is_self_contained_and_escapes_scenario_name(self) -> None:
        scenario = demo_scenarios()[0]
        scenario = type(scenario)(
            name="<script>alert('moving')</script>",
            units=scenario.units,
            world=scenario.world,
            item=scenario.item,
            start=scenario.start,
            goal=scenario.goal,
            obstacles=scenario.obstacles,
            search=scenario.search,
        )
        result = solve(scenario)

        report = render_html(scenario, result)

        self.assertIn("<!doctype html>", report.lower())
        self.assertIn("&lt;script&gt;", report)
        self.assertNotIn("<script>alert", report)
        self.assertNotIn("<link ", report)
        self.assertNotIn("<script src=", report)


if __name__ == "__main__":
    unittest.main()
