"""Use the version installed from pyproject.toml for both the CLI and results."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("disaster_footprint")
except PackageNotFoundError:  # Running directly from an unpacked source tree.
    __version__ = "unknown"
