from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from app.core.models import DownloadItem, DownloadStatus


class HistoryRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, item: DownloadItem) -> int:
        cursor = self._conn.execute(
            """
            INSERT INTO downloads (
                video_id, url, titulo, formato, qualidade, status, data_criacao
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                None,
                item.request.url,
                item.titulo,
                item.request.formato.value,
                item.request.qualidade,
                item.status.value,
                _now_iso(),
            ),
        )
        self._conn.commit()
        return cursor.lastrowid

    def update_status(
        self,
        history_id: int,
        status: DownloadStatus,
        *,
        titulo: str | None = None,
        caminho_arquivo: str | None = None,
        tamanho_bytes: int | None = None,
        duracao_segundos: int | None = None,
        mensagem_erro: str | None = None,
    ) -> None:
        campos = ["status = ?"]
        valores: list = [status.value]

        if titulo is not None:
            campos.append("titulo = ?")
            valores.append(titulo)
        if caminho_arquivo is not None:
            campos.append("caminho_arquivo = ?")
            valores.append(caminho_arquivo)
        if tamanho_bytes is not None:
            campos.append("tamanho_bytes = ?")
            valores.append(tamanho_bytes)
        if duracao_segundos is not None:
            campos.append("duracao_segundos = ?")
            valores.append(duracao_segundos)
        if mensagem_erro is not None:
            campos.append("mensagem_erro = ?")
            valores.append(mensagem_erro)
        if status in (DownloadStatus.CONCLUIDO, DownloadStatus.ERRO, DownloadStatus.CANCELADO):
            campos.append("data_conclusao = ?")
            valores.append(_now_iso())

        valores.append(history_id)
        self._conn.execute(f"UPDATE downloads SET {', '.join(campos)} WHERE id = ?", valores)
        self._conn.commit()

    def list_all(self) -> list[sqlite3.Row]:
        return self._conn.execute(
            "SELECT * FROM downloads ORDER BY data_criacao DESC"
        ).fetchall()

    def delete(self, history_id: int) -> None:
        self._conn.execute("DELETE FROM downloads WHERE id = ?", (history_id,))
        self._conn.commit()

    def clear(self) -> None:
        self._conn.execute("DELETE FROM downloads")
        self._conn.commit()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
