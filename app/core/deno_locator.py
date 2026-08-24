from __future__ import annotations

import sys
from pathlib import Path

from app.config.paths import app_root_dir, is_frozen


def deno_path() -> Path:
    if is_frozen():
        base = Path(getattr(sys, "_MEIPASS", app_root_dir()))
        return base / "deno" / "deno.exe"
    return app_root_dir() / "resources" / "deno" / "deno.exe"


def is_available() -> bool:
    return deno_path().is_file()
