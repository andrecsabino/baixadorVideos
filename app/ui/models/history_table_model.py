from __future__ import annotations

import sqlite3

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

_COLUNAS = ["Título", "Formato", "Qualidade", "Status", "Data", "Arquivo"]


class HistoryTableModel(QAbstractTableModel):
    def __init__(self, linhas: list[sqlite3.Row] | None = None, parent=None):
        super().__init__(parent)
        self._linhas: list[sqlite3.Row] = linhas or []

    def set_linhas(self, linhas: list[sqlite3.Row]) -> None:
        self.beginResetModel()
        self._linhas = linhas
        self.endResetModel()

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._linhas)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(_COLUNAS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return _COLUNAS[section]
        return None

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        linha = self._linhas[index.row()]
        coluna = index.column()
        if coluna == 0:
            return linha["titulo"] or linha["url"]
        if coluna == 1:
            return linha["formato"]
        if coluna == 2:
            return linha["qualidade"]
        if coluna == 3:
            return linha["status"]
        if coluna == 4:
            return (linha["data_criacao"] or "")[:19].replace("T", " ")
        if coluna == 5:
            return linha["caminho_arquivo"] or ""
        return None

    def caminho_arquivo(self, row: int) -> str | None:
        return self._linhas[row]["caminho_arquivo"]

    def url(self, row: int) -> str:
        return self._linhas[row]["url"] or ""
