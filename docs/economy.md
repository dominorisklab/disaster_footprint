# Economy

![Rows sell and columns buy. Circle area represents spending. The highlighted supplier belongs to group p4 for one buyer and p2 for the other.](figures/economy.svg)

## Prepare the three tables

Use `Economy.from_csv("case1")` to read the three CSV files, or pass pandas tables to `Economy(producers, inputs, final)`. The names below correspond to the filenames without the .csv extension. Keep identifiers as text, including leading zeros.

| Table | Required columns | Optional columns |
| --- | --- | --- |
| producers | id, region, sector, value_added | capital |
| inputs | supplier, buyer, amount | group, essential |
| final | supplier, destination, amount | category |

Use one unique ID per producer and one row per supplier–buyer pair. Final sales use a destination region and a category, default `final`. The triplet must be unique. Zero flows are dropped. Aggregate duplicates explicitly. Resolve missing values, negative entries and statistical discrepancies before importing. The loader never rebalances the data.

## Check units and orientation

Rows sell and columns buy in the intermediate matrix Z. For each producer i, sales must match inputs plus value added.

```text
x[i] = sum_j Z[i,j] + sum_r Y[i,r]
     = sum_j Z[j,i] + VA[i]
```

Each flow is per step. Convert annual matrices with `Economy.from_mrio(producers, Z, Y, periods_per_year=365)` for a 365-step year. Supply annual value added in the register. Both Z axes and Y rows carry producer IDs. Y columns are destinations or (destination, category) pairs. Annual flows are divided by the supplied divisor. Capital and damage are stocks in the same currency and price base and stay undivided. Adjust shock durations and inventory cover when changing step size.

## Specify who can substitute

A group belongs to one buyer. Within it, suppliers provide interchangeable units at base prices. The group defaults to the supplier sector. To separate two grades of steel, give them distinct group names for that buyer. Different buyers may use different classifications. The coefficient is baseline group purchases divided by buyer output. Each source share is its fraction of group purchases.

`essential=1` by default. If an entire group is marked 0, unmet input use is recorded as `omitted_input` without constraining production. This is a strong short-run assumption. Value added still uses the baseline ratio. Examine omissions and rerun with essential inputs before interpreting results.

## Benchmark provenance

The bundled CSVs preserve the original R project's MRIOTtest benchmark with 4 regions × 3 sectors, buyer-specific groups and essential input flags. For example, the input from c02.n02 is separate for buyer c01.n02 but pooled for c03.n02. There are 38 buyer–group stores, baseline sales of 40,000 and value added of 20,000 per step. The original data contain no capital estimates. For the reconstruction example only, the producer register includes an illustrative capital stock of 12,000 for c02.n02. All other capital entries are blank.
