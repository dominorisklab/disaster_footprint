# Disaster Footprint Model

The Disaster Footprint Model is an agent-based Python package for estimating the cascading economic impacts of disasters and tracking recovery across regions. It follows producers as they use inventories, order inputs from suppliers and compete for scarce deliveries. A producer can represent a firm or an industry in a particular region.

A factory might keep running for several days after a flood closes its main supply route. Once its inventory runs low, its own customers may start missing deliveries. You can estimate **where output falls, how long shortages last and how much activity is lost** under different assumptions about sourcing, inventories and reconstruction.

Each buyer can specify which inputs are interchangeable. You can also follow a repair from the first order to delivery and installation, and see when the producer regains capacity.

[User guide](docs/index.md) · [中文文档](docs/zh/index.md) · [Examples](examples/)

## What goes in

- **A baseline economy.** Supply a list of producers, purchases between producers and sales to final users. Use the three bundled CSV tables as templates or supply labelled input–output tables in Python. Include capital stocks for producers whose assets can be damaged.
- **A scenario.** Specify who is affected, when and by how much. Combine labor shortages, transport interruptions, changes in final demand and damage to productive or household assets. For reconstruction, specify who supplies the repairs and how long installation takes.

The model starts from economic shocks you supply. If your starting point is a flood map, first estimate the affected assets or business interruptions.

## What comes out

Each run gives you tables of production, value added, unmet orders and repair progress. You can summarize them by region, sector or time, plot recovery, or inspect individual trades and inventories. Asset damage and changes in economic activity are reported separately.

In the bundled example, one producer in region **c02** loses 60% of its labor supply. The table shows the cumulative value-added gap over 40 steps, relative to each region's own baseline.

| Region | Value-added gap | Share of regional baseline |
| --- | ---: | ---: |
| c01 | 12,991.85 | 12.03% |
| c02 | 30,149.36 | 18.84% |
| c03 | 2,263.54 | 0.53% |
| c04 | 90.84 | 0.08% |

The figures are in illustrative monetary units. Region c01 experiences a substantial loss even though the labor shock occurs entirely in c02.

## Run a bundled example

Use Python 3.10 or later.

```bash
pip install disaster_footprint
dfm demo --plot
```

The package includes a four-region economy and three scenarios. The default run reproduces the labor shock above. Open `output/recovery.png` to see the regional paths and `output/regions.csv` to see the cumulative gaps. Use `output/production.csv` for the production time series.

Try a route closure and a reconstruction project. Save each run in its own folder to compare the results.

```bash
dfm demo --case transport -o output/transport
dfm demo --case rebuild -o output/rebuild
```

To edit the inputs, run `dfm init case1`. It copies three CSV files and a `scenario.json` file into a new directory. After editing them, run `dfm run case1 -o output/case1`.

You can also run the same scenarios directly in Python.

```python
import disaster_footprint

result = disaster_footprint.run_demo("rebuild")
print(result.summary())
```

For research, start with the [reconstruction example](examples/02_rebuild.py) or [compare sourcing rules](examples/03_experiment.py). The [model guide](docs/simulation.md) explains the assumptions and the [experiment guide](docs/experiments.md) shows how to replace a decision rule.

## Research and citation

The model builds on the ARIO and disaster footprint literature. We thank the authors of BoARIO, ProductionNetworkSimulator and Acclimate for sharing their work. See the [research notes](docs/references.md) for references and differences between models.

For a study, cite [Disaster Footprint Model](CITATION.cff) by Daoping Wang and report the version printed by `dfm --version`. Archive your inputs, model settings and any changes to the decision rules. The examples illustrate mechanisms and do not reproduce the empirical estimates in earlier papers.

The software, documentation and bundled examples are available under the [MIT License](LICENSE).
