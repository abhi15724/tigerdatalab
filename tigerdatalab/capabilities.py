"""Runtime capability detection without importing heavy optional packages."""
from __future__ import annotations

import importlib
import importlib.util
from typing import Any

_OPTIONAL_MODULES = {
    "sqlite": "sqlite3",
    "duckdb": "duckdb",
    "postgres": "psycopg",
    "torch": "torch",
    "transformers": "transformers",
    "fastapi": "fastapi",
    "pyarrow": "pyarrow",
    "plotly": "plotly",
}


def _probe(module_name: str, *, verify_import: bool = False) -> dict[str, Any]:
    """Return availability and a useful reason without hiding broken installs."""
    try:
        spec = importlib.util.find_spec(module_name)
    except (ImportError, ModuleNotFoundError, ValueError) as exc:
        return {"available": False, "reason": str(exc)}
    if spec is None:
        return {"available": False, "reason": f"Module {module_name!r} is not installed."}
    if verify_import:
        try:
            importlib.import_module(module_name)
        except (ImportError, OSError) as exc:
            return {"available": False, "reason": str(exc)}
    return {"available": True, "reason": None}


def get_capabilities(*, verify_imports: bool = False) -> dict[str, dict[str, Any]]:
    """Report optional runtime capabilities.

    By default this checks module discoverability only. Set verify_imports=True
    to actually import each optional module (which may load native libraries).
    SQLite is always import-probed because an embedded Python build can expose
    a module spec while lacking its native _sqlite3 extension.
    """
    return {
        capability: _probe(module, verify_import=verify_imports or capability == "sqlite")
        for capability, module in _OPTIONAL_MODULES.items()
    }
