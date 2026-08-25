from __future__ import annotations

import os
import subprocess

from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from app.persistence.history_repository import HistoryRepository
from app.ui.models.history_table_model import HistoryTableModel


class HistoryView(QWidget):
    def __init__(self, history_repository: HistoryRepository, parent: QWidget | None = None):
        super().__init__(parent)
        self._history = history_repository
        self._model = HistoryTableModel()
        self._linhas_completas: list = []
        self._montar_ui()
        self.atualizar()

    def _montar_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        linha_topo = QHBoxLayout()
        self._campo_busca = QLineEdit()
        self._campo_busca.setPlaceholderText("Buscar por título...")
        self._campo_busca.textChanged.connect(self._filtrar)
        linha_topo.addWidget(self._campo_busca)

        botao_atualizar = QPushButton("Atualizar")
        botao_atualizar.setObjectName("botaoSecundario")
        botao_atualizar.clicked.connect(self.atualizar)
        linha_topo.addWidget(botao_atualizar)

        botao_abrir_pasta = QPushButton("Abrir pasta")
        botao_abrir_pasta.setObjectName("botaoSecundario")
        botao_abrir_pasta.clicked.connect(self._abrir_pasta_selecionada)
        linha_topo.addWidget(botao_abrir_pasta)
        layout.addLayout(linha_topo)

        self._tabela = QTableView()
        self._tabela.setModel(self._model)
        self._tabela.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._tabela.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self._tabela.selectionModel().selectionChanged.connect(self._on_selecao_mudou)
        layout.addWidget(self._tabela)

        linha_link = QHBoxLayout()
        linha_link.addWidget(QLabel("Link:"))
        self._campo_link = QLineEdit()
        self._campo_link.setReadOnly(True)
        self._campo_link.setPlaceholderText("Selecione um item da lista para ver o link")
        linha_link.addWidget(self._campo_link)
        self._botao_copiar_link = QPushButton("Copiar link")
        self._botao_copiar_link.setObjectName("botaoSecundario")
        self._botao_copiar_link.setEnabled(False)
        self._botao_copiar_link.clicked.connect(self._copiar_link)
        linha_link.addWidget(self._botao_copiar_link)
        layout.addLayout(linha_link)

    def atualizar(self) -> None:
        self._linhas_completas = self._history.list_all()
        self._model.set_linhas(self._linhas_completas)

    def _filtrar(self, texto: str) -> None:
        texto = texto.lower().strip()
        if not texto:
            self._model.set_linhas(self._linhas_completas)
            return
        filtradas = [
            linha for linha in self._linhas_completas
            if texto in (linha["titulo"] or "").lower()
        ]
        self._model.set_linhas(filtradas)

    def _abrir_pasta_selecionada(self) -> None:
        indices = self._tabela.selectionModel().selectedRows()
        if not indices:
            return
        caminho = self._model.caminho_arquivo(indices[0].row())
        if caminho and os.path.exists(caminho):
            subprocess.run(["explorer", f"/select,{os.path.normpath(caminho)}"])

    def _on_selecao_mudou(self, selected, deselected) -> None:
        indices = self._tabela.selectionModel().selectedRows()
        if not indices:
            self._campo_link.clear()
            self._botao_copiar_link.setEnabled(False)
            return
        url = self._model.url(indices[0].row())
        self._campo_link.setText(url)
        self._botao_copiar_link.setEnabled(bool(url))

    def _copiar_link(self) -> None:
        texto = self._campo_link.text()
        if texto:
            QGuiApplication.clipboard().setText(texto)
