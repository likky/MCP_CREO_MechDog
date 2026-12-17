"""Deprecated compatibility shim; implementation lives in :mod:`creo_mechdog.airfoil`."""

from typing import Any as _Any
from warnings import warn as _warn

from creo_mechdog import airfoil as _implementation

_warn(
    "airfoil is deprecated; import creo_mechdog.airfoil instead",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = [name for name in vars(_implementation) if not name.startswith("_")]


def __getattr__(name: str) -> _Any:
    return getattr(_implementation, name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(dir(_implementation)))
