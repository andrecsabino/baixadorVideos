from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.core.ffmpeg_locator import is_available as ffmpeg_disponivel
from app.core.models import DownloadFormat, DownloadRequest


class DownloadView(QWidget):
    solicitado = Signal(object)

    def __init__(
        self,
        pasta_destino_padrao: str,
        cookies_navegador_padrao: str | None,
        limpar_metadados_padrao: bool,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._pasta_destino = pasta_destino_padrao
        self._cookies_navegador = cookies_navegador_padrao
        self._limpar_metadados = limpar_metadados_padrao
        self._montar_ui()

    def _montar_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(QLabel("URL do vídeo (YouTube, Instagram, TikTok...)"))
        self._campo_url = QLineEdit()
        self._campo_url.setPlaceholderText("Cole aqui o link do vídeo")
        layout.addWidget(self._campo_url)

        linha_opcoes = QHBoxLayout()

        coluna_formato = QVBoxLayout()
        coluna_formato.addWidget(QLabel("Formato"))
        self._combo_formato = QComboBox()
        self._combo_formato.addItem("Vídeo (MP4)", DownloadFormat.MP4)
        self._combo_formato.addItem("Áudio (MP3)", DownloadFormat.MP3)
        self._combo_formato.currentIndexChanged.connect(self._atualizar_visibilidade_qualidade)
        coluna_formato.addWidget(self._combo_formato)
        linha_opcoes.addLayout(coluna_formato)

        coluna_qualidade = QVBoxLayout()
        self._label_qualidade = QLabel("Qualidade")
        coluna_qualidade.addWidget(self._label_qualidade)
        self._combo_qualidade = QComboBox()
        self._combo_qualidade.addItems(["melhor", "1080p", "720p", "480p"])
        coluna_qualidade.addWidget(self._combo_qualidade)
        linha_opcoes.addLayout(coluna_qualidade)

        layout.addLayout(linha_opcoes)

        self._aviso_ffmpeg = QLabel(
            "ffmpeg não encontrado — extração de áudio MP3 está desabilitada."
        )
        self._aviso_ffmpeg.setObjectName("aviso")
        ffmpeg_ok = ffmpeg_disponivel()
        self._aviso_ffmpeg.setVisible(not ffmpeg_ok)
        layout.addWidget(self._aviso_ffmpeg)
        if not ffmpeg_ok:
            item_mp3 = self._combo_formato.model().item(1)
            if item_mp3 is not None:
                item_mp3.setEnabled(False)

        self._botao_adicionar = QPushButton("Adicionar à fila")
        self._botao_adicionar.clicked.connect(self._on_adicionar_clicado)
        layout.addWidget(self._botao_adicionar)

        layout.addStretch()

    def _atualizar_visibilidade_qualidade(self) -> None:
        eh_mp4 = self._combo_formato.currentData() == DownloadFormat.MP4
        self._label_qualidade.setVisible(eh_mp4)
        self._combo_qualidade.setVisible(eh_mp4)

    def _on_adicionar_clicado(self) -> None:
        url = self._campo_url.text().strip()
        if not url:
            return

        request = DownloadRequest(
            url=url,
            formato=DownloadFormat(self._combo_formato.currentData()),
            qualidade=self._combo_qualidade.currentText(),
            pasta_destino=self._pasta_destino,
            cookies_navegador=self._cookies_navegador,
            limpar_metadados=self._limpar_metadados,
        )
        self.solicitado.emit(request)
        self._campo_url.clear()

    def set_pasta_destino(self, pasta: str) -> None:
        self._pasta_destino = pasta

    def set_cookies_navegador(self, valor: str | None) -> None:
        self._cookies_navegador = valor

    def set_limpar_metadados(self, valor: bool) -> None:
        self._limpar_metadados = valor
