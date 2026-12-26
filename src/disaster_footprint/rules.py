"""Local decision rules. All functions are stateless and independently replaceable."""

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

from .events import _finite_number


@dataclass(frozen=True)
class Config:
    """Illustrative settings in simulation steps. No expansion by default."""

    inventory_steps: float = 4
    restock_steps: float = 3
    substitution: str = "fixed"
    adaptation: float = 0.5
    rationing: str = "proportional"
    max_overproduction: float = 1
    adjustment_steps: float = 10
    trace: bool = False
    inventory_by_group: dict[str, float] = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.trace, bool):
            raise TypeError("trace must be a boolean (true or false in JSON)")
        if not isinstance(self.inventory_by_group, dict):
            raise TypeError("inventory_by_group must map input groups to inventory steps")
        for value in (
            self.inventory_steps,
            self.restock_steps,
            self.max_overproduction,
            self.adjustment_steps,
            *self.inventory_by_group.values(),
        ):
            if not _finite_number(value) or value < 1:
                raise ValueError("Stock cover, time constants and capacity multiplier must be >= 1")
        if not _finite_number(self.adaptation) or not 0 <= self.adaptation < 1:
            raise ValueError("adaptation must be in [0, 1)")
        if self.substitution not in ("none", "fixed", "adaptive"):
            raise ValueError("Unknown substitution rule")
        if self.rationing not in ("proportional", "intermediate", "final", "rebuild"):
            raise ValueError("Unknown rationing rule")


def order_quantity(planned_use, stock, target, config):
    """Replace planned consumption and close part of the signed inventory gap."""
    return max(0.0, planned_use + (target - stock) / config.restock_steps)


def source_shares(group, fill, config):
    """Blend past service with baseline relationships, retaining a route back."""
    weights = group.shares.copy()
    if config.substitution == "adaptive":
        weights *= 1 - config.adaptation + config.adaptation * fill
    return weights / weights.sum()


def produce(capacity, stock_limit, demand):
    """Realized production cannot exceed any of the three physical limits."""
    return min(capacity, stock_limit, demand)


def allocate(orders, output, kinds, config):
    """Share output in proportion to feasible orders, optionally by priority."""
    result = np.zeros_like(orders, dtype=float)
    first = kinds == config.rationing
    for mask in (first, ~first):
        requested = orders[mask].sum()
        if requested > 0:
            assigned = min(output, requested)
            result[mask] = orders[mask] * (assigned / requested)
            output -= assigned
    return result


def adjust_capacity(factor, demand, output, config):
    """Partial expansion when orders go unfilled, otherwise relax toward unity."""
    shortage = (demand - output) / demand if demand > 0 else 0
    if shortage > 1e-12:
        return factor + shortage * (config.max_overproduction - factor) / config.adjustment_steps
    return factor + (1 - factor) / config.adjustment_steps


@dataclass(frozen=True)
class Rules:
    """Pass only the functions an experiment changes."""

    order: Callable = order_quantity
    source: Callable = source_shares
    produce: Callable = produce
    allocate: Callable = allocate
    adjust: Callable = adjust_capacity
