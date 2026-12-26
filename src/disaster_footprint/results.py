"""Analysis reads completed step records. No feedback to agents."""

import json
from dataclasses import asdict, fields
from numbers import Integral, Real
from pathlib import Path

import numpy as np
import pandas as pd

from ._version import __version__


def _json_number(value):
    """Convert numeric scalars from NumPy/pandas without turning them into strings."""
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        return float(value)
    raise TypeError(f"Cannot serialize {type(value).__name__} in settings.json")


class Results:
    """Per-producer production, destination demand, project ledgers and optional traces."""

    def __init__(
        self, production, consumption, reconstruction, inventory, trade, config, events, rules
    ):
        self.production = pd.DataFrame(production)
        self.consumption = pd.DataFrame(
            consumption,
            columns=[
                "step",
                "supplier",
                "destination",
                "category",
                "baseline",
                "requested",
                "delivered",
            ],
        )
        self.reconstruction = pd.DataFrame(
            reconstruction,
            columns=[
                "step",
                "project",
                "target",
                "region",
                "kind",
                "new_damage",
                "ordered",
                "shipped",
                "outstanding",
                "installing",
                "installed",
                "unrepaired",
            ],
        )
        self.inventory = pd.DataFrame(
            inventory,
            columns=[
                "step",
                "buyer",
                "group",
                "opening",
                "required",
                "used",
                "omitted",
                "receipts",
                "closing",
                "next_order",
            ],
        )
        self.trade = pd.DataFrame(
            trade,
            columns=[
                "step",
                "supplier",
                "destination",
                "buyer",
                "kind",
                "amount",
                "label",
                "feasible",
                "delivered",
            ],
        )
        p = self.production
        p["output_gap"] = p.baseline - p.output
        p["va_gap"] = p.baseline_va - p.value_added
        p["va_loss"] = p.va_gap.clip(lower=0)
        p["va_gain"] = (-p.va_gap).clip(lower=0)
        c = self.consumption
        c["unmet"] = c.requested - c.delivered
        self.settings = {
            "package_version": __version__,
            "steps": int(p.step.max() + 1),
            "config": asdict(config),
            "events": [{"type": type(e).__name__, **asdict(e)} for e in events],
            "rules": {
                f.name: getattr(getattr(rules, f.name), "__qualname__", "custom")
                for f in fields(rules)
            },
        }

    def losses(self, by="region"):
        """Aggregate signed gaps and separate positive losses and gains."""
        cols = [
            "baseline",
            "output",
            "output_gap",
            "baseline_va",
            "value_added",
            "va_gap",
            "va_loss",
            "va_gain",
        ]
        result = self.production.groupby(by)[cols].sum()
        result["va_gap_fraction"] = result.va_gap / result.baseline_va.replace(0, np.nan)
        return result

    def summary(self):
        """Keep asset losses separate from the foregone flows over the horizon."""
        p = self.production
        damage = self.reconstruction.groupby("kind").new_damage.sum()
        return pd.Series(
            {
                "productive_damage": damage.get("productive", 0),
                "household_damage": damage.get("household", 0),
                "net_output_gap": p.output_gap.sum(),
                "net_va_gap": p.va_gap.sum(),
                "gross_va_loss": p.va_loss.sum(),
                "gross_va_gain": p.va_gain.sum(),
                "unmet_final_orders": self.consumption.unmet.sum(),
            },
            dtype=float,
        )

    def recovery_step(self, threshold=0.99, *, region=None):
        """First step after a breach that stays above threshold through the horizon.

        Return 0 for no breach and None if output is still below target at the end.
        """
        if not 0 < threshold <= 1:
            raise ValueError("threshold must lie in (0, 1]")
        p = self.production
        if region is not None:
            p = p[p.region == region]
        if p.empty:
            raise ValueError("Unknown producer region")
        series = p.groupby("step")[["output", "baseline"]].sum()
        below = series.index[series.output / series.baseline < threshold - 1e-12]
        if below.empty:
            return 0
        return None if below[-1] == series.index[-1] else int(below[-1] + 1)

    def plot_recovery(self, *, ax=None):
        """Plot output as a percent of each region's baseline. Return the axes."""
        import matplotlib.pyplot as plt

        if ax is None:
            _, ax = plt.subplots(figsize=(8, 4), layout="constrained")
        time = self.losses(["step", "region"])
        percent = (100 * time.output / time.baseline).unstack()
        # Pair line styles with ink colors so regions remain distinct in print.
        colors = ("#20262b", "#265682", "#56616b", "#7792a9")
        styles = ("--", "-", "-.", ":")
        for i, (region, series) in enumerate(percent.items()):
            ax.plot(
                series.index,
                series,
                color=colors[i % len(colors)],
                linestyle=styles[i % len(styles)],
                lw=1.9,
                label=region,
            )
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#d9dde1", linewidth=0.6)
        ax.set_axisbelow(True)
        ax.margins(x=0.01, y=0.07)
        ax.legend(
            loc="lower left",
            bbox_to_anchor=(0, 1),
            frameon=False,
            ncol=min(4, len(percent.columns)),
            handlelength=3,
        )
        ax.set(xlabel="Step", ylabel="Output (% of baseline)")
        return ax

    def export(self, directory):
        """Write tidy CSV tables and an experiment manifest."""
        settings = json.dumps(
            self.settings, indent=2, ensure_ascii=False, default=_json_number, allow_nan=False
        )
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        for name in ("production", "consumption", "reconstruction", "inventory", "trade"):
            getattr(self, name).to_csv(directory / f"{name}.csv", index=False)
        self.summary().to_csv(directory / "summary.csv", header=["amount"])
        self.losses().to_csv(directory / "regions.csv")
        (directory / "settings.json").write_text(settings + "\n", encoding="utf-8")
