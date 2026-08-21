# Implementation plan

## Slice 1 — geometry and scenario boundary

- Write failing tests for parsing, grid alignment, rotated corners, obstacle contact, clearance, and world bounds.
- Implement immutable models, validation, and separating-axis collision checks.
- Gate: focused tests, lint, and type check pass.

## Slice 2 — deterministic route search

- Write failing tests for a straight route, an L-turn that changes orientation, an impossible turn, the expansion limit, and transition safety.
- Implement interpolated edges, deterministic A*, metrics, and path reconstruction.
- Gate: solver tests pass repeatedly with stable results.

## Slice 3 — product surface

- Write failing CLI and renderer tests.
- Implement `validate`, `solve`, and `demo`; stable JSON; SVG; self-contained HTML.
- Add three example scenarios and generated artifacts.
- Gate: installed CLI exercises all outcomes with documented exit codes.

## Slice 4 — release closure

- Add README, architecture, security boundaries, troubleshooting, contribution notes, CI, and package metadata.
- Run the full check, build distributions, install the wheel in a clean environment, and inspect the release diff.
- Publish the repository, verify remote CI, tag and publish `v0.1.0`, then send the requested Gmail notification.

