"""Read a balanced input-output account in long form. Flows are per step."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class InputGroup:
    """Inputs that one buyer considers interchangeable."""

    buyer: str
    name: str
    suppliers: tuple[str, ...]
    shares: np.ndarray
    coefficient: float
    essential: bool


def _table(frame, labels, numeric):
    if not frame.columns.is_unique:
        raise ValueError("Duplicate column names")
    frame = frame.copy().reset_index(drop=True)
    missing = set(labels + numeric) - set(frame)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    for key in labels:
        if frame[key].isna().any():
            raise ValueError(f"Missing {key}")
        frame[key] = frame[key].astype(str).str.strip()
        if (frame[key] == "").any():
            raise ValueError(f"Empty {key}")
    for key in numeric:
        values = pd.to_numeric(frame[key], errors="raise").astype(float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"{key} must be finite and non-negative")
        frame[key] = values
    return frame


class Economy:
    """A producer register, supplier-to-buyer flows and final sales.

    Amounts use one common constant-price unit. Capital is a level. A missing
    capital stock is allowed until a productive damage event targets that ID.
    """

    def __init__(self, producers: pd.DataFrame, inputs: pd.DataFrame, final: pd.DataFrame):
        p = _table(producers, ["id", "region", "sector"], ["value_added"])
        if p.empty or p.id.duplicated().any():
            raise ValueError("Provide at least one producer and unique IDs")
        if "capital" not in p:
            p["capital"] = np.nan
        capital = pd.to_numeric(p.capital.mask(p.capital == ""), errors="raise").astype(float)
        if (capital.dropna() <= 0).any() or np.isinf(capital).any():
            raise ValueError("capital must be positive or blank")
        p["capital"] = capital
        p = p.set_index("id")

        z = _table(inputs, ["supplier", "buyer"], ["amount"])
        y = _table(final, ["supplier", "destination"], ["amount"])
        unknown = (set(z.supplier) | set(z.buyer) | set(y.supplier)) - set(p.index)
        if unknown:
            raise ValueError(f"Unknown producer IDs: {sorted(unknown)}")
        z = z[z.amount > 0].copy()
        y = y[y.amount > 0].copy()
        if "group" not in z:
            z["group"] = z.supplier.map(p.sector)
        if "essential" not in z:
            z["essential"] = 1
        if "category" not in y:
            y["category"] = "final"
        z = _table(z, ["group"], ["essential"])
        y = _table(y, ["category"], [])
        if not z.essential.isin([0, 1]).all():
            raise ValueError("essential must be 0 or 1")
        if z.groupby(["buyer", "group"]).essential.nunique().gt(1).any():
            raise ValueError("Use one essential flag per buyer and input group")
        if z.duplicated(["supplier", "buyer"]).any():
            raise ValueError("Duplicate supplier-buyer link. Aggregate it before loading.")
        if y.duplicated(["supplier", "destination", "category"]).any():
            raise ValueError("Duplicate final sales link")

        # Each producer's sales must match purchases plus value added.
        def totals(frame, key):
            return frame.groupby(key).amount.sum().reindex(p.index, fill_value=0.0)

        purchases = totals(z, "buyer") + p.value_added
        sales = totals(z, "supplier") + totals(y, "supplier")
        # Currency units may range from cents to trillions. Use a relative tolerance.
        bad = ~np.isclose(purchases, sales, rtol=1e-8, atol=0)
        if bad.any():
            raise ValueError(
                f"Unbalanced IO, sales minus inputs: {(sales - purchases)[bad].to_dict()}"
            )
        if (sales <= 0).any() or not np.isfinite(sales).all():
            raise ValueError("Each producer needs finite, positive output")
        self.producers = p
        self.inputs = z
        self.final = y
        self.output = sales
        self.regions = set(p.region) | set(y.destination)

    @classmethod
    def from_csv(cls, directory):
        """Load producers.csv, inputs.csv and final.csv, preserving leading zeros."""

        def read(name):
            path = Path(directory) / f"{name}.csv"
            with path.open(encoding="utf-8-sig", newline="") as stream:
                # pandas automatically renames duplicate headers, hiding input mistakes.
                header = next(csv.reader(stream), [])
                if not header or "" in header or len(header) != len(set(header)):
                    raise ValueError(f"{path.name}: empty or duplicate column names")
                stream.seek(0)
                frame = pd.read_csv(stream, dtype=str, keep_default_na=False)
                if len(frame) and not isinstance(frame.index, pd.RangeIndex):
                    raise pd.errors.ParserError(f"{path.name}: more values than column names")
                return frame

        return cls(read("producers"), read("inputs"), read("final"))

    @classmethod
    def from_mrio(cls, producers, z, y, *, periods_per_year=1):
        """Convert labelled annual matrices. Rows sell, columns buy.

        z uses producer IDs on both axes. y has destination columns or
        (destination, category) pairs. Producer value added is annual too.
        """
        if not np.isfinite(periods_per_year) or periods_per_year <= 0:
            raise ValueError("periods_per_year must be positive")
        p = producers.copy()
        ids = pd.Index(p["id"])
        for axis in (z.index, z.columns, y.index):
            if not axis.is_unique or set(axis) != set(ids):
                raise ValueError("Matrix labels must match producer IDs")
        if not y.columns.is_unique:
            raise ValueError("Duplicate final demand column")
        p["value_added"] = p.value_added.astype(float) / periods_per_year

        def positive_cells(matrix):
            values = matrix.to_numpy(dtype=float) / periods_per_year
            if not np.isfinite(values).all() or (values < 0).any():
                raise ValueError("Flows must be finite and non-negative")
            for i, j in zip(*np.nonzero(values)):
                yield matrix.index[i], matrix.columns[j], values[i, j]

        inputs = pd.DataFrame(positive_cells(z), columns=["supplier", "buyer", "amount"])
        rows = []
        for seller, label, amount in positive_cells(y):
            region, category = label if isinstance(label, tuple) else (label, "final")
            rows.append((seller, region, amount, category))
        return cls(
            p, inputs, pd.DataFrame(rows, columns=["supplier", "destination", "amount", "category"])
        )

    def groups(self, separate=False):
        """Compile the recipe of each buyer, optionally separating all origins."""
        z = self.inputs
        if separate:
            z = z.assign(group=z.supplier)
        for (buyer, name), links in z.groupby(["buyer", "group"], sort=False):
            amounts = links.amount.to_numpy()
            yield InputGroup(
                buyer,
                name,
                tuple(links.supplier),
                amounts / amounts.sum(),
                amounts.sum() / self.output[buyer],
                bool(links.essential.iloc[0]),
            )

    def network(self):
        """Return a directed NetworkX graph, weighted by baseline intermediate sales."""
        import networkx as nx

        graph = nx.DiGraph()
        graph.add_nodes_from(self.producers.to_dict("index").items())
        graph.add_weighted_edges_from(
            self.inputs[["supplier", "buyer", "amount"]].itertuples(index=False, name=None)
        )
        return graph


DATA_DIR = Path(__file__).with_name("data")


def demo_economy():
    """Load the bundled four-region, three-sector economy from CSV."""
    return Economy.from_csv(DATA_DIR)
