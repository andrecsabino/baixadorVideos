from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from app.core.models import DownloadItem, DownloadStatus, ProgressInfo
from app.ui.widgets.queue_item_widget import QueueItemWidget


class QueueView(QWidget):
    cancelar_solicitado = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._itens_widgets: dict[str, QueueItemWidget] = {}
        self._montar_ui()

    def _montar_ui(self) -> None:
        layout_externo = QVBoxLayout(self)
        layout_externo.setContentsMargins(20, 20, 20, 20)

        self._label_vazio = QLabel("Nenhum download na fila.")
        layout_externo.addWidget(self._label_vazio)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        conteudo = QWidget()
        self._layout_itens = QVBoxLayout(conteudo)
        self._layout_itens.addStretch()
        scroll.setWidget(conteudo)
        layout_externo.addWidget(scroll)

    def adicionar_item(self, item: DownloadItem) -> None:
        widget = QueueItemWidget(item)
        widget.cancelar_solicitado.connect(self.cancelar_solicitado)
        self._itens_widgets[item.id] = widget
        self._layout_itens.insertWidget(self._layout_itens.count() - 1, widget)
        self._label_vazio.setVisible(False)

    def atualizar_titulo(self, item_id: str, titulo: str) -> None:
        widget = self._itens_widgets.get(item_id)
        if widget:
            widget.atualizar_titulo(titulo)

    def atualizar_progresso(self, item_id: str, progresso: ProgressInfo) -> None:
        widget = self._itens_widgets.get(item_id)
        if widget:
            widget.atualizar_progresso(progresso)

    def atualizar_status(self, item_id: str, status: DownloadStatus) -> None:
        widget = self._itens_widgets.get(item_id)
        if widget:
            widget.atualizar_status(status)

    def mostrar_erro(self, item_id: str, mensagem: str) -> None:
        widget = self._itens_widgets.get(item_id)
        if widget:
            widget.mostrar_erro(mensagem)
