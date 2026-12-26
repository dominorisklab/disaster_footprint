# Results

![Net value-added gaps over 40 steps. The right column divides each gap by that region’s cumulative baseline value added.](figures/results.svg)

## Read the accounts

Every run returns a `Results` object with pandas tables. `export(directory)` writes them to CSV alongside `summary.csv`, `regions.csv` and `settings.json`. The settings file records the installed package version, time horizon, configuration, events and rule names. Archive the three original input tables, the scenario and the source of any custom rules separately. Cite Daoping Wang, *Disaster Footprint Model*, and the version used. Check it with `dfm --version` or `disaster_footprint.__version__`.

| Table | One row per | What to inspect |
| --- | --- | --- |
| production | producer and step | output, value_added, capacity, stock_limit, requested, feasible, blocked, binding |
| consumption | final sales link and step | destination, category, requested, delivered, unmet |
| reconstruction | active or completed project and step | new_damage, outstanding, installing, installed, unrepaired |
| inventory | buyer, group and step, with trace | opening, required, used, omitted, receipts, closing, next_order |
| trade | order and step, with trace | supplier, buyer, kind, label, amount, feasible, delivered |

A binding label lists tied constraints separated by a vertical bar. A transport label indicates that a route reduced demand and the feasible demand bound was reached. This diagnostic alone cannot establish causal attribution.

## Which loss?

`summary()` reports productive and household damage once when incurred. Installed, outstanding and unrepaired are levels. Read them at a date. Never sum these levels over time.

Value added is output times the baseline value-added share. The signed gap equals baseline minus realized activity. Gross VA loss sums positive gaps over producer–step pairs. Gross VA gain sums the magnitudes of negative gaps. Their difference is the net VA gap. Do not add the output gap to the VA gap or combine either with asset damage as a single total. Unmet final orders compare requested quantities after demand changes with actual deliveries.

```python
print(run.losses("sector"))
print(run.losses(["step", "region"]).head())
print(run.production.query("output_gap > 0").binding.value_counts())
print(run.consumption.groupby("destination").unmet.sum())
```

`recovery_step(0.99, region=None)` uses aggregate gross output. It returns zero if the threshold is never breached, None if the last step remains below it, or the first step after the last breach. Extend the horizon to check persistence. A region can recover even while one of its producers remains impaired.

## Design a comparison

For spillovers, identify exposed producers from the scenario. Report gaps inside and outside the exposed set. To isolate an incremental channel, rerun with only that channel removed, keeping the economy, rules and horizon fixed. Differences depend on the other shocks. Geography alone does not identify direct and indirect losses.
