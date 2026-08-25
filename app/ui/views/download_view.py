from __future__ import annotations

from PySide6.QtCore import QThreadPool, QTimer, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.core.downloader import rotular_altura
from app.core.ffmpeg_locator import is_available as ffmpeg_disponivel
from app.core.models import DownloadFormat, DownloadRequest
from app.core.worker import ResolutionCheckWorker

_QUALIDADES_PADRAO = ["melhor", "1080p", "720p", "480p"]
_DEBOUNCE_MS = 800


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
        self._url_em_verificacao: str | None = None
        self._montar_ui()

    def _montar_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(QLabel("URL do vídeo (YouTube, Instagram, TikTok...)"))
        self._campo_url = QLineEdit()
        self._campo_url.setPlaceholderText("Cole aqui o link do vídeo")
        self._campo_url.textChanged.connect(self._on_url_mudou)
        layout.addWidget(self._campo_url)

        self._timer_verificacao = QTimer(self)
        self._timer_verificacao.setSingleShot(True)
        self._timer_verificacao.setInterval(_DEBOUNCE_MS)
        self._timer_verificacao.timeout.connect(self._verificar_resolucoes)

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
        self._combo_qualidade.addItems(_QUALIDADES_PADRAO)
        coluna_qualidade.addWidget(self._combo_qualidade)
        linha_opcoes.addLayout(coluna_qualidade)

        layout.addLayout(linha_opcoes)

        self._label_status_qualidade = QLabel("")
        self._label_status_qualidade.setObjectName("aviso")
        self._label_status_qualidade.setVisible(False)
        layout.addWidget(self._label_status_qualidade)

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

    def _on_url_mudou(self, texto: str) -> None:
        self._timer_verificacao.stop()
        texto = texto.strip()
        if not texto.startswith(("http://", "https://")):
            self._resetar_qualidades()
            return
        self._timer_verificacao.start()

    def _verificar_resolucoes(self) -> None:
        url = self._campo_url.text().strip()
        if not url.startswith(("http://", "https://")):
            return

        self._url_em_verificacao = url
        self._label_status_qualidade.setText("Verificando resoluções disponíveis...")
        self._label_status_qualidade.setVisible(True)

        worker = ResolutionCheckWorker(url, self._cookies_navegador)
        worker.signals.concluido.connect(self._on_resolucoes_encontradas)
        worker.signals.erro.connect(self._on_resolucoes_falhou)
        QThreadPool.globalInstance().start(worker)

    def _on_resolucoes_encontradas(self, url: str, alturas: list) -> None:
        if url != self._url_em_verificacao:
            return  # usuário já trocou a URL — resultado desatualizado

        self._label_status_qualidade.setVisible(False)
        if not alturas:
            return

        qualidade_atual = self._combo_qualidade.currentText()
        self._combo_qualidade.clear()
        self._combo_qualidade.addItem("melhor")
        for altura in alturas:
            self._combo_qualidade.addItem(rotular_altura(altura))

        indice = self._combo_qualidade.findText(qualidade_atual)
        self._combo_qualidade.setCurrentIndex(indice if indice >= 0 else 0)

        maior = alturas[0]
        if maior >= 2160:
            self._label_status_qualidade.setText(
                f"Este vídeo está disponível em até {rotular_altura(maior)}."
            )
            self._label_status_qualidade.setVisible(True)

    def _on_resolucoes_falhou(self, url: str, mensagem: str) -> None:
        if url != self._url_em_verificacao:
            return
        self._label_status_qualidade.setVisible(False)

    def _resetar_qualidades(self) -> None:
        self._url_em_verificacao = None
        self._label_status_qualidade.setVisible(False)
        qualidade_atual = self._combo_qualidade.currentText()
        self._combo_qualidade.clear()
        self._combo_qualidade.addItems(_QUALIDADES_PADRAO)
        indice = self._combo_qualidade.findText(qualidade_atual)
        self._combo_qualidade.setCurrentIndex(indice if indice >= 0 else 0)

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
