# SofaPilot v0.1 specification

## Product decision

SofaPilot answers one concrete question before moving day: **can this rigid rectangular item make the turn through this top-down floor plan?** It searches a discretized `(x, y, angle)` configuration space, returns a collision-checked route when one is found, and renders evidence that a person can inspect.

The product-owner decision is delegated by the repository owner. The selected idea survived a dated review of the owner's existing projects and direct GitHub competitors; `docs/research/gap-analysis.md` records the rejected directions and remaining uncertainty. Popularity is a goal, never a guarantee.

## Users and jobs

- Movers and renters doing an early feasibility check before lifting furniture.
- Designers testing simple rectangular layouts without installing CAD software.
- Developers learning a practical configuration-space path-planning example.

## Input model

A UTF-8 JSON scenario contains:

- `name` and `units` (`cm`, `in`, or another label);
- an axis-aligned rectangular `world` with positive `width` and `height`;
- one rigid rectangular `item` with positive `width`, `depth`, and non-negative `clearance`;
- `start` and `goal` poses with `x`, `y`, and `angle_degrees` in `[0, 180)`;
- zero or more axis-aligned rectangular `obstacles`;
- `search.xy_step`, `search.angle_step_degrees`, and `search.max_expanded_states`.

Coordinates use a top-left origin. The item center is `(x, y)`. Angles increase clockwise in rendered output; collision geometry is equivalent under the screen coordinate convention. Start and goal coordinates must align to `xy_step`, and the angle step must divide 180 exactly. Contact with an obstacle is a collision. The item plus its rectangular clearance envelope must stay inside the world.

## Solver behavior

- Search deterministic grid states with A*.
- Consider translation, rotation, and combined translation/rotation neighbors.
- Collision-check interpolated transitions, not only state endpoints.
- Use Euclidean center travel plus item-radius angular travel as cost and heuristic.
- Return `found`, `no_path`, or `search_limit_reached` with metrics and a stable JSON schema.
- Never label `no_path` as a mathematical proof outside the configured discretization.

## CLI contract

```text
sofapilot validate SCENARIO.json
sofapilot solve SCENARIO.json [--json PATH] [--svg PATH] [--html PATH]
sofapilot demo OUTPUT_DIRECTORY
```

Exit codes: `0` for valid input or a found path, `1` when the configured search finds no path, and `2` for invalid input, an exhausted search limit, or an operational error. Diagnostics go to stderr. A solve summary goes to stdout.

## v0.1 scope

- Standard-library solver and renderers; no runtime network access or service dependency.
- JSON, SVG, and self-contained HTML reports.
- Straight-door, L-turn, and intentionally impossible examples.
- Python wheel and source distribution.
- Linux and Windows CI for tests, lint, type checks, demo generation, and package build.

## Not doing

- 3D tilting, stairs, elevators, deformable furniture, carried-person geometry, or weight/ergonomic advice.
- Curved walls or arbitrary polygons in v0.1.
- Camera/photo floor-plan extraction.
- Browser-only UI, hosted backend, accounts, telemetry, or generative AI.
- Claims that a coarse `no_path` result proves physical impossibility.

## Success criteria

1. Focused geometry tests catch contact, clearance, rotation, and world-boundary collisions.
2. Deterministic examples produce: straight route found, L-turn route found with a changed angle, impossible route reported as no path.
3. Every consecutive path segment passes the same interpolated collision check used by search.
4. CLI output files parse and contain the expected route and scenario data.
5. `uv run python scripts/check.py` passes from a clean checkout.
6. `uv build` creates an installable wheel and source distribution; a fresh environment can run `sofapilot --help`.
7. GitHub Actions is green on the published commit and GitHub Release `v0.1.0` exposes the distributions.

