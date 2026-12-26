# Disaster Footprint Model

What happens to a downstream producer after its supplier closes? Which regions continue losing output after a road reopens? This agent-based model lets you follow orders, inventories and repairs through a multi-regional production network.

[Quick start](start.md) · [GitHub](https://github.com/dominorisklab/disaster_footprint) · [PyPI](https://pypi.org/project/disaster-footprint/) · [Report an issue](https://github.com/dominorisklab/disaster_footprint/issues)

![The baseline economy and disaster scenario enter the same simulation. Results use records from all stages of each step.](figures/overview.svg)

## What is an agent?

Each producer has a location, sector, input recipe, local stocks, orders and capacity. A producer can represent a region–sector pair or a distinct establishment with its own trading links. At each step it takes orders, allocates output and selects suppliers. Their interactions determine the aggregate recovery path. Households and other final buyers submit prescribed orders. They have no independent income or pricing decisions in this version.

## Read the guide

1. [Quick start](start.md) · Run a 12-producer example or edit the CSV and JSON files.
2. [Economy](economy.md) · Check accounts and specify interchangeable inputs.
3. [Events](events.md) · Construct shocks, asset losses and repair projects.
4. [Simulation](simulation.md) · Follow one step and inspect decision rules.
5. [Results](results.md) · Interpret losses, gains and recovery.
6. [Experiments](experiments.md) · Compare assumptions and replace a rule.
7. [Research lineage](references.md) · Trace choices to source code and literature.

## Scope

The first release uses fixed base prices and synchronous steps. It is designed for teaching, mechanism tests and small research scenarios. It does not infer damage from a hazard map, estimate price changes or solve a global allocation problem. All demo settings are illustrative. Calibrate the economic network, shock paths and behavioral parameters for the study at hand.

The model follows the ARIO tradition in its treatment of inventories and adaptive production. The disaster footprint perspective motivates separate geographic accounts of asset damage and economic activity. See the [research notes](references.md) for the distinctions.
