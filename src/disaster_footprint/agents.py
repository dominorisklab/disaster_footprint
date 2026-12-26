"""Local state and decisions. One object per producer and per input store."""

from dataclasses import dataclass, field
from math import inf, isclose, isfinite

import numpy as np

from .economy import InputGroup


@dataclass
class Order:
    """A requested sale, before the route and supplier constraints."""

    supplier: str
    destination: str
    buyer: str
    kind: str
    amount: float
    label: str
    feasible: float = 0.0
    delivered: float = 0.0


@dataclass
class Store:
    group: InputGroup
    target: float
    stock: float
    orders: list[Order] = field(default_factory=list)

    def request(self, region, quantity, fill, config, rules):
        shares = np.asarray(rules.source(self.group, fill, config), dtype=float)
        if (
            shares.shape != self.group.shares.shape
            or np.any(shares < 0)
            or not np.isfinite(shares).all()
            or not isclose(shares.sum(), 1)
        ):
            raise ValueError("Source shares must be non-negative and sum to one")
        if not isfinite(quantity) or quantity < 0:
            raise ValueError("Invalid order quantity")
        self.orders = [
            Order(s, region, self.group.buyer, "intermediate", quantity * share, self.group.name)
            for s, share in zip(self.group.suppliers, shares)
        ]

    def close(self, step, region, output, plan, config, rules):
        """Only opening stock can be used. Today's deliveries arrive at closing."""
        required = self.group.coefficient * output
        used = min(required, self.stock)
        if self.group.essential and not isclose(used, required):
            raise ArithmeticError("Insufficient essential input")
        receipts = sum(o.delivered for o in self.orders)
        opening = self.stock
        self.stock = opening - used + receipts

        # A zero order carries no information about a supplier's reliability.
        fill = np.array([o.delivered / o.amount if o.amount else 1 for o in self.orders])
        quantity = rules.order(plan * self.group.coefficient, self.stock, self.target, config)
        self.request(region, quantity, fill, config, rules)
        return {
            "step": step,
            "buyer": self.group.buyer,
            "group": self.group.name,
            "opening": opening,
            "required": required,
            "used": used,
            "omitted": required - used,
            "receipts": receipts,
            "closing": self.stock,
            "next_order": quantity,
        }


@dataclass
class Producer:
    id: str
    region: str
    sector: str
    baseline: float
    va_share: float
    capital: float
    stores: list[Store] = field(default_factory=list)
    expansion: float = 1.0

    def dispatch(self, step, orders, shocks, damage, config, rules):
        """Limit feasible orders before making goods. No finished-goods inventory."""
        labor = shocks.labor.get(self.id, 1.0)
        capital = 1 - damage / self.capital if damage else 1.0
        capacity = self.baseline * self.expansion * min(labor, capital)
        limits = {
            s.group.name: s.stock / s.group.coefficient for s in self.stores if s.group.essential
        }
        stock_limit = min(limits.values(), default=inf)

        for order in orders:
            order.feasible = order.amount * shocks.passage(
                self.region, order.destination, self.sector
            )
        feasible = np.array([o.feasible for o in orders], dtype=float)
        kinds = np.array([o.kind for o in orders], dtype=str)
        demand = float(feasible.sum())
        output = rules.produce(capacity, stock_limit, demand)
        if not isfinite(output) or output < 0 or output > min(capacity, stock_limit, demand):
            raise ValueError("Production violates a physical or demand limit")

        shipments = np.asarray(rules.allocate(feasible.copy(), output, kinds, config), dtype=float)
        if (
            shipments.shape != feasible.shape
            or not np.isfinite(shipments).all()
            or np.any(shipments < 0)
            or np.any(shipments > feasible * (1 + 1e-12))
            or not isclose(shipments.sum(), output)
        ):
            raise ValueError("Allocation must conserve output and respect each feasible order")
        for order, amount in zip(orders, shipments):
            order.delivered = amount

        requested = sum(o.amount for o in orders)
        constraints = []
        if isclose(output, capacity):
            if min(labor, capital) == 1:
                constraints.append("capacity")
            else:
                if labor <= capital:
                    constraints.append("labor")
                if capital <= labor:
                    constraints.append("capital")
        constraints.extend(f"stock/{k}" for k, v in limits.items() if isclose(output, v))
        if isclose(output, demand):
            constraints.append("transport" if requested > demand * (1 + 1e-12) else "demand")
        return {
            "step": step,
            "producer": self.id,
            "region": self.region,
            "sector": self.sector,
            "baseline": self.baseline,
            "output": output,
            "baseline_va": self.baseline * self.va_share,
            "value_added": output * self.va_share,
            "labor": labor,
            "capital_fraction": capital,
            "expansion": self.expansion,
            "capacity": capacity,
            "stock_limit": stock_limit,
            "requested": requested,
            "feasible": demand,
            "blocked": max(0, requested - demand),
            "binding": "|".join(constraints) or "custom",
        }

    def close(self, step, record, config, rules):
        """Set next orders and the expansion factor after every supplier has acted."""
        output, demand = record["output"], record["feasible"]
        plan = min(record["capacity"], demand)
        states = []
        for store in self.stores:
            state = store.close(step, self.region, output, plan, config, rules)
            record["omitted_input"] += state["omitted"]
            if config.trace:
                states.append(state)
        self.expansion = rules.adjust(self.expansion, demand, output, config)
        if not 1 <= self.expansion <= config.max_overproduction:
            raise ValueError("Expansion factor outside configured limits")
        return states
