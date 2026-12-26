"""Change one assumption at a time. Inspect route effects and downstream sales."""

import networkx as nx
import pandas as pd

from disaster_footprint import Config, Rules, Simulation, TransportShock, demo_economy


def slow_restock(planned_use, stock, target, config):
    """Take twice as long to close the stock gap."""
    return max(0, planned_use + (target - stock) / (2 * config.restock_steps))


economy = demo_economy()
closure = TransportShock("c02", "c03", 1, start=2, duration=8, sector="n02")
rows = {}
for name in ("none", "fixed", "adaptive", "slow_restock"):
    mode = "fixed" if name == "slow_restock" else name
    rules = Rules(order=slow_restock) if name == "slow_restock" else Rules()
    model = Simulation(economy, 30, Config(substitution=mode, trace=True), rules=rules)
    rows[name] = model.run([closure]).summary()
print(pd.DataFrame(rows).round(2).to_string())

# Baseline topology describes exposure, not the size of a causal effect.
graph = economy.network()
print("Reachable buyers:", sorted(nx.descendants(graph, "c02.n02")))
