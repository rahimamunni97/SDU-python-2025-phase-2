"""
5.2 Adapter Functions
As in Part I, the GUI will interact with your backend through a small set of functions. At a minimum,
you must provide functions (in a separate module) that create and manipulate a DeliverySimulation
instance:
• init_simulation(...params...) -> None,
• step_simulation() -> tuple[int, dict] (returns current time and metrics),
• get_plot_data() -> ... (returns positions needed for plotting).
The exact function signatures will be given in the project repository, and will mirror the Part I
interface as closely as possible. Your task is to construct and manage the DeliverySimulation
object behind these functions.

"""
from phase2 import (
    Point, Driver, DeliverySimulation,
    RequestGenerator, NearestNeighborPolicy,
    SimpleMutationRule
)

def init_simulation():
    # ---- drivers ----
    drivers = [
        Driver(i, Point(50.0, 50.0), speed=2.0)
        for i in range(5)
    ]

    # ---- components ----
    policy = NearestNeighborPolicy()
    generator = RequestGenerator(rate=0.3, width=100, height=100)
    mutation = SimpleMutationRule()

    # ---- simulation ----
    sim = DeliverySimulation(
        drivers=drivers,
        dispatch_policy=policy,
        generator=generator,
        mutation_rule=mutation,
        max_wait=30,
        dt=1.0
    )

    return sim

def step_simulation(sim):
    sim.tick()
    return sim.get_snapshot()
