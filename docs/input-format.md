# Scenario input format

Scenario files are UTF-8 JSON. Coordinates use a top-left origin; positive `x` points right and positive `y` points down. The item pose refers to its center.

## Fields

| Path | Type | Constraint |
| --- | --- | --- |
| `name` | string | Non-empty report label. |
| `units` | string | Non-empty label such as `cm` or `in`; all lengths share it. |
| `world.width`, `world.height` | number | Finite and greater than zero. |
| `item.name` | string | Non-empty label. |
| `item.width`, `item.depth` | number | Finite and greater than zero. |
| `item.clearance` | number | Finite and zero or greater; expands every item side. |
| `start`, `goal` | pose | Center coordinates plus angle. |
| `obstacles` | array | Axis-aligned rectangles fully inside the world. |
| `search.xy_step` | number | Positive spatial grid step. |
| `search.angle_step_degrees` | number | Positive, divides 180 exactly. |
| `search.max_expanded_states` | integer | `1` through `500000`. |

A pose has finite `x`, `y`, and `angle_degrees`. Coordinates must be multiples of `xy_step`; angles must be in `[0, 180)` and multiples of `angle_step_degrees`.

The full grid may contain at most 2,000,000 `(x, y, angle)` states. Start and goal must keep the clearance envelope inside the world and out of obstacles.

## Resolution choice

Start with a spatial step around one-tenth of the narrowest relevant gap and an angle step of 15 degrees. If the result is `no_path`, reduce one step at a time and raise `max_expanded_states` only when the CLI reports `SEARCH LIMIT`.

Smaller steps improve the search's ability to represent narrow maneuvers but increase time and memory. Keep the units and step values in every shared result; they are necessary to interpret the claim.

## Output schema

JSON reports use `schema_version: "1.0"` and contain the normalized scenario plus:

- `status`: `found`, `no_path`, or `search_limit_reached`;
- `interpretation`: the scope of the result;
- `expanded_states` and `discovered_states`;
- `path_cost`, or `null` when no path is returned;
- `path`: ordered poses from start to goal.

Unknown extra input fields are currently ignored. Do not use them to carry behavior: only documented fields are part of the v0.1 contract.

