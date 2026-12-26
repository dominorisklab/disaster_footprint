# Quick start

Install the package with Python 3.10 or later.

```bash
pip install disaster_footprint
```

## Run an example

The installation includes one small production network and three scenarios. All inputs are plain text. You can run the examples offline.

```bash
dfm demo --plot
```

If the shell cannot find `dfm`, run `python -m disaster_footprint.cli demo --plot`.

| Example | Command | What to look for |
| --- | --- | --- |
| Labor shortage | `dfm demo --plot` | Follow a shock from c02 into other regions. |
| Transport interruption | `dfm demo --case transport -o output/transport` | Inspect missed shipments on the c02 to c03 route. |
| Reconstruction | `dfm demo --case rebuild -o output/rebuild` | Compare orders, actual deliveries and installed capital. |

Open `output/recovery.png` and `output/regions.csv` after the default run. In this 40-step scenario, producer `c02.n02` loses 60% of labor at step 3 for 15 steps and returns to full availability over four more. Total output falls from 40,000 to 36,400 at step 3. The cumulative net value-added gap is **45,495.59** benchmark monetary units.

![Regional production as a percentage of the pre-shock baseline. Only c02 experiences a direct labor shock.](figures/recovery.png)

## Use Python

```python
import disaster_footprint

run = disaster_footprint.run_demo()
print(run.losses("region").round(2))
print(run.recovery_step(threshold=0.99))
```

Output stays above 99% of baseline from step 21 through the end. To try another scenario, pass `"transport"` or `"rebuild"` to `run_demo()`. This function returns the results in memory.

## Edit the input files

```bash
dfm init case1
```

This copies the labor example into a new directory. To start from a different example, use `dfm init case2 --case rebuild` or `dfm init case3 --case transport`.

| File | Contents |
| --- | --- |
| producers.csv | Producer IDs, regions, sectors, value added and available capital data |
| inputs.csv | Intermediate purchases, input groups and essential flags |
| final.csv | Final sales by supplier, destination and category |
| scenario.json | Time horizon, model settings and events |

Use a JSON array for `events`. An empty array `[]` runs the baseline. Each key must be unique within its object. For detailed trade and inventory tables set `"trace": true` inside `config`. Use a separate output folder for each run. If it already contains a recovery plot, the CLI requires `--plot` to keep that figure in sync.

In `case1/scenario.json`, change `reduction` from 0.6 to 0.3. Keep the input filenames unchanged and run

```bash
dfm run case1 --plot -o output/case1
```

Compare the two regional result tables. Use a new output directory for each experiment to preserve previous results. The bundled inputs stay unchanged. In Python, `disaster_footprint.copy_demo("case1")` and `disaster_footprint.run_case("case1")` provide the same input workflow.

## Define your own shock

```python
from disaster_footprint import LaborShock, Simulation, demo_economy

model = Simulation(demo_economy(), steps=40)
baseline = model.run()
shock = LaborShock("c02.n02", reduction=0.60, start=3, duration=15, recovery=4)
run = model.run([shock])
print(baseline.summary())
print(run.summary())
```

Each run starts from the same initial state. The baseline has zero losses. See the [input guide](economy.md) to substitute your own economy.
