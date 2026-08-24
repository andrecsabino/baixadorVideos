from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.config.paths import database_path
from app.config.settings import AppSettings
from app.core.queue_manager import QueueManager
from app.core.pot_provider import PotServerManager
from app.core.pot_provider import is_available as pot_provider_disponivel
from app.core.pot_provider import register_plugin as registrar_pot_provider
from app.persistence.database import connect
from app.persistence.history_repository import HistoryRepository
from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Baixador de Vídeos")
    app.setOrganizationName("Hostweb")

    pot_server = None
    if pot_provider_disponivel():
        registrar_pot_provider()
        pot_server = PotServerManager()
        pot_server.start()
        app.aboutToQuit.connect(pot_server.stop)

    settings = AppSettings.load()
    conn = connect(database_path())
    history_repository = HistoryRepository(conn)
    queue_manager = QueueManager(history_repository, settings.max_downloads_simultaneos)

    window = MainWindow(settings, queue_manager, history_repository)
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
