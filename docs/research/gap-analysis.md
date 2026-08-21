# Opportunity and overlap review

Research date: 2026-08-21

## Chosen gap

SofaPilot turns the classical two-dimensional “piano movers” motion-planning problem into a small local tool for a familiar moving-day decision. GitHub searches for `furniture moving path planner`, `sofa hallway path planner`, and the candidate name `SofaPilot` found no polished repository with this exact CLI + collision-checked route + inspectable report combination. This is bounded evidence, not a claim that no similar software exists anywhere.

Consumer calculators such as ItemFits demonstrate real interest in doors and hallway corners, but their published tools focus on dimension checks rather than returning a full pose-by-pose path. Academic material establishes configuration-space planning as the appropriate technical basis.

References:

- ItemFits hallway calculator: https://itemfits.com/fit/hallway
- LaValle, “The Piano Mover's Problem”: http://msl.cs.uiuc.edu/~lavalle/cs497_2001/book/cspace/node22.html
- Sethian, robotic path planning overview: https://math.berkeley.edu/~sethian/2006/Applications/Robotics/robotics.html

## Rejected directions

| Direction | Reason rejected |
| --- | --- |
| AI-agent handoff or portable patch | Crowded public category and overlaps the owner's Worktree Conductor and agent tooling. |
| USB-C dock/display bandwidth planner | A direct calculator already exists, alongside mature hardware compatibility and telemetry repositories. |
| Mermaid semantic contract linter | Existing projects already cover syntax, semantic checks, complexity, CI, SDK, and editor integration. |
| Font/glyph coverage checker | The owner already publishes GlyphRoute for this job. |
| Generic AI conversation analyzer | Many similarly named repositories and weak differentiation from the owner's AI-tool portfolio. |

## Adoption hypothesis

The project is easy to explain in one sentence, produces a visual artifact worth sharing, has a non-trivial algorithmic core, and works without a server. Discoverability will be supported by concrete examples, honest limitations, GitHub topics, a release artifact, and a generated report. Stars and views remain dependent on distribution and cannot be guaranteed by implementation quality alone.

