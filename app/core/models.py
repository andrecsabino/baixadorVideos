from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class DownloadFormat(str, Enum):
    MP4 = "mp4"
    MP3 = "mp3"


class DownloadStatus(str, Enum):
    NA_FILA = "na_fila"
    BAIXANDO = "baixando"
    CONVERTENDO = "convertendo"
    CONCLUIDO = "concluido"
    ERRO = "erro"
    CANCELADO = "cancelado"


@dataclass
class DownloadRequest:
    url: str
    formato: DownloadFormat
    qualidade: str
    pasta_destino: str
    cookies_navegador: str | None = None
    limpar_metadados: bool = True


@dataclass
class ProgressInfo:
    percent: float = 0.0
    downloaded_bytes: int = 0
    total_bytes: int | None = None
    speed: float | None = None
    eta: int | None = None
    status: DownloadStatus = DownloadStatus.BAIXANDO


@dataclass
class DownloadItem:
    id: str
    request: DownloadRequest
    titulo: str = ""
    status: DownloadStatus = DownloadStatus.NA_FILA
    progress: ProgressInfo = field(default_factory=ProgressInfo)
    caminho_arquivo: str | None = None
    mensagem_erro: str | None = None
    history_id: int | None = None
