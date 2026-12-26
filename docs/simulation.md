# Simulation

![One intermediate trade. The buyer produces with opening inventory. Goods delivered in step t first enter production in step t + 1.](figures/simulation.svg)

## One step, in order

1. Restore completed installations, register new damage and evaluate temporary shocks.
2. Collect intermediate orders decided last step, current final orders and reconstruction requests. At step 0 intermediate orders use baseline purchases.
3. Apply the route passage fraction once to each order. Each supplier sees the sum D of feasible orders. All suppliers decide using opening inventory.
4. Allocate realized output among feasible orders. Products that cannot be shipped are never made. There are no finished-goods buffers or general order backlogs.
5. Deduct input use and add delivered goods at closing. Newly delivered inputs can first support production next step. Add delivered repairs to installation queues.
6. Buyers set next orders and suppliers update expandable capacity. The recorder retains decisions and outcomes across these phases.

## Physical constraints

For producer i let x0 be baseline output, K remaining productive capital as a fraction of baseline, L labor availability, and α the current expansion multiplier. For each essential input group g, a is its input coefficient and S opening stock.

```text
C = x0 × α × min(K, L)
B = min over essential groups g of S[g] / a[g]
x = min(C, B, D)
```

An empty set of essential inputs gives B = infinity. A proportional allocation gives each eligible order its feasible volume times x / D, or zero when D is zero. With priority, allocate proportionally within the preferred class first, then split the remainder proportionally across all other orders.

## Inventories and purchases

Target stock T equals baseline group use times cover. Planned use anticipates output constrained by capacity and feasible demand, even if stock is currently limiting. This allows a depleted buyer to reorder. Actual use cannot exceed opening stock.

```text
S_next = S − min(S, a × x) + receipts
Q_next = max(0, a × min(C, D) + (T − S_next) / restock_steps)
```

With fixed shares each source gets its baseline fraction of Q. Adaptive purchasing weights the baseline share by **1 − β + β × fill** and normalizes across current group suppliers. Fill is actual delivery divided by the original request, set to one for an unobserved link. This one-step heuristic keeps all existing suppliers eligible. It does not find new suppliers or redirect final sales.

## Expansion

Let s be the fraction of feasible demand unfilled, zero for no demand. For s above 1e−12, move α toward its maximum by fraction s / adjustment_steps. Otherwise move toward 1 by fraction 1 / adjustment_steps. All shortages, including input bottlenecks, can trigger expansion. Set the maximum to 1 to disable it.

## Config reference

| Keyword | Default | Meaning |
| --- | --- | --- |
| inventory_steps | 4 | Initial and target cover, at least 1 |
| inventory_by_group | {} | Override cover by group name, or supplier ID in none mode |
| restock_steps | 3 | Inventory gap adjustment time, at least 1 |
| substitution | fixed | none separates suppliers, fixed pools within groups, adaptive also reweights |
| adaptation | 0.5 | β in [0, 1), used only in adaptive mode |
| rationing | proportional | Or prioritize intermediate, final or rebuild |
| max_overproduction | 1 | Ceiling on the expansion multiplier |
| adjustment_steps | 10 | Expansion and relaxation time, at least 1 |
| trace | False | Record inventories and individual trades |

These are demonstration settings. Choose them from evidence or compare alternatives. Even a fixed target in steps changes real coverage when the step length changes.
