from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from app.core.models import DownloadItem, DownloadStatus, ProgressInfo

_STATUS_LABEL = {
    DownloadStatus.NA_FILA: "Na fila",
    DownloadStatus.BAIXANDO: "Baixando",
    DownloadStatus.CONVERTENDO: "Convertendo",
    DownloadStatus.CONCLUIDO: "Concluído",
    DownloadStatus.ERRO: "Erro",
    DownloadStatus.CANCELADO: "Cancelado",
}


class QueueItemWidget(QFrame):
    cancelar_solicitado = Signal(str)

    def __init__(self, item: DownloadItem, parent=None):
        super().__init__(parent)
        self.item_id = item.id
        self.setObjectName("card")
        self._montar_ui(item)

    def _montar_ui(self, item: DownloadItem) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)

        linha_topo = QHBoxLayout()
        self._label_titulo = QLabel(item.titulo or item.request.url)
        self._label_titulo.setWordWrap(True)
        linha_topo.addWidget(self._label_titulo, stretch=1)

        self._botao_cancelar = QPushButton("Cancelar")
        self._botao_cancelar.setObjectName("botaoSecundario")
        self._botao_cancelar.clicked.connect(lambda: self.cancelar_solicitado.emit(self.item_id))
        linha_topo.addWidget(self._botao_cancelar)
        layout.addLayout(linha_topo)

        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        layout.addWidget(self._progress_bar)

        linha_status = QHBoxLayout()
        self._label_status = QLabel(_STATUS_LABEL[item.status])
        linha_status.addWidget(self._label_status)
        linha_status.addStretch()
        self._label_detalhe = QLabel("")
        linha_status.addWidget(self._label_detalhe)
        layout.addLayout(linha_status)

    def atualizar_titulo(self, titulo: str) -> None:
        self._label_titulo.setText(titulo)

    def atualizar_progresso(self, progresso: ProgressInfo) -> None:
        self._progress_bar.setValue(int(progresso.percent))
        velocidade = _formatar_velocidade(progresso.speed)
        eta = _formatar_eta(progresso.eta)
        texto = "  ·  ".join(t for t in (velocidade, eta) if t)
        self._label_detalhe.setText(texto)

    def atualizar_status(self, status: DownloadStatus) -> None:
        self._label_status.setText(_STATUS_LABEL[status])
        if status == DownloadStatus.CONCLUIDO:
            self._progress_bar.setValue(100)
            self._botao_cancelar.setEnabled(False)
            self._label_status.setObjectName("sucesso")
        elif status in (DownloadStatus.ERRO, DownloadStatus.CANCELADO):
            self._botao_cancelar.setEnabled(False)
            self._label_status.setObjectName("erro")
        self._reaplicar_estilo(self._label_status)

    def mostrar_erro(self, mensagem: str) -> None:
        self._label_detalhe.setObjectName("erro")
        self._label_detalhe.setText(mensagem)
        self._reaplicar_estilo(self._label_detalhe)

    @staticmethod
    def _reaplicar_estilo(widget) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)


def _formatar_velocidade(bytes_por_segundo: float | None) -> str:
    if not bytes_por_segundo:
        return ""
    mb = bytes_por_segundo / (1024 * 1024)
    return f"{mb:.1f} MB/s"


def _formatar_eta(segundos: int | None) -> str:
    if not segundos:
        return ""
    minutos, seg = divmod(int(segundos), 60)
    return f"{minutos:02d}:{seg:02d} restantes"
