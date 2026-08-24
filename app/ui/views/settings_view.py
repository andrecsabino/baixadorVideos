from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.config.settings import AppSettings


class SettingsView(QWidget):
    configuracoes_alteradas = Signal(object)

    def __init__(self, settings: AppSettings, parent: QWidget | None = None):
        super().__init__(parent)
        self._settings = settings
        self._montar_ui()

    def _montar_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(QLabel("Pasta de destino padrão"))
        linha_pasta = QHBoxLayout()
        self._campo_pasta = QLineEdit(self._settings.pasta_destino)
        linha_pasta.addWidget(self._campo_pasta)
        botao_escolher = QPushButton("Escolher...")
        botao_escolher.setObjectName("botaoSecundario")
        botao_escolher.clicked.connect(self._escolher_pasta)
        linha_pasta.addWidget(botao_escolher)
        layout.addLayout(linha_pasta)

        layout.addWidget(QLabel("Downloads simultâneos"))
        self._spin_simultaneos = QSpinBox()
        self._spin_simultaneos.setRange(1, 5)
        self._spin_simultaneos.setValue(self._settings.max_downloads_simultaneos)
        layout.addWidget(self._spin_simultaneos)

        layout.addWidget(QLabel("Formato padrão"))
        self._combo_formato = QComboBox()
        self._combo_formato.addItems(["mp4", "mp3"])
        self._combo_formato.setCurrentText(self._settings.formato_padrao)
        layout.addWidget(self._combo_formato)

        layout.addWidget(QLabel("Cookies do navegador (necessário para conteúdo privado/restrito do Instagram, e ajuda com bloqueios do YouTube)"))
        self._combo_cookies = QComboBox()
        self._combo_cookies.addItem("Nenhum", "")
        self._combo_cookies.addItem("Chrome", "chrome")
        self._combo_cookies.addItem("Edge", "edge")
        self._combo_cookies.addItem("Firefox", "firefox")
        self._combo_cookies.addItem("Brave", "brave")
        indice_atual = self._combo_cookies.findData(self._settings.cookies_navegador or "")
        if indice_atual >= 0:
            self._combo_cookies.setCurrentIndex(indice_atual)
        layout.addWidget(self._combo_cookies)

        self._checkbox_limpar_metadados = QCheckBox(
            "Remover metadados dos arquivos baixados (título, autor, tags técnicas)"
        )
        self._checkbox_limpar_metadados.setChecked(self._settings.limpar_metadados)
        layout.addWidget(self._checkbox_limpar_metadados)

        botao_salvar = QPushButton("Salvar configurações")
        botao_salvar.clicked.connect(self._salvar)
        layout.addWidget(botao_salvar)

        layout.addStretch()

    def _escolher_pasta(self) -> None:
        pasta = QFileDialog.getExistingDirectory(
            self, "Escolher pasta de destino", self._campo_pasta.text()
        )
        if pasta:
            self._campo_pasta.setText(pasta)

    def _salvar(self) -> None:
        self._settings.pasta_destino = self._campo_pasta.text()
        self._settings.max_downloads_simultaneos = self._spin_simultaneos.value()
        self._settings.formato_padrao = self._combo_formato.currentText()
        self._settings.cookies_navegador = str(self._combo_cookies.currentData() or "")
        self._settings.limpar_metadados = self._checkbox_limpar_metadados.isChecked()
        self._settings.save()
        self.configuracoes_alteradas.emit(self._settings)
