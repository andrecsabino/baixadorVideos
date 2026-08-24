from __future__ import annotations

import sys
from pathlib import Path

from app.config.paths import app_root_dir, is_frozen


def ffmpeg_path() -> Path:
    if is_frozen():
        # PyInstaller sempre expõe em sys._MEIPASS o diretório onde os
        # `binaries=[...]` do .spec foram colocados — no modo onedir (padrão
        # desde o PyInstaller 6.x) isso é a pasta "_internal" ao lado do
        # .exe, não o diretório do .exe em si.
        base = Path(getattr(sys, "_MEIPASS", app_root_dir()))
        return base / "ffmpeg" / "ffmpeg.exe"
    return app_root_dir() / "resources" / "ffmpeg" / "ffmpeg.exe"


def is_available() -> bool:
    return ffmpeg_path().is_file()
