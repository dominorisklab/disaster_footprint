# Experiments

## A reproducible policy comparison

Run `python examples/03_experiment.py`. At step 2 a route from c02 to c03 closes for sector n02 for eight steps. Keep all other inputs fixed and compare cumulative net VA gaps over 30 steps.

| Setting | Net VA gap |
| --- | ---: |
| Separate stores by supplier | 79,686.13 |
| Pooled stores, fixed shares | 34,920.62 |
| Pooled stores, adaptive shares | 26,406.95 |
| Fixed shares, slower replenishment | 42,470.95 |

The first comparison changes physical substitutability. The second isolates procurement behavior. The last changes only the response to stock gaps relative to fixed shares. These rankings belong to this network and scenario.

## Replace a single rule

```python
from disaster_footprint import Config, Rules, Simulation, demo_economy

def slower(planned_use, stock, target, config):
    gap = target - stock
    return max(0, planned_use + gap / (2 * config.restock_steps))

model = Simulation(demo_economy(), 30, Config(trace=True), rules=Rules(order=slower))
assert model.run().summary().abs().max() < 1e-8
```

| Hook in Rules | Arguments in order | Return contract |
| --- | --- | --- |
| order | planned_use, stock, target, config | Non-negative group order |
| source | group, fill, config | Non-negative shares matching group.suppliers, sum 1 |
| produce | capacity, stock_limit, demand | Output between zero and the smallest limit |
| allocate | orders, output, kinds, config | Vector summing to output, each entry within its feasible order |
| adjust | factor, demand, output, config | Next factor between 1 and max_overproduction |

Treat arguments as read-only. The model checks numerical bounds. To change agent state or timing see `agents.py`, `rebuilding.py` and `simulation.py`. Use `economy.network()` to inspect a directed NetworkX graph. Link weights are baseline sales.

## Before sharing a study

Run `python -m unittest discover -s tests -v`. Test the no-shock path, timing, stock conservation, damage ledger and sensitivity to the selected rules. Report the step length, input vintage, currency basis, exposed assets and calibration. Start small. Each step keeps producer and final-flow records. Detailed tracing adds a row for every order and input group. The full global R case has not been benchmarked.

Only documentation maintainers need the build tools. From the repository, run `python -m pip install -r tools/docs-requirements.txt` and run `python tools/build_docs.py`. Read the Docs builds both languages from the same Markdown. For an offline copy, keep `site/index.html` and `site/zh.html` together.
