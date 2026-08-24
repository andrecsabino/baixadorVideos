from __future__ import annotations

import sys
from pathlib import Path

APP_NAME = "BaixadorYoutube"


def app_data_dir() -> Path:
    base = Path.home() / "AppData" / "Roaming" / APP_NAME
    base.mkdir(parents=True, exist_ok=True)
    return base


def database_path() -> Path:
    return app_data_dir() / "historico.db"


def log_path() -> Path:
    return app_data_dir() / "app.log"


def default_download_dir() -> Path:
    downloads = Path.home() / "Downloads" / APP_NAME
    downloads.mkdir(parents=True, exist_ok=True)
    return downloads


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_root_dir() -> Path:
    if is_frozen():
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent.parent
