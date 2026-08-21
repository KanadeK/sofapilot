"""Stable JSON and self-contained visual reports."""

from __future__ import annotations

import html
import json
from pathlib import Path

from sofapilot.models import Pose, Scenario
from sofapilot.solver import SolveResult, SolveStatus


def _pose_document(pose: Pose) -> dict[str, float]:
    return {
        "x": pose.x,
        "y": pose.y,
        "angle_degrees": pose.angle_degrees,
    }


def scenario_document(scenario: Scenario) -> dict[str, object]:
    """Return the public scenario JSON representation."""

    return {
        "name": scenario.name,
        "units": scenario.units,
        "world": {
            "width": scenario.world.width,
            "height": scenario.world.height,
        },
        "item": {
            "name": scenario.item.name,
            "width": scenario.item.width,
            "depth": scenario.item.depth,
            "clearance": scenario.item.clearance,
        },
        "start": _pose_document(scenario.start),
        "goal": _pose_document(scenario.goal),
        "obstacles": [
            {
                "name": obstacle.name,
                "x": obstacle.x,
                "y": obstacle.y,
                "width": obstacle.width,
                "height": obstacle.height,
            }
            for obstacle in scenario.obstacles
        ],
        "search": {
            "xy_step": scenario.search.xy_step,
            "angle_step_degrees": scenario.search.angle_step_degrees,
            "max_expanded_states": scenario.search.max_expanded_states,
        },
    }


def result_document(scenario: Scenario, result: SolveResult) -> dict[str, object]:
    """Return the versioned public report representation."""

    interpretation = (
        "A collision-checked path was found at the configured resolution."
        if result.status is SolveStatus.FOUND
        else "No path is claimed only at the configured spatial and angular resolution."
    )
    return {
        "schema_version": "1.0",
        "scenario": scenario_document(scenario),
        "result": {
            "status": result.status.value,
            "interpretation": interpretation,
            "expanded_states": result.expanded_states,
            "discovered_states": result.discovered_states,
            "path_cost": (
                round(result.path_cost, 6) if result.path_cost is not None else None
            ),
            "path": [_pose_document(pose) for pose in result.path],
        },
    }


def render_json(scenario: Scenario, result: SolveResult) -> str:
    """Render stable, human-readable JSON with a trailing newline."""

    return json.dumps(
        result_document(scenario, result),
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    ) + "\n"


def _number(value: float) -> str:
    return f"{value:.3f}".rstrip("0").rstrip(".")


def _pose_group(scenario: Scenario, pose: Pose, css_class: str) -> str:
    item = scenario.item
    title = html.escape(item.name, quote=True)
    return (
        f'<g class="{css_class}" transform="translate({_number(pose.x)} '
        f'{_number(pose.y)}) rotate({_number(pose.angle_degrees)})">'
        f"<title>{title}</title>"
        f'<rect class="clearance" x="-{_number(item.width / 2 + item.clearance)}" '
        f'y="-{_number(item.depth / 2 + item.clearance)}" '
        f'width="{_number(item.width + item.clearance * 2)}" '
        f'height="{_number(item.depth + item.clearance * 2)}" />'
        f'<rect class="item" x="-{_number(item.width / 2)}" '
        f'y="-{_number(item.depth / 2)}" width="{_number(item.width)}" '
        f'height="{_number(item.depth)}" />'
        "</g>"
    )


def render_svg(scenario: Scenario, result: SolveResult) -> str:
    """Render a standalone top-down SVG report."""

    world = scenario.world
    stroke = max(world.width, world.height) / 220
    route = " ".join(f"{_number(pose.x)},{_number(pose.y)}" for pose in result.path)
    obstacles = "".join(
        f'<rect x="{_number(obstacle.x)}" y="{_number(obstacle.y)}" '
        f'width="{_number(obstacle.width)}" height="{_number(obstacle.height)}">'
        f"<title>{html.escape(obstacle.name, quote=True)}</title></rect>"
        for obstacle in scenario.obstacles
    )
    sampled_poses: tuple[Pose, ...]
    if result.path:
        interval = max(1, len(result.path) // 8)
        sampled = list(result.path[::interval])
        if sampled[-1] != result.path[-1]:
            sampled.append(result.path[-1])
        sampled_poses = tuple(sampled)
    else:
        sampled_poses = (scenario.start, scenario.goal)
    poses = "".join(
        _pose_group(scenario, pose, "pose start" if index == 0 else "pose")
        for index, pose in enumerate(sampled_poses)
    )
    route_markup = (
        f'<polyline points="{route}" />' if result.status is SolveStatus.FOUND else ""
    )
    label = html.escape(result.status.value.replace("_", " ").upper())
    return f"""<svg xmlns="http://www.w3.org/2000/svg" role="img"
  aria-label="SofaPilot route for {html.escape(scenario.name, quote=True)}"
  viewBox="0 0 {_number(world.width)} {_number(world.height)}">
  <style>
    .world {{ fill: #f7f2e8; stroke: #171712; stroke-width: {_number(stroke * 1.5)}; }}
    [data-layer="obstacles"] rect {{ fill: #262620; }}
    [data-layer="route"] polyline {{
      fill: none;
      stroke: #e45c2f;
      stroke-width: {_number(stroke * 2.4)};
      stroke-linecap: round;
      stroke-linejoin: round;
    }}
    .pose .item {{
      fill: #54bcae;
      fill-opacity: .34;
      stroke: #14756d;
      stroke-width: {_number(stroke)};
    }}
    .pose.start .item {{ fill: #f0b44d; stroke: #9b5b06; }}
    .pose .clearance {{
      fill: none;
      stroke: #14756d;
      stroke-width: {_number(stroke * .6)};
      stroke-dasharray: {_number(stroke * 2)} {_number(stroke)};
    }}
    .status {{
      font: 700 {_number(max(world.width, world.height) / 24)}px system-ui, sans-serif;
      fill: #171712;
      paint-order: stroke;
      stroke: #f7f2e8;
      stroke-width: {_number(stroke * 2)};
    }}
  </style>
  <rect class="world" x="0" y="0" width="{_number(world.width)}" height="{_number(world.height)}" />
  <g data-layer="obstacles">{obstacles}</g>
  <g data-layer="route">{route_markup}</g>
  <g data-layer="poses">{poses}</g>
  <text class="status" x="{_number(stroke * 3)}" y="{_number(stroke * 10)}">{label}</text>
</svg>
"""


def render_html(scenario: Scenario, result: SolveResult) -> str:
    """Render a self-contained report with no scripts or external assets."""

    title = html.escape(scenario.name)
    status = html.escape(result.status.value.replace("_", " ").upper())
    cost = "—" if result.path_cost is None else f"{result.path_cost:.2f}"
    json_report = html.escape(render_json(scenario, result))
    caveat = (
        "Route found and transition-sampled at the configured resolution."
        if result.status is SolveStatus.FOUND
        else "This is not a proof of physical impossibility; reduce the steps and search again."
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SofaPilot · {title}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, sans-serif;
      color: #171712;
      background: #e9e2d5;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: clamp(1rem, 4vw, 3rem); }}
    main {{ max-width: 1120px; margin: auto; }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: end;
      gap: 1rem;
      margin-bottom: 1.25rem;
    }}
    .eyebrow {{
      margin: 0 0 .4rem;
      text-transform: uppercase;
      letter-spacing: .12em;
      font-size: .78rem;
      font-weight: 800;
      color: #9b3e20;
    }}
    h1 {{ margin: 0; font: 800 clamp(2rem, 7vw, 4.8rem)/.95 Georgia, serif; }}
    .status {{
      padding: .55rem .8rem;
      border: 2px solid currentColor;
      border-radius: 999px;
      font-weight: 800;
      color: #9b3e20;
      background: #fffaf0;
    }}
    .canvas {{
      background: #fffaf0;
      border: 2px solid #171712;
      box-shadow: 8px 8px 0 #171712;
      padding: .75rem;
    }}
    .canvas svg {{ display: block; width: 100%; max-height: 70vh; }}
    dl {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 1px;
      margin: 1.75rem 0;
      border: 1px solid #171712;
      background: #171712;
    }}
    dl div {{ background: #fffaf0; padding: 1rem; }}
    dt {{ font-size: .75rem; text-transform: uppercase; letter-spacing: .08em; color: #655f55; }}
    dd {{ margin: .35rem 0 0; font-size: 1.25rem; font-weight: 750; }}
    .caveat {{ border-left: .35rem solid #e45c2f; padding: .8rem 1rem; background: #fffaf0; }}
    details {{ margin-top: 1.5rem; }}
    summary {{ cursor: pointer; font-weight: 750; }}
    pre {{
      overflow: auto;
      padding: 1rem;
      background: #171712;
      color: #f7f2e8;
      border-radius: .35rem;
    }}
    @media (max-width: 700px) {{ dl {{ grid-template-columns: repeat(2, 1fr); }} }}
  </style>
</head>
<body>
  <main>
    <header>
      <div><p class="eyebrow">SofaPilot motion report</p><h1>{title}</h1></div>
      <div class="status">{status}</div>
    </header>
    <section class="canvas" aria-label="Top-down route visualization">
      {render_svg(scenario, result)}
    </section>
    <dl>
      <div><dt>Path poses</dt><dd>{len(result.path)}</dd></div>
      <div><dt>Path cost</dt><dd>{cost}</dd></div>
      <div><dt>Expanded</dt><dd>{result.expanded_states}</dd></div>
      <div>
        <dt>Resolution</dt>
        <dd>{scenario.search.xy_step:g} {html.escape(scenario.units)} /
          {scenario.search.angle_step_degrees:g}°</dd>
      </div>
    </dl>
    <p class="caveat">{caveat}</p>
    <details><summary>Machine-readable evidence</summary><pre>{json_report}</pre></details>
  </main>
</body>
</html>
"""


def write_reports(
    scenario: Scenario,
    result: SolveResult,
    *,
    json_path: Path | None = None,
    svg_path: Path | None = None,
    html_path: Path | None = None,
) -> None:
    """Write requested report formats to existing parent directories."""

    if json_path is not None:
        json_path.write_text(render_json(scenario, result), encoding="utf-8")
    if svg_path is not None:
        svg_path.write_text(render_svg(scenario, result), encoding="utf-8")
    if html_path is not None:
        html_path.write_text(render_html(scenario, result), encoding="utf-8")
