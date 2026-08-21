# Architecture

SofaPilot is a local, dependency-free runtime with four narrow layers:

```text
scenario JSON
    │
    ▼
models.py ── structural validation and resource budgets
    │
    ▼
geometry.py ── rotated footprint, SAT collision, transition sampling
    │
    ▼
solver.py ── deterministic A* and route metrics
    │
    ├── reports.py ── JSON / SVG / self-contained HTML
    └── cli.py ── validate / solve / demo and exit codes
```

## State and motion

A state is `(x_index, y_index, angle_index)`. Angles wrap at 180 degrees because a rectangle has half-turn symmetry. Neighbor generation includes eight translations, two pure turns, and translated turns. Every accepted edge is interpolated at no more than half the spatial and angular step before collision checking.

The search cost is center travel plus angular travel at the outer radius of the clearance envelope. The heuristic uses the same unobstructed lower bound, keeping A* admissible for the chosen edge cost.

## Collision model

The item's width and depth are each expanded by twice the requested clearance. World containment checks its four rotated corners. Obstacle intersection uses the separating axis theorem on the world axes and the item's local axes. Exact contact counts as a collision.

## Determinism

Motion ordering, heap tie-breaking, JSON key ordering, and numeric rounding are stable. Identical input, SofaPilot version, and Python semantics produce the same path and metrics. This supports regression tests and inspectable release evidence.

## Extension boundary

Arbitrary polygons or continuous planning should implement a new geometry/search pair behind the typed `Scenario` and `SolveResult` concepts. Do not quietly reinterpret v0.1 rectangles or change the meaning of `no_path`; use a new scenario/report schema version when compatibility requires it.

