"""FastAPI application for the GardenPost service."""

from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version("gardenpost")
except PackageNotFoundError:  # pragma: no cover - package metadata missing in dev env
    __version__ = "0.1.0"

__all__ = ["__version__"]
