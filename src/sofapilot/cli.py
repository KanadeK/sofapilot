"""Command-line interface for SofaPilot."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from sofapilot import __version__
from sofapilot.demo_scenarios import DEMO_SLUGS, demo_scenarios
from sofapilot.models import ScenarioError, load_scenario
from sofapilot.reports import scenario_document, write_reports
from sofapilot.solver import SolveStatus, solve, validate_motion_scenario


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sofapilot",
        description="Find collision-checked furniture routes through simple floor plans.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate", help="validate a scenario without searching")
    validate.add_argument("scenario", type=Path)

    solve_parser = commands.add_parser("solve", help="search a scenario")
    solve_parser.add_argument("scenario", type=Path)
    solve_parser.add_argument("--json", type=Path, dest="json_path")
    solve_parser.add_argument("--svg", type=Path, dest="svg_path")
    solve_parser.add_argument("--html", type=Path, dest="html_path")

    demo = commands.add_parser("demo", help="generate all built-in examples")
    demo.add_argument("output_directory", type=Path)
    return parser


def _solve_command(arguments: argparse.Namespace) -> int:
    scenario = load_scenario(arguments.scenario)
    result = solve(scenario)
    write_reports(
        scenario,
        result,
        json_path=arguments.json_path,
        svg_path=arguments.svg_path,
        html_path=arguments.html_path,
    )
    if result.status is SolveStatus.FOUND:
        print(
            f"FOUND {len(result.path)} poses; expanded {result.expanded_states} states; "
            f"cost {result.path_cost:.2f}"
        )
        return 0
    if result.status is SolveStatus.NO_PATH:
        print(
            "NO PATH at the configured resolution "
            f"({scenario.search.xy_step:g} {scenario.units}, "
            f"{scenario.search.angle_step_degrees:g}°); "
            f"expanded {result.expanded_states} states"
        )
        return 1
    print(
        f"SEARCH LIMIT reached after {result.expanded_states} expanded states; "
        "increase search.max_expanded_states or coarsen the grid",
        file=sys.stderr,
    )
    return 2


def _demo_command(output_directory: Path) -> int:
    output_directory.mkdir(parents=True, exist_ok=True)
    for slug, scenario in zip(DEMO_SLUGS, demo_scenarios(), strict=True):
        result = solve(scenario)
        scenario_path = output_directory / f"{slug}.scenario.json"
        scenario_path.write_text(
            json.dumps(
                scenario_document(scenario), ensure_ascii=False, indent=2, sort_keys=True
            )
            + "\n",
            encoding="utf-8",
        )
        write_reports(
            scenario,
            result,
            json_path=output_directory / f"{slug}.report.json",
            svg_path=output_directory / f"{slug}.report.svg",
            html_path=output_directory / f"{slug}.report.html",
        )
        print(f"{slug}: {result.status.value}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return its process exit code."""

    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "validate":
            scenario = load_scenario(arguments.scenario)
            validate_motion_scenario(scenario)
            print(f"VALID {scenario.name}")
            return 0
        if arguments.command == "solve":
            return _solve_command(arguments)
        return _demo_command(arguments.output_directory)
    except (OSError, ScenarioError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


def entrypoint() -> None:
    """Console-script adapter."""

    raise SystemExit(main())

