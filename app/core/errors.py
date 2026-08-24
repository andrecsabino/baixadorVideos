from __future__ import annotations

from dataclasses import dataclass

from app.core.models import DownloadStatus


class DownloadCancelledError(Exception):
    """Levantada dentro do progress_hook para abortar um download em andamento."""


class FfmpegNotFoundError(Exception):
    """ffmpeg.exe não foi localizado."""


@dataclass
class ErrorTranslation:
    status: DownloadStatus
    mensagem: str


_ERROR_PATTERNS: list[tuple[str, str]] = [
    ("private video", "Este vídeo é privado e não pode ser baixado."),
    ("video unavailable", "Vídeo indisponível ou removido."),
    ("sign in to confirm your age", "Vídeo com restrição de idade — login não é suportado nesta versão do app."),
    ("available in your country", "Vídeo bloqueado na sua região (geo-bloqueio)."),
    ("unable to download webpage", "Sem conexão com a internet ou o YouTube está inacessível."),
    ("network is unreachable", "Sem conexão com a internet."),
    ("name or service not known", "Sem conexão com a internet."),
    ("temporary failure in name resolution", "Sem conexão com a internet."),
]


def translate_error(exc: Exception) -> ErrorTranslation:
    if isinstance(exc, DownloadCancelledError):
        return ErrorTranslation(DownloadStatus.CANCELADO, "Download cancelado pelo usuário.")
    if isinstance(exc, FfmpegNotFoundError):
        return ErrorTranslation(DownloadStatus.ERRO, "ffmpeg não encontrado — não é possível extrair áudio.")

    texto = str(exc).lower()
    for padrao, mensagem in _ERROR_PATTERNS:
        if padrao in texto:
            return ErrorTranslation(DownloadStatus.ERRO, mensagem)

    return ErrorTranslation(DownloadStatus.ERRO, f"Erro ao baixar: {exc}")
