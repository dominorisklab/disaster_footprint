# Events

![Two independent examples. Labor availability follows a prescribed path. A repair restores capacity only after delivery and installation.](figures/events.svg)

Steps begin at 0. Supply a list to `Simulation.run`. Events can overlap across dates and locations. Specify the physical channel once. A lost truck route need not imply a matching loss in labor productivity.

## Temporary shocks

| Constructor | Target | Size |
| --- | --- | --- |
| LaborShock(producer, reduction) | One producer ID | Fraction unavailable in [0, 1] |
| TransportShock(origin, destination, reduction, sector=None) | Directed region pair, optionally a supplier sector | Fraction of each requested shipment blocked in [0, 1] |
| DemandShock(destination, change, sector=None, category=None) | Matching final sales | Relative change ≥ −1, positive for an increase |

Each accepts `start=0, duration=1, recovery=0` as keyword arguments. The full shock lasts for duration steps. The next recovery steps reduce intensity in equal increments to zero. For a 40% loss at step 3 with duration 2 and recovery 2, availability at steps 2–6 is **1, 0.6, 0.6, 0.8, 1**. For an empirical profile, use a sequence of one-step events. Overlapping multipliers multiply, so two 50% reductions leave 25% available. Shocks outside the horizon have no effect.

```python
from disaster_footprint import DemandShock, LaborShock, TransportShock

events = [
    LaborShock("c02.n02", 0.4, start=3, duration=2, recovery=2),
    TransportShock("c02", "c03", 1.0, start=3, duration=4, sector="n02"),
    DemandShock("c01", -0.2, start=4, duration=5, category="final"),
]
```

## Damage and reconstruction

`Damage(target, amount, builders, start=0, rebuild_steps=1, lag=1, kind="productive")` creates a project. For productive damage supply an ID and its positive capital stock. For `kind="household"` supply a region. Household repairs generate orders without restoring producer capacity. Use an amount in benchmark currency. Convert a loss fraction to money using exposed capital.

Builders are supplier IDs mapped to positive spending shares that sum to one. In each step, each builder receives an order for the smaller of its remaining balance and its initial share of damage divided by `rebuild_steps`. Deliveries become usable at the opening of step t + lag, with lag at least one. One monetary unit installed restores one unit of capital. Components install independently. Unfilled work stays outstanding, so scarcity can delay recovery.

```text
initial damage = outstanding + installing + installed
unrepaired = outstanding + installing
```

If multiple events leave more unrepaired productive damage than the producer owns, the run raises an error. A permanently closed builder can stall a project. Inspect the final balance. See `examples/02_rebuild.py` for both asset classes and a blocked route.
