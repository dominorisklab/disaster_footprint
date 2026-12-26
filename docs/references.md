# Research lineage

The model combines the project's earlier wildfire and supply-chain studies with ideas from the wider disaster modeling community. We thank the researchers who made their methods and implementations available. References below document intellectual influences. This package independently implements its own rules.

## Foundations and earlier applications

- [Hallegatte, ARIO](https://doi.org/10.1111/j.1539-6924.2008.01046.x) and [the inventory extension](https://doi.org/10.1111/risa.12090) motivate adaptive capacity, shortages and reconstruction. The present stock constraint uses the amount on hand for one step.
- [Mendoza-Tinoco et al., flood footprint](https://www.sciencedirect.com/science/article/pii/S0959652617320048) informs the accounting of asset losses alongside economic ripple effects.
- [Wang et al., California wildfires](https://www.nature.com/articles/s41893-020-00646-7) and [Guan et al., COVID-19 control measures](https://www.nature.com/articles/s41562-020-0896-8) give the research context for the two original R projects. We retain separate household and productive repairs, buyer-specific pooling and cross-region disruptions. The example account comes from the latter project's test data. Neither published case is numerically replicated here.

## Code comparisons

| Project and source snapshot | What we examined | Choice in this package |
| --- | --- | --- |
| [BoARIO](https://github.com/spjuhel/BoARIO/blob/da0254a6806fb4b2c500898478927e0d6c05bca6/boario/model_base.py) · [Juhel](https://doi.org/10.21105/joss.06547) | Inventory constraints, orders, expansion and [rebuild events](https://github.com/spjuhel/BoARIO/blob/da0254a6806fb4b2c500898478927e0d6c05bca6/boario/simulation.py) | Fixed stock targets, signed gap correction and an installation ledger for each loss |
| [ProductionNetworkSimulator](https://github.com/HiroyasuInoue/ProductionNetworkSimulator/blob/c4dd74da7785b684bd75178ce111747a6e996067/proNet.cpp) · [Inoue & Todo](https://doi.org/10.1371/journal.pone.0213648) | Firm orders, sector-level inventories and alternative rationing | Each buyer defines its own substitution groups, including origin-specific stores |
| [Acclimate](https://github.com/acclimate/acclimate/blob/4030dc414117a97b3a3828fd00edb707af8c7c23/src/model/Firm.cpp) · [Otto et al.](https://doi.org/10.1016/j.jedc.2017.08.001) | Agent phases and [business links](https://github.com/acclimate/acclimate/blob/4030dc414117a97b3a3828fd00edb707af8c7c23/src/model/BusinessConnection.cpp) | Synchronous decisions and route passage fractions, with fixed prices and no path optimization |

## Other design choices

[Henriet et al.](https://doi.org/10.1016/j.jedc.2011.10.001) and [Inoue & Todo](https://doi.org/10.1038/s41893-019-0351-x) motivate network-level exposure tests. [Colon et al.](https://doi.org/10.1038/s41893-020-00649-4) motivate distinguishing transport disruptions from factory damage. Compare alternative allocations as in [Pichler & Farmer](https://arxiv.org/abs/2101.07818). The [ODD protocol](https://pubs.usgs.gov/publication/70209554) inspired the descriptions of entities, timing and observation.

Multiplicative overlap, the fill-rate weight, one-for-one capital installation and example time constants are explicit choices for this implementation. They require empirical checks. When publishing, identify the exact rules and software revision and credit the underlying methods and data you use.
