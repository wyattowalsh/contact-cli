"""Denylist helpers that keep browser-cookie extraction dependencies out."""

from __future__ import annotations

from collections.abc import Iterable

COOKIE_DEPENDENCY_DENYLIST = frozenset(
    {
        "browser-cookie3",
        "browser_cookie3",
        "browsercookie",
        "browser-cookies",
        "browser_cookies",
        "browser-cookie",
        "cookies-from-browser",
        "pycookiecheat",
        "rookiepy",
        "rookies",
    }
)


class CookieDependencyError(ValueError):
    """Raised when a dependency is known to extract browser cookies."""


def normalize_dependency_name(name: str) -> str:
    """Normalize a Python dependency name for denylist checks."""
    base = name.split(";", 1)[0].strip()
    for separator in ("==", ">=", "<=", "~=", "!=", ">", "<"):
        base = base.split(separator, 1)[0]
    return base.strip().casefold().replace(".", "-").replace("_", "-")


def is_cookie_dependency(name: str) -> bool:
    """Return True if a dependency is denied for browser-cookie extraction."""
    normalized = normalize_dependency_name(name)
    denied = {item.replace("_", "-") for item in COOKIE_DEPENDENCY_DENYLIST}
    return normalized in denied or "browser-cookie" in normalized


def assert_no_cookie_dependencies(dependencies: Iterable[str]) -> None:
    """Raise if any dependency is associated with browser-cookie extraction."""
    blocked = sorted({dep for dep in dependencies if is_cookie_dependency(dep)})
    if blocked:
        msg = "Browser cookie extraction dependencies are not allowed: " + ", ".join(blocked)
        raise CookieDependencyError(msg)
