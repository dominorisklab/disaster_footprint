"""Run an experiment from bundled or user-edited CSV and JSON files."""

import json
from pathlib import Path
from shutil import copyfile

from .economy import DATA_DIR, Economy
from .events import Damage, DemandShock, LaborShock, TransportShock
from .rules import Config
from .simulation import Simulation

DEMO_FILES = {"labor": "scenario.json", "transport": "transport.json", "rebuild": "rebuild.json"}
EVENT_TYPES = {cls.__name__: cls for cls in (LaborShock, DemandShock, TransportShock, Damage)}


def _example_file(name):
    if name not in DEMO_FILES:
        raise ValueError(f"Choose one of {', '.join(DEMO_FILES)}")
    return DATA_DIR / DEMO_FILES[name]


def copy_demo(directory, name="labor"):
    """Create an editable case, leaving any existing directory untouched."""
    scenario = _example_file(name)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    for filename in ("producers.csv", "inputs.csv", "final.csv"):
        copyfile(DATA_DIR / filename, directory / filename)
    copyfile(scenario, directory / "scenario.json")


def _unique_fields(pairs):
    # The default JSON reader silently keeps the last occurrence of each key.
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"{value} is not a valid JSON number")


def _read_scenario(path):
    scenario = json.loads(
        path.read_text(encoding="utf-8-sig"),
        object_pairs_hook=_unique_fields,
        parse_constant=_invalid_constant,
    )
    if not isinstance(scenario, dict) or "steps" not in scenario:
        raise ValueError("A scenario must be a JSON object with a steps field")
    unknown = set(scenario) - {"steps", "config", "events"}
    if unknown:
        raise ValueError(f"Unknown scenario fields: {sorted(unknown)}")
    options = scenario.get("config", {})
    if not isinstance(options, dict):
        raise TypeError("config must be a JSON object")
    config = Config(**options)
    specs = scenario.get("events", [])
    if not isinstance(specs, list):
        raise TypeError("events must be a JSON array")
    events = []
    for i, fields in enumerate(specs):
        if not isinstance(fields, dict):
            raise TypeError(f"events[{i}] must be a JSON object")
        name = fields.pop("type", None)
        if not isinstance(name, str) or name not in EVENT_TYPES:
            raise ValueError(f"events[{i}]: unknown event type {name!r}")
        try:
            events.append(EVENT_TYPES[name](**fields))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"events[{i}] ({name}): {exc}") from exc
    return scenario["steps"], config, events


def _run(path):
    try:
        steps, config, events = _read_scenario(path)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    economy = Economy.from_csv(path.parent)
    return Simulation(economy, steps, config).run(events)


def run_demo(name="labor"):
    """Run the labor, transport or rebuild example without creating files."""
    return _run(_example_file(name))


def run_case(directory):
    """Run the three CSV tables and scenario.json in a case directory."""
    return _run(Path(directory) / "scenario.json")
