"""Launch the installed MCP service from its existing source checkout entry."""

import importlib
import sys
from warnings import warn as _warn

from creo_mechdog.paths import require_entry_checkout

require_entry_checkout(__file__)
_implementation = importlib.import_module("creo_mechdog.server")

if __name__ == "__main__":
    _implementation.main()
else:
    _warn(
        "server is deprecated as a library; import creo_mechdog.server instead",
        DeprecationWarning,
        stacklevel=2,
    )
    sys.modules[__name__] = _implementation
