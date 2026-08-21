# ADR 0001: Discrete configuration-space search

- Status: accepted
- Date: 2026-08-21

## Context

A doorway-width formula cannot represent a turn through a corner. Exact continuous motion planning for arbitrary geometry would make the first release harder to understand, test, and package.

## Decision

Represent a pose as a grid state `(x index, y index, angle index)` and run deterministic A*. Obstacles remain axis-aligned rectangles, while the item is a rotated rectangle tested with the separating axis theorem. Search edges are sampled between endpoints to prevent a move from jumping through thin geometry.

## Consequences

- The implementation is small, local, reproducible, and produces an actual route.
- Search completeness is relative to the chosen spatial and angular steps.
- Smaller steps increase fidelity and state count. Reports must expose those steps and must describe `no_path` as a result at that resolution.
- A later polygonal or continuous planner can replace the solver behind the result model without changing the scenario's core concepts.

