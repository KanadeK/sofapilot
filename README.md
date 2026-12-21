# SofaPilot

**Plan the turn before moving day.**

[![CI](https://github.com/KanadeK/sofapilot/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/sofapilot/actions/workflows/ci.yml)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)
[![Python 3.11–3.14](https://img.shields.io/badge/python-3.11%E2%80%933.14-14756d.svg)](pyproject.toml)

![SofaPilot solving an L-shaped hallway](examples/l-turn.report.svg)

SofaPilot is a local command-line tool that searches for a collision-checked route for a rigid rectangular item through a simple top-down floor plan. It does more than compare doorway widths: it plans translation and rotation together, checks the motion between poses, and exports JSON, SVG, and self-contained HTML evidence.

[中文说明](README.zh-CN.md)

## Why it is useful

- Answers a familiar moving-day question with an actual pose-by-pose route.
- Runs locally with zero runtime dependencies, accounts, telemetry, or network calls.
- Uses deterministic A* over `(x, y, angle)` plus separating-axis collision tests.
- Makes uncertainty visible: `no_path` means no route at the configured resolution, not a proof about the physical world.
- Produces shareable visual reports instead of a console-only yes/no.

## Quick start

Install [uv](https://docs.astral.sh/uv/), then:

```console
git clone https://github.com/KanadeK/sofapilot.git
cd sofapilot
uv sync --locked
uv run sofapilot demo artifacts
```

Open `artifacts/l-turn.report.html` in any browser. The demo also includes a straight doorway and an intentionally impossible narrow turn.

## Solve your own scenario

```console
uv run sofapilot validate my-room.json
uv run sofapilot solve my-room.json \
  --json route.json \
  --svg route.svg \
  --html route.html
```

On PowerShell, place the command on one line or replace `\` with the PowerShell continuation character.

Exit codes are part of the public contract:

| Code | Meaning |
| ---: | --- |
| `0` | Input is valid, or a path was found. |
| `1` | No path was found at the configured resolution. |
| `2` | Invalid input, search limit reached, or an operational error. |

A minimal scenario looks like this:

```json
{
  "name": "L-shaped hallway",
  "units": "cm",
  "world": {"width": 1200, "height": 1200},
  "item": {"name": "sofa", "width": 400, "depth": 150, "clearance": 10},
  "start": {"x": 250, "y": 900, "angle_degrees": 90},
  "goal": {"x": 900, "y": 250, "angle_degrees": 0},
  "obstacles": [
    {"name": "inside corner", "x": 500, "y": 500, "width": 700, "height": 700}
  ],
  "search": {
    "xy_step": 50,
    "angle_step_degrees": 15,
    "max_expanded_states": 100000
  }
}
```

See [the complete input contract](docs/input-format.md) and the committed [examples](examples/).

## How the route is found

1. Inflate the item's rectangle by the requested clearance.
2. Discretize its center and orientation into `(x, y, angle)` states.
3. Search translations, turns, and combined translate-and-turn motions with deterministic A*.
4. Apply separating-axis collision tests against every wall block.
5. Sample every transition between states so a move cannot jump through a thin obstacle.

The cost combines center travel with angular travel at the item's outer radius. The same collision routine verifies the returned path and powers the visual report.

## Honest model boundary

SofaPilot v0.1 models one rigid rectangle in a two-dimensional, axis-aligned rectangular world. It does **not** model tilting, stairs, ceiling height, flexible upholstery, people carrying the item, curved walls, or arbitrary polygons. Real moves still require measurements, judgment, and safe handling.

Reducing `xy_step` or `angle_step_degrees` can reveal a route missed by a coarse grid, at the cost of more search. Reports preserve both values so results remain interpretable.

## Acceptance and packaging

The release gate is one command:

```console
uv run python scripts/check.py
```

It checks the lockfile, formatting, lint, strict types, branch coverage, all demos, wheel/sdist build, clean-environment wheel installation, console entry point, and an installed-package solve. If it fails, use the exact repair path in [Troubleshooting](docs/troubleshooting.md).

Build distributions directly with:

```console
uv build
```

## Project map

- `src/sofapilot/models.py` — external JSON contract and resource budgets.
- `src/sofapilot/geometry.py` — rotated rectangles, SAT collision, edge sampling.
- `src/sofapilot/solver.py` — deterministic configuration-space A*.
- `src/sofapilot/reports.py` — stable JSON and script-free SVG/HTML output.
- `examples/` — committed input and generated evidence for all three outcomes.
- `docs/` — architecture, decisions, research boundary, security, and repairs.

## Contributing

Bug reports should include the smallest scenario that reproduces the result. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing behavior. The public result schema and CLI exit codes are compatibility surfaces.

The project was selected after a bounded overlap review; see [Opportunity and overlap review](docs/research/gap-analysis.md). Popularity cannot be guaranteed, but the repository is designed around a clear problem, a real algorithmic core, reproducible evidence, and a visual result worth sharing.

MIT licensed. See [LICENSE](LICENSE).
