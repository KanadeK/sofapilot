import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from sofapilot.cli import main
from sofapilot.demo_scenarios import demo_scenarios
from sofapilot.reports import scenario_document


class CliTests(unittest.TestCase):
    def write_scenario(self, directory: Path, index: int = 0) -> Path:
        path = directory / "scenario.json"
        path.write_text(
            json.dumps(scenario_document(demo_scenarios()[index]), indent=2),
            encoding="utf-8",
        )
        return path

    def test_validate_accepts_valid_scenario(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            path = self.write_scenario(Path(raw_directory))
            stdout = io.StringIO()

            with redirect_stdout(stdout):
                exit_code = main(["validate", str(path)])

        self.assertEqual(exit_code, 0)
        self.assertIn("VALID", stdout.getvalue())

    def test_solve_writes_all_report_formats(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            directory = Path(raw_directory)
            scenario_path = self.write_scenario(directory)
            json_path = directory / "route.json"
            svg_path = directory / "route.svg"
            html_path = directory / "route.html"
            stdout = io.StringIO()

            with redirect_stdout(stdout):
                exit_code = main(
                    [
                        "solve",
                        str(scenario_path),
                        "--json",
                        str(json_path),
                        "--svg",
                        str(svg_path),
                        "--html",
                        str(html_path),
                    ]
                )

            document = json.loads(json_path.read_text(encoding="utf-8"))
            svg = svg_path.read_text(encoding="utf-8")
            html = html_path.read_text(encoding="utf-8")

        self.assertEqual(exit_code, 0)
        self.assertIn("FOUND", stdout.getvalue())
        self.assertEqual(document["result"]["status"], "found")
        self.assertIn("<svg", svg)
        self.assertIn("<!doctype html>", html.lower())

    def test_no_path_uses_exit_code_one(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            directory = Path(raw_directory)
            scenario_path = self.write_scenario(directory, index=2)
            stdout = io.StringIO()

            with redirect_stdout(stdout):
                exit_code = main(["solve", str(scenario_path)])

        self.assertEqual(exit_code, 1)
        self.assertIn("NO PATH", stdout.getvalue())
        self.assertIn("configured resolution", stdout.getvalue())

    def test_invalid_json_uses_exit_code_two_and_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            path = Path(raw_directory) / "broken.json"
            path.write_text("{", encoding="utf-8")
            stderr = io.StringIO()

            with redirect_stderr(stderr):
                exit_code = main(["validate", str(path)])

        self.assertEqual(exit_code, 2)
        self.assertIn("invalid JSON", stderr.getvalue())

    def test_demo_generates_scenarios_and_reports(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            output = Path(raw_directory) / "demo"

            exit_code = main(["demo", str(output)])

            self.assertEqual(exit_code, 0)
            self.assertTrue((output / "straight-door.scenario.json").is_file())
            self.assertTrue((output / "l-turn.report.html").is_file())
            impossible = json.loads(
                (output / "impossible-turn.report.json").read_text(encoding="utf-8")
            )
            self.assertEqual(impossible["result"]["status"], "no_path")


if __name__ == "__main__":
    unittest.main()
