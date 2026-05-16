"""Platform-aware filesystem paths for Contact CLI."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

APP_NAME = "contact-cli"


@dataclass(frozen=True)
class AppPaths:
    """Filesystem locations used by Contact CLI."""

    config_dir: Path
    data_dir: Path
    cache_dir: Path

    def create(self) -> None:
        """Create local application directories without writing secrets or provider data."""
        for path in (self.config_dir, self.data_dir, self.cache_dir):
            path.mkdir(parents=True, exist_ok=True)


def _default_home() -> Path:
    return Path.home()


def get_app_paths(base_dir: Path | None = None) -> AppPaths:
    """Return Contact CLI paths without requiring third-party packages."""
    if base_dir is not None:
        root = base_dir.expanduser().resolve()
        return AppPaths(root / "config", root / "data", root / "cache")

    home = _default_home()
    if sys.platform == "darwin":
        return AppPaths(
            home / "Library" / "Application Support" / APP_NAME,
            home / "Library" / "Application Support" / APP_NAME / "data",
            home / "Library" / "Caches" / APP_NAME,
        )
    if os.name == "nt":
        local_app_data = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
        roaming_app_data = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
        return AppPaths(
            roaming_app_data / APP_NAME,
            local_app_data / APP_NAME / "data",
            local_app_data / APP_NAME / "cache",
        )
    xdg_config = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config"))
    xdg_data = Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share"))
    xdg_cache = Path(os.environ.get("XDG_CACHE_HOME", home / ".cache"))
    return AppPaths(xdg_config / APP_NAME, xdg_data / APP_NAME, xdg_cache / APP_NAME)
