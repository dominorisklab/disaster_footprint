"""External disturbances. All steps are zero-based, including damage dates."""

from dataclasses import dataclass, field
from math import isclose, isfinite
from numbers import Real


def _finite_number(value):
    # JSON true and false otherwise behave like 1 and 0 in Python.
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def _steps(name, value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


@dataclass(frozen=True, kw_only=True)
class Pulse:
    """A plateau followed by a linear return. Use one-step pulses for a series."""

    start: int = 0
    duration: int = 1
    recovery: int = 0

    def __post_init__(self):
        _steps("start", self.start)
        _steps("duration", self.duration, 1)
        _steps("recovery", self.recovery)

    def intensity(self, step):
        if step < self.start:
            return 0.0
        elapsed = step - self.start - self.duration
        if elapsed < 0:
            return 1.0
        if elapsed >= self.recovery:
            return 0.0
        return 1 - (elapsed + 1) / self.recovery


@dataclass(frozen=True)
class LaborShock(Pulse):
    """Proportional loss of labor availability at one producer."""

    producer: str
    reduction: float


@dataclass(frozen=True)
class TransportShock(Pulse):
    """Fraction blocked on one directed route, across all order types."""

    origin: str
    destination: str
    reduction: float
    sector: str | None = None


@dataclass(frozen=True)
class DemandShock(Pulse):
    """Relative change in final orders at a destination, optionally filtered."""

    destination: str
    change: float
    sector: str | None = None
    category: str | None = None


@dataclass(frozen=True)
class Damage:
    """One asset loss. Target a producer, or a region for household assets.

    Builders map producer IDs to expenditure shares. Each tranche can be
    installed independently. Lag is the number of steps from shipment to use.
    """

    target: str
    amount: float
    builders: dict[str, float]
    start: int = 0
    rebuild_steps: int = 1
    lag: int = 1
    kind: str = "productive"

    def __post_init__(self):
        _steps("start", self.start)
        _steps("rebuild_steps", self.rebuild_steps, 1)
        _steps("lag", self.lag, 1)
        if self.kind not in ("productive", "household"):
            raise ValueError("kind must be productive or household")
        if not _finite_number(self.amount) or self.amount <= 0:
            raise ValueError("Damage amount must be positive and finite")
        if not isinstance(self.builders, dict):
            raise TypeError("builders must map producer IDs to spending shares")
        if (
            not self.builders
            or any(not _finite_number(v) or v <= 0 for v in self.builders.values())
            or not isclose(sum(self.builders.values()), 1, abs_tol=1e-12, rel_tol=0)
        ):
            raise ValueError("Builder shares must be positive and sum to one")


@dataclass
class Shocks:
    """One step's exogenous multipliers, independent of the production rules."""

    labor: dict = field(default_factory=dict)
    routes: dict = field(default_factory=dict)
    final: dict = field(default_factory=dict)

    def passage(self, origin, destination, sector):
        return self.routes.get((origin, destination, None), 1.0) * self.routes.get(
            (origin, destination, sector), 1.0
        )


def validate(events, economy):
    producers = economy.producers
    for e in events:
        if isinstance(e, Damage):
            if not set(e.builders) <= set(producers.index):
                raise ValueError("Unknown builder")
            if e.kind == "productive":
                if e.target not in producers.index or not isfinite(producers.capital[e.target]):
                    raise ValueError(f"Provide capital for producer {e.target}")
            elif e.target not in economy.regions:
                raise ValueError(f"Unknown household region {e.target}")
            continue
        if not isinstance(e, (LaborShock, TransportShock, DemandShock)):
            raise TypeError(f"Unsupported event {e!r}")
        if isinstance(e, (LaborShock, TransportShock)) and (
            not _finite_number(e.reduction) or not 0 <= e.reduction <= 1
        ):
            raise ValueError("reduction must be a number in [0, 1]")
        if isinstance(e, LaborShock):
            if e.producer not in producers.index:
                raise ValueError(f"Unknown producer {e.producer}")
            continue
        if e.sector is not None and e.sector not in set(producers.sector):
            raise ValueError(f"Unknown sector {e.sector}")
        if isinstance(e, TransportShock):
            if e.origin not in set(producers.region) or e.destination not in economy.regions:
                raise ValueError("Unknown transport region")
        else:
            if not _finite_number(e.change) or e.change < -1:
                raise ValueError("change must be finite and >= -1")
            if not any(_matches(e, row, producers.sector) for row in economy.final.itertuples()):
                raise ValueError("Demand shock matches no baseline final sales")


def _matches(event, row, sectors):
    return (
        row.destination == event.destination
        and (event.category is None or event.category == row.category)
        and (event.sector is None or event.sector == sectors[row.supplier])
    )


def at_step(events, step, economy):
    """Independent pulses multiply remaining fractions, never subtract twice."""
    shocks = Shocks()
    for e in events:
        if isinstance(e, Damage):
            continue
        level = e.intensity(step)
        if level == 0:
            continue
        if isinstance(e, LaborShock):
            key = e.producer
            shocks.labor[key] = shocks.labor.get(key, 1) * (1 - level * e.reduction)
        elif isinstance(e, TransportShock):
            key = (e.origin, e.destination, e.sector)
            shocks.routes[key] = shocks.routes.get(key, 1) * (1 - level * e.reduction)
        else:
            for row in economy.final.itertuples():
                if _matches(e, row, economy.producers.sector):
                    shocks.final[row.Index] = shocks.final.get(row.Index, 1) * (
                        1 + level * e.change
                    )
    return shocks
