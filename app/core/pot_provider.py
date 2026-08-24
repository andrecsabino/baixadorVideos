from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from app.config.paths import app_root_dir, is_frozen

DEFAULT_PORT = 4416


def _base_dir() -> Path:
    if is_frozen():
        base = Path(getattr(sys, "_MEIPASS", app_root_dir()))
    else:
        base = app_root_dir() / "resources"
    return base / "bgutil-pot"


def server_binary_path() -> Path:
    return _base_dir() / "bgutil-pot.exe"


def plugin_dir() -> Path:
    return _base_dir() / "plugin"


def is_available() -> bool:
    return server_binary_path().is_file() and plugin_dir().is_dir()


def register_plugin() -> None:
    """Deixa o provider bgutil de PO Token descobrível pelo yt-dlp.

    O yt-dlp já escaneia todas as entradas de sys.path à procura de uma
    pasta 'yt_dlp_plugins' (ver yt_dlp/plugins.py) e importa/registra
    qualquer provider encontrado automaticamente na primeira vez que usa
    seus extractors. Isso evita depender das pastas de plugin do perfil do
    usuário (frágil dentro de um executável empacotado) e evita importar o
    módulo manualmente, o que registraria o provider em duplicidade."""
    caminho_plugin = str(plugin_dir())
    if caminho_plugin not in sys.path:
        sys.path.insert(0, caminho_plugin)


class PotServerManager:
    """Sobe e derruba o servidor local bgutil-pot (gerador de PO Tokens)
    junto com o ciclo de vida do app."""

    def __init__(self, port: int = DEFAULT_PORT):
        self._port = port
        self._process: subprocess.Popen | None = None

    def start(self) -> None:
        if not is_available() or self._process is not None:
            return
        self._process = subprocess.Popen(
            [
                str(server_binary_path()),
                "server",
                "--host",
                "127.0.0.1",
                "--port",
                str(self._port),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

    def stop(self) -> None:
        if self._process is None:
            return
        self._process.terminate()
        try:
            self._process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self._process.kill()
        self._process = None
