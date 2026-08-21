"""Built-in scenarios used by the CLI, documentation, and acceptance tests."""

from sofapilot.models import (
    Item,
    Obstacle,
    Pose,
    Scenario,
    SearchConfig,
    World,
)

DEMO_SLUGS = ("straight-door", "l-turn", "impossible-turn")


def demo_scenarios() -> tuple[Scenario, Scenario, Scenario]:
    """Return deterministic found, turning, and no-path examples."""

    return (
        Scenario(
            name="Straight doorway",
            units="cm",
            world=World(width=1400.0, height=800.0),
            item=Item(name="Two-seat sofa", width=400.0, depth=180.0, clearance=10.0),
            start=Pose(x=250.0, y=400.0, angle_degrees=0.0),
            goal=Pose(x=1150.0, y=400.0, angle_degrees=0.0),
            obstacles=(
                Obstacle(name="Upper wall", x=650.0, y=0.0, width=100.0, height=275.0),
                Obstacle(
                    name="Lower wall", x=650.0, y=525.0, width=100.0, height=275.0
                ),
            ),
            search=SearchConfig(
                xy_step=50.0,
                angle_step_degrees=15.0,
                max_expanded_states=50_000,
            ),
        ),
        Scenario(
            name="L-shaped hallway",
            units="cm",
            world=World(width=1200.0, height=1200.0),
            item=Item(name="Three-seat sofa", width=400.0, depth=150.0, clearance=10.0),
            start=Pose(x=250.0, y=900.0, angle_degrees=90.0),
            goal=Pose(x=900.0, y=250.0, angle_degrees=0.0),
            obstacles=(
                Obstacle(
                    name="Inside corner",
                    x=500.0,
                    y=500.0,
                    width=700.0,
                    height=700.0,
                ),
            ),
            search=SearchConfig(
                xy_step=50.0,
                angle_step_degrees=15.0,
                max_expanded_states=100_000,
            ),
        ),
        Scenario(
            name="Impossible narrow turn",
            units="cm",
            world=World(width=1400.0, height=1400.0),
            item=Item(name="Long sectional", width=900.0, depth=150.0, clearance=10.0),
            start=Pose(x=150.0, y=850.0, angle_degrees=90.0),
            goal=Pose(x=850.0, y=150.0, angle_degrees=0.0),
            obstacles=(
                Obstacle(
                    name="Inside corner",
                    x=300.0,
                    y=300.0,
                    width=1100.0,
                    height=1100.0,
                ),
            ),
            search=SearchConfig(
                xy_step=50.0,
                angle_step_degrees=15.0,
                max_expanded_states=100_000,
            ),
        ),
    )

