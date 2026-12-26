"""Account for unfilled work, installation in progress and usable capital."""

from dataclasses import dataclass, field
from math import isclose

from .agents import Order
from .events import Damage


@dataclass
class Project:
    number: int
    event: Damage
    region: str
    outstanding: dict = field(init=False)
    installing: dict = field(default_factory=dict)
    installed: float = 0.0
    orders: list[Order] = field(default_factory=list)

    def __post_init__(self):
        self.outstanding = {
            s: self.event.amount * share for s, share in self.event.builders.items()
        }

    def open(self, step):
        """Complete due work before production. Limit new orders to a tranche."""
        self.installed += self.installing.pop(step, 0.0)
        self.orders = []
        for seller, balance in self.outstanding.items():
            daily = self.event.amount * self.event.builders[seller] / self.event.rebuild_steps
            if balance > 0:
                self.orders.append(
                    Order(
                        seller,
                        self.region,
                        self.event.target,
                        "rebuild",
                        min(balance, daily),
                        str(self.number),
                    )
                )
        return max(0.0, self.event.amount - self.installed)

    def close(self, step):
        shipped = sum(o.delivered for o in self.orders)
        for order in self.orders:
            self.outstanding[order.supplier] -= order.delivered
        if shipped:
            self.installing[step + self.event.lag] = shipped

        balance = sum(self.outstanding.values())
        pipeline = sum(self.installing.values())
        if not isclose(balance + pipeline + self.installed, self.event.amount):
            raise ArithmeticError("Rebuilding ledger does not balance")
        return {
            "step": step,
            "project": self.number,
            "target": self.event.target,
            "region": self.region,
            "kind": self.event.kind,
            "new_damage": self.event.amount if step == self.event.start else 0,
            "ordered": sum(o.amount for o in self.orders),
            "shipped": shipped,
            "outstanding": balance,
            "installing": pipeline,
            "installed": self.installed,
            "unrepaired": pipeline + balance,
        }
