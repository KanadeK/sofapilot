# Troubleshooting and repair flow

SofaPilot fails fast and preserves the original diagnostic. Start with the first failing command; do not skip ahead to packaging.

## Full gate fails

Run the individual stages in order:

```console
uv lock --check
uv run ruff format --check src tests scripts
uv run ruff check src tests scripts
uv run mypy src
uv run pytest --cov=sofapilot --cov-branch --cov-report=term-missing
uv run sofapilot demo artifacts
uv build
```

Fix the first failure, rerun that command, then rerun `uv run python scripts/check.py`.

## Common diagnostics

| Diagnostic | Meaning | Repair |
| --- | --- | --- |
| `must align to search.xy_step` | A start/goal coordinate is between grid points. | Change the coordinate or choose a step that divides it. |
| `angle_step_degrees must divide 180` | The orientation grid cannot wrap evenly. | Use a divisor such as `30`, `15`, `10`, `5`, or `1`. |
| `start pose collides` / `goal pose collides` | The clearance envelope touches a wall or exits the world. | Correct the pose, dimensions, obstacle, or clearance. |
| `search grid exceeds 2000000 states` | The declared resolution creates too many possible states. | Increase `xy_step` or `angle_step_degrees`, or reduce the world. |
| `SEARCH LIMIT` | A route is undecided because the expansion budget ended. | Increase `max_expanded_states` up to `500000`, or coarsen the grid. |
| `NO PATH at the configured resolution` | Search exhausted the represented free states. | Verify measurements, then reduce one step and rerun; do not call it a physical proof. |
| `invalid JSON at line …` | The file is not valid JSON. | Repair the reported line/column and rerun `validate`. |

## Lock or dependency failure

The repository commits `uv.lock`. Restore consistency with:

```console
uv lock
uv sync --locked
```

Commit a changed lockfile only when `pyproject.toml` intentionally changed. Network or certificate errors are environment failures, not solver failures; resolve access to PyPI and rerun `uv sync --locked`.

## A test finds a route you believe is unsafe

Save the scenario and generated JSON report. Check every unit, obstacle rectangle, clearance, and the two-dimensional assumptions first. Then add the smallest failing regression test around the specific transition. Do not hide the case behind a default or special-case fallback.

