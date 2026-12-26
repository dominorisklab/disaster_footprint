"""Synchronous simulation. All agents see the same opening state."""

from collections import defaultdict
from dataclasses import asdict

import numpy as np

from . import events as impacts
from .agents import Order, Producer, Store
from .economy import Economy
from .rebuilding import Project
from .results import Results
from .rules import Config, Rules


class Simulation:
    """Create a reusable experiment. Each run builds fresh producer state."""

    def __init__(self, economy: Economy, steps: int, config=None, *, rules=None):
        impacts._steps("steps", steps, 1)
        self.economy = economy
        self.steps = steps
        self.config = config or Config()
        self.rules = rules or Rules()

    def _initialize(self):
        agents = {}
        for key, row in self.economy.producers.iterrows():
            x = self.economy.output[key]
            agents[key] = Producer(key, row.region, row.sector, x, row.value_added / x, row.capital)
        names = set()
        for group in self.economy.groups(separate=self.config.substitution == "none"):
            names.add(group.name)
            buyer = agents[group.buyer]
            cover = self.config.inventory_by_group.get(group.name, self.config.inventory_steps)
            use = group.coefficient * buyer.baseline
            store = Store(group, use * cover, use * cover)
            store.request(buyer.region, use, np.ones(len(group.suppliers)), self.config, self.rules)
            buyer.stores.append(store)
        unknown = set(self.config.inventory_by_group) - names
        if unknown:
            raise ValueError(f"Unknown inventory groups: {sorted(unknown)}")
        return agents

    def run(self, events=()):
        """Return one run's production, final spending and rebuilding accounts."""
        events = tuple(events)
        impacts.validate(events, self.economy)
        agents = self._initialize()
        projects = []
        production, consumption, reconstruction, inventory, trade = [], [], [], [], []
        final_links = list(self.economy.final.itertuples())

        for step in range(self.steps):
            shocks = impacts.at_step(events, step, self.economy)
            for number, event in enumerate(events):
                if isinstance(event, impacts.Damage) and event.start == step:
                    region = (
                        agents[event.target].region if event.kind == "productive" else event.target
                    )
                    projects.append(Project(number, event, region))

            # 1. Mature installations and collect all three order books.
            book = defaultdict(list)
            damaged = defaultdict(float)
            for project in projects:
                loss = project.open(step)
                if project.event.kind == "productive":
                    damaged[project.event.target] += loss
                for order in project.orders:
                    book[order.supplier].append(order)
            for key, loss in damaged.items():
                if loss > agents[key].capital * (1 + 1e-12):
                    raise ValueError(f"Unrepaired damage exceeds capital at {key}, step {step}")
                damaged[key] = min(loss, agents[key].capital)

            for buyer in agents.values():
                for store in buyer.stores:
                    for order in store.orders:
                        book[order.supplier].append(order)
            final_orders = []
            for row in final_links:
                requested = row.amount * shocks.final.get(row.Index, 1)
                order = Order(
                    row.supplier, row.destination, row.destination, "final", requested, row.category
                )
                book[row.supplier].append(order)
                final_orders.append(order)

            # 2. Suppliers commit deliveries without touching buyers' opening stores.
            records = {}
            for key, agent in agents.items():
                records[key] = agent.dispatch(
                    step, book[key], shocks, damaged[key], self.config, self.rules
                )

            # 3. Settle all deliveries, then form next-step decisions and accounts.
            for key, agent in agents.items():
                record = records[key]
                record["omitted_input"] = 0.0
                inventory.extend(agent.close(step, record, self.config, self.rules))
                production.append(record)
                if self.config.trace:
                    trade.extend(dict(step=step, **asdict(o)) for o in book[key])
            for row, order in zip(final_links, final_orders):
                consumption.append(
                    {
                        "step": step,
                        "supplier": row.supplier,
                        "destination": row.destination,
                        "category": row.category,
                        "baseline": row.amount,
                        "requested": order.amount,
                        "delivered": order.delivered,
                    }
                )
            reconstruction.extend(project.close(step) for project in projects)

        return Results(
            production,
            consumption,
            reconstruction,
            inventory,
            trade,
            self.config,
            events,
            self.rules,
        )
