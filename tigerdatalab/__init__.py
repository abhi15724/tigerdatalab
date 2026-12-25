"""TigerDataLab — unified data intelligence and AI engineering platform.

The package root intentionally stays lightweight. Public APIs are resolved on
first access so optional subsystems do not break unrelated functionality.
"""
from __future__ import annotations

from importlib import import_module
from typing import Any

from .config import __version__

_EXPORTS = {
    "AnalysisResult": ("core", "AnalysisResult"),
    "analyze": ("core", "analyze"),
    "open": ("core", "open"),
    "large": ("core", "large"),
    "profile": ("core", "profile"),
    "quality_check": ("core", "quality_check"),
    "clean_file": ("core", "clean_file"),
    "TigerDataLabError": ("exceptions", "TigerDataLabError"),
    "UnsupportedFileTypeError": ("exceptions", "UnsupportedFileTypeError"),
    "NoTrendDataError": ("exceptions", "NoTrendDataError"),
    "NoCustomerIdentifierError": ("exceptions", "NoCustomerIdentifierError"),
    "TigerDataLab": ("platform", "TigerDataLab"),
    "create_project": ("platform", "create_project"),
    "DataPipeline": ("platform", "DataPipeline"),
    "DataScience": ("platform", "DataScience"),
    "DatasetProfile": ("platform", "DatasetProfile"),
    "AIProject": ("platform", "AIProject"),
    "CompanyAIProject": ("platform", "CompanyAIProject"),
    "diagnose_runtime": ("diagnostics", "diagnose_runtime"),
    "get_capabilities": ("capabilities", "get_capabilities"),
}

__all__ = [
    "__version__", "AnalysisResult", "analyze", "open", "large", "profile",
    "quality_check", "clean_file", "TigerDataLabError",
    "UnsupportedFileTypeError", "NoTrendDataError",
    "NoCustomerIdentifierError", "TigerDataLab", "create_project",
    "DataPipeline", "DataScience", "DatasetProfile", "AIProject",
    "CompanyAIProject", "diagnose_runtime", "get_capabilities", "ai",
]


def __getattr__(name: str) -> Any:
    if name == "ai":
        value = import_module(".ai", __name__)
    else:
        target = _EXPORTS.get(name)
        if target is None:
            raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
        module_name, attribute = target
        value = getattr(import_module(f".{module_name}", __name__), attribute)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
