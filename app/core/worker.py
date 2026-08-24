from __future__ import annotations

import time
import uuid

from PySide6.QtCore import QObject, QRunnable, Signal

from app.core.downloader import YoutubeDownloader
from app.core.errors import translate_error
from app.core.models import DownloadItem, DownloadStatus, ProgressInfo

_THROTTLE_SECONDS = 0.2
_THROTTLE_PERCENT = 1.0


class WorkerSignals(QObject):
    titulo_obtido = Signal(str, str)
    progresso = Signal(str, object)
    convertendo = Signal(str)
    concluido = Signal(str, str)
    erro = Signal(str, str)
    cancelado = Signal(str)


class DownloadWorker(QRunnable):
    def __init__(self, item: DownloadItem):
        super().__init__()
        self.item = item
        self.signals = WorkerSignals()
        self._downloader = YoutubeDownloader(item.request, self._on_progress, self._on_postprocess)
        self._last_emit_ts = 0.0
        self._last_percent = -1.0

    def cancel(self) -> None:
        self._downloader.cancel()

    def run(self) -> None:
        try:
            titulo = self._downloader.extract_title()
            self.signals.titulo_obtido.emit(self.item.id, titulo)

            caminho, _info = self._downloader.download()
            self.signals.concluido.emit(self.item.id, caminho)
        except Exception as exc:  # noqa: BLE001 - traduzido e reportado à UI
            traducao = translate_error(exc)
            if traducao.status == DownloadStatus.CANCELADO:
                self.signals.cancelado.emit(self.item.id)
            else:
                self.signals.erro.emit(self.item.id, traducao.mensagem)

    def _on_progress(self, d: dict) -> None:
        if d.get("status") != "downloading":
            return

        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        baixado = d.get("downloaded_bytes", 0)
        percent = (baixado / total * 100) if total else 0.0

        agora = time.monotonic()
        mudou_significativo = abs(percent - self._last_percent) >= _THROTTLE_PERCENT
        passou_tempo = (agora - self._last_emit_ts) >= _THROTTLE_SECONDS
        if not (mudou_significativo or passou_tempo):
            return

        self._last_emit_ts = agora
        self._last_percent = percent

        progresso = ProgressInfo(
            percent=percent,
            downloaded_bytes=baixado,
            total_bytes=total,
            speed=d.get("speed"),
            eta=d.get("eta"),
            status=DownloadStatus.BAIXANDO,
        )
        self.signals.progresso.emit(self.item.id, progresso)

    def _on_postprocess(self, d: dict) -> None:
        if d.get("status") == "started":
            self.signals.convertendo.emit(self.item.id)


def novo_item_id() -> str:
    return uuid.uuid4().hex
