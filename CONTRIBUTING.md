# Contributing

SofaPilot welcomes focused bug fixes and motion-planning improvements.

## Before opening a change

1. Reduce a bug to the smallest JSON scenario that reproduces it.
2. Add a test that fails for the current behavior.
3. Implement the smallest change that makes the test pass.
4. Run `uv run python scripts/check.py`.

Do not add a service, account system, telemetry, AI dependency, or browser framework. New geometry types require an ADR because they change the collision and completeness model.

## Compatibility surfaces

- CLI commands and exit codes in `SPEC.md`.
- `schema_version: "1.0"` report JSON.
- Scenario field meanings and top-left coordinate convention.
- Deterministic search order for identical input and version.

Pull requests should state the behavior changed, evidence run, and any effect on `no_path` interpretation or search cost.

