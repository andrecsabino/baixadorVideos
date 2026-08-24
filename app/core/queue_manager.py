from __future__ import annotations

from PySide6.QtCore import QObject, QThreadPool, Signal

from app.core.models import DownloadItem, DownloadRequest, DownloadStatus, ProgressInfo
from app.core.worker import DownloadWorker, novo_item_id
from app.persistence.history_repository import HistoryRepository


class QueueManager(QObject):
    """Orquestra a fila de downloads: cria workers, escuta seus sinais e é o
    único componente que grava no histórico (sempre a partir da GUI thread)."""

    item_adicionado = Signal(object)
    item_titulo_atualizado = Signal(str, str)
    item_progresso = Signal(str, object)
    item_status_mudou = Signal(str, object)
    item_erro = Signal(str, str)

    def __init__(self, history_repository: HistoryRepository, max_simultaneos: int = 2):
        super().__init__()
        self._history = history_repository
        self._pool = QThreadPool()
        self._pool.setMaxThreadCount(max(1, max_simultaneos))
        self._itens: dict[str, DownloadItem] = {}
        self._workers: dict[str, DownloadWorker] = {}

    def set_max_simultaneos(self, valor: int) -> None:
        self._pool.setMaxThreadCount(max(1, valor))

    def adicionar(self, request: DownloadRequest) -> DownloadItem:
        item = DownloadItem(id=novo_item_id(), request=request)
        item.history_id = self._history.add(item)
        self._itens[item.id] = item

        worker = DownloadWorker(item)
        worker.signals.titulo_obtido.connect(self._on_titulo_obtido)
        worker.signals.progresso.connect(self._on_progresso)
        worker.signals.convertendo.connect(self._on_convertendo)
        worker.signals.concluido.connect(self._on_concluido)
        worker.signals.erro.connect(self._on_erro)
        worker.signals.cancelado.connect(self._on_cancelado)
        self._workers[item.id] = worker

        self.item_adicionado.emit(item)
        self._pool.start(worker)
        return item

    def cancelar(self, item_id: str) -> None:
        worker = self._workers.get(item_id)
        if worker is not None:
            worker.cancel()

    def obter_titulo(self, item_id: str) -> str:
        item = self._itens.get(item_id)
        if item is None:
            return ""
        return item.titulo or item.request.url

    def _on_titulo_obtido(self, item_id: str, titulo: str) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.titulo = titulo
        self._history.update_status(item.history_id, item.status, titulo=titulo)
        self.item_titulo_atualizado.emit(item_id, titulo)

    def _on_progresso(self, item_id: str, progresso: ProgressInfo) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.progress = progresso
        item.status = DownloadStatus.BAIXANDO
        self.item_progresso.emit(item_id, progresso)

    def _on_convertendo(self, item_id: str) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.status = DownloadStatus.CONVERTENDO
        self._history.update_status(item.history_id, item.status)
        self.item_status_mudou.emit(item_id, item.status)

    def _on_concluido(self, item_id: str, caminho: str) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.status = DownloadStatus.CONCLUIDO
        item.caminho_arquivo = caminho
        self._history.update_status(item.history_id, item.status, caminho_arquivo=caminho)
        self.item_status_mudou.emit(item_id, item.status)
        self._workers.pop(item_id, None)

    def _on_erro(self, item_id: str, mensagem: str) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.status = DownloadStatus.ERRO
        item.mensagem_erro = mensagem
        self._history.update_status(item.history_id, item.status, mensagem_erro=mensagem)
        self.item_status_mudou.emit(item_id, item.status)
        self.item_erro.emit(item_id, mensagem)
        self._workers.pop(item_id, None)

    def _on_cancelado(self, item_id: str) -> None:
        item = self._itens.get(item_id)
        if item is None:
            return
        item.status = DownloadStatus.CANCELADO
        self._history.update_status(item.history_id, item.status)
        self.item_status_mudou.emit(item_id, item.status)
        self._workers.pop(item_id, None)
