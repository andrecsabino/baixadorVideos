from __future__ import annotations

from PySide6.QtWidgets import QApplication, QMainWindow, QStyle, QSystemTrayIcon, QTabWidget

from app.config.settings import AppSettings
from app.core.models import DownloadRequest, DownloadStatus
from app.core.queue_manager import QueueManager
from app.persistence.history_repository import HistoryRepository
from app.ui.theme import STYLESHEET
from app.ui.views.download_view import DownloadView
from app.ui.views.history_view import HistoryView
from app.ui.views.queue_view import QueueView
from app.ui.views.settings_view import SettingsView


class MainWindow(QMainWindow):
    def __init__(
        self,
        settings: AppSettings,
        queue_manager: QueueManager,
        history_repository: HistoryRepository,
    ):
        super().__init__()
        self._settings = settings
        self._queue_manager = queue_manager
        self._history_repository = history_repository

        self.setWindowTitle("Baixador de Vídeos")
        self.resize(900, 600)
        self.setStyleSheet(STYLESHEET)

        self._montar_ui()
        self._configurar_notificacoes()
        self._conectar_sinais()

    def _montar_ui(self) -> None:
        self._abas = QTabWidget()
        self.setCentralWidget(self._abas)

        self._download_view = DownloadView(
            self._settings.pasta_destino,
            self._settings.cookies_navegador,
            self._settings.limpar_metadados,
        )
        self._queue_view = QueueView()
        self._history_view = HistoryView(self._history_repository)
        self._settings_view = SettingsView(self._settings)

        self._abas.addTab(self._download_view, "Novo Download")
        self._abas.addTab(self._queue_view, "Fila")
        self._abas.addTab(self._history_view, "Histórico")
        self._abas.addTab(self._settings_view, "Configurações")
        self._abas.currentChanged.connect(self._on_aba_mudou)

    def _configurar_notificacoes(self) -> None:
        icone = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown)
        self._tray_icon = QSystemTrayIcon(icone, self)
        self._tray_icon.setToolTip("Baixador de Vídeos")
        self._tray_icon.show()

    def _conectar_sinais(self) -> None:
        self._download_view.solicitado.connect(self._on_download_solicitado)
        self._queue_view.cancelar_solicitado.connect(self._queue_manager.cancelar)

        self._queue_manager.item_adicionado.connect(self._queue_view.adicionar_item)
        self._queue_manager.item_titulo_atualizado.connect(self._queue_view.atualizar_titulo)
        self._queue_manager.item_progresso.connect(self._queue_view.atualizar_progresso)
        self._queue_manager.item_status_mudou.connect(self._queue_view.atualizar_status)
        self._queue_manager.item_status_mudou.connect(self._on_item_status_mudou)
        self._queue_manager.item_erro.connect(self._queue_view.mostrar_erro)

        self._settings_view.configuracoes_alteradas.connect(self._on_configuracoes_alteradas)

    def _on_download_solicitado(self, request: DownloadRequest) -> None:
        self._queue_manager.adicionar(request)
        self._abas.setCurrentWidget(self._queue_view)

    def _on_configuracoes_alteradas(self, settings: AppSettings) -> None:
        self._download_view.set_pasta_destino(settings.pasta_destino)
        self._download_view.set_cookies_navegador(settings.cookies_navegador)
        self._download_view.set_limpar_metadados(settings.limpar_metadados)
        self._queue_manager.set_max_simultaneos(settings.max_downloads_simultaneos)

    def _on_aba_mudou(self, indice: int) -> None:
        if self._abas.widget(indice) is self._history_view:
            self._history_view.atualizar()

    def _on_item_status_mudou(self, item_id: str, status: DownloadStatus) -> None:
        if status != DownloadStatus.CONCLUIDO:
            return
        titulo = self._queue_manager.obter_titulo(item_id)
        self._tray_icon.showMessage(
            "Download concluído",
            titulo,
            QSystemTrayIcon.MessageIcon.Information,
            5000,
        )
