"""Deprecated compatibility shim; implementation lives in :mod:`creo_mechdog.seeds`."""

from typing import Any as _Any
from warnings import warn as _warn

from creo_mechdog import seeds as _implementation

if __name__ != "__main__":
    _warn(
        "seeds is deprecated; import creo_mechdog.seeds instead",
        DeprecationWarning,
        stacklevel=2,
    )

__all__ = [name for name in vars(_implementation) if not name.startswith("_")]


def __getattr__(name: str) -> _Any:
    return getattr(_implementation, name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(dir(_implementation)))


if __name__ == "__main__":
    raise SystemExit(_implementation.main())
