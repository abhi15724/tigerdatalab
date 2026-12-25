"""Human- and machine-readable runtime diagnostics for TigerDataLab."""
from __future__ import annotations

import platform
import sys
from typing import Any

from . import __version__
from .capabilities import get_capabilities


def diagnose_runtime(*, verify_optional_imports: bool = False) -> dict[str, Any]:
    """Describe the current Python runtime and available optional capabilities.

    This function is safe to call in notebooks and restricted runtimes. It does
    not connect to databases, contact providers, or inspect environment secrets.
    """
    return {
        "tigerdatalab_version": __version__,
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "executable": sys.executable,
        "capabilities": get_capabilities(verify_imports=verify_optional_imports),
    }
