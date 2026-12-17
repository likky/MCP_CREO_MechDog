"""Deprecated compatibility shim; implementation lives in :mod:`creo_mechdog.capabilities`."""

from typing import Any as _Any
from warnings import warn as _warn

from creo_mechdog import capabilities as _implementation

_warn(
    "capabilities is deprecated; import creo_mechdog.capabilities instead",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = [name for name in vars(_implementation) if not name.startswith("_")]


def __getattr__(name: str) -> _Any:
    return getattr(_implementation, name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(dir(_implementation)))
