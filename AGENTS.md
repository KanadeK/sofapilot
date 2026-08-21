# SofaPilot contributor rules

- Keep the project a focused, local-first furniture path planner. Do not add a web service, account system, telemetry, or AI dependency.
- Change only what the current task needs. Prefer explicit data structures and fail-fast boundary validation over speculative abstractions.
- Add or update a test before changing behavior. A behavior slice is complete only after its focused tests pass.
- Never swallow exceptions. User-facing CLI failures must identify the invalid input or failed operation.
- Preserve deterministic search order and stable JSON output.
- Run `uv run python scripts/check.py` before calling a change complete.

