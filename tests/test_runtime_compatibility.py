"""Regression tests for lightweight imports and restricted Python runtimes."""
from __future__ import annotations

import os
import subprocess
import sys


def test_package_version_is_consistent():
    import tigerdatalab
    from tigerdatalab.config import __version__

    assert tigerdatalab.__version__ == __version__ == "4.1.1"


def test_diagnostics_reports_sqlite_capability():
    from tigerdatalab import diagnose_runtime

    report = diagnose_runtime()
    assert "sqlite" in report["capabilities"]
    assert isinstance(report["capabilities"]["sqlite"]["available"], bool)


def test_package_and_ai_namespace_import_without_sqlite():
    script = r"""
import builtins
original_import = builtins.__import__

def deny_sqlite(name, globals=None, locals=None, fromlist=(), level=0):
    if name == "sqlite3" or name.startswith("sqlite3."):
        raise ModuleNotFoundError("simulated missing sqlite3", name="sqlite3")
    return original_import(name, globals, locals, fromlist, level)

builtins.__import__ = deny_sqlite

import tigerdatalab
import tigerdatalab.ai
from tigerdatalab import diagnose_runtime
assert callable(diagnose_runtime)
assert tigerdatalab.__version__ == "4.1.1"
"""
    env = os.environ.copy()
    result = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.returncode == 0, result.stdout + result.stderr
