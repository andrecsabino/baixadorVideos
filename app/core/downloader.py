from __future__ import annotations

import re
import threading
from pathlib import Path
from typing import Callable

import yt_dlp

from app.core.deno_locator import deno_path
from app.core.deno_locator import is_available as deno_disponivel
from app.core.errors import DownloadCancelledError
from app.core.ffmpeg_locator import ffmpeg_path
from app.core.metadata_cleaner import limpar_metadados
from app.core.models import DownloadFormat, DownloadRequest

ProgressCallback = Callable[[dict], None]

_FORMATO_MELHOR = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"


def _resolver_formato(qualidade: str) -> str:
    """Traduz uma qualidade (ex.: '2160p', '2160p (4K)', 'melhor') numa
    string de seleção de formato do yt-dlp. Aceita qualquer altura, não só
    um conjunto fixo — a lista de qualidades no combo da UI é montada
    dinamicamente a partir do que o vídeo realmente oferece (ver
    `listar_resolucoes`).

    Sempre termina num '/best' sem filtro, porque sites como Instagram/TikTok
    costumam servir só uma faixa única de qualidade (sem os vários tamanhos
    que o YouTube oferece): sem esse fallback final, pedir uma altura que o
    vídeo não tem faria o download falhar em vez de baixar o disponível.
    """
    # Só os dígitos do início (ex.: "2160" em "2160p (4K)") — pegar todos os
    # dígitos da string incluiria o "4" de "(4K)" e produziria "21604".
    match = re.match(r"(\d+)", qualidade)
    altura = match.group(1) if match else ""
    if not qualidade or qualidade == "melhor" or not altura:
        return _FORMATO_MELHOR
    return (
        f"bestvideo[height<={altura}][ext=mp4]+bestaudio[ext=m4a]"
        f"/best[height<={altura}][ext=mp4]/best[height<={altura}]/best"
    )


_ROTULOS_ESPECIAIS = {4320: "8K", 2160: "4K", 1440: "2K"}


def rotular_altura(altura: int) -> str:
    extra = _ROTULOS_ESPECIAIS.get(altura)
    return f"{altura}p ({extra})" if extra else f"{altura}p"


def _montar_opcoes_base(cookies_navegador: str | None) -> dict:
    opts: dict = {"ffmpeg_location": str(ffmpeg_path())}
    if deno_disponivel():
        opts["js_runtimes"] = {"deno": {"path": str(deno_path())}}
    if cookies_navegador:
        opts["cookiesfrombrowser"] = (cookies_navegador,)
    return opts


def listar_resolucoes(url: str, cookies_navegador: str | None = None) -> list[int]:
    """Consulta o vídeo (sem baixar) e retorna as alturas (px) de vídeo
    distintas realmente disponíveis, da maior pra menor. Ex.: [2160, 1080,
    720, 480]. Usada pela UI para montar a lista de qualidades de cada
    vídeo em vez de uma lista fixa — é o único jeito de saber se um vídeo
    específico está disponível em 4K, por exemplo."""
    opts = {
        **_montar_opcoes_base(cookies_navegador),
        "quiet": True,
        "skip_download": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

    alturas = {
        int(f["height"])
        for f in (info.get("formats") or [])
        if f.get("height") and f.get("vcodec") not in (None, "none")
    }
    return sorted(alturas, reverse=True)


class VideoDownloader:
    """Wrapper fino sobre yt-dlp: monta opções, expõe progresso e permite
    cancelamento. Funciona com qualquer site suportado pelo yt-dlp (YouTube,
    Instagram, TikTok etc.) — o site é detectado automaticamente pela URL.

    As faixas de qualidade abaixo terminam sempre num '/best' sem filtro,
    porque sites como Instagram/TikTok costumam servir só uma faixa única de
    qualidade (sem os vários tamanhos que o YouTube oferece): sem esse
    fallback final, pedir "1080p" num vídeo que só existe em 720p faria o
    download falhar em vez de baixar o que está disponível.
    """

    def __init__(
        self,
        request: DownloadRequest,
        on_progress: ProgressCallback,
        on_postprocess: ProgressCallback,
    ):
        self._request = request
        self._on_progress = on_progress
        self._on_postprocess = on_postprocess
        self._cancel_event = threading.Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    def extract_title(self) -> str:
        opts = {
            **self._base_options(),
            "quiet": True,
            "skip_download": True,
            "noplaylist": True,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(self._request.url, download=False)
            return info.get("title", self._request.url)

    def download(self) -> tuple[str, dict]:
        ydl_opts = self._build_options()
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(self._request.url, download=True)
            caminho = self._resolve_output_path(ydl, info)

        if self._request.limpar_metadados:
            try:
                limpar_metadados(caminho)
            except Exception:
                pass  # download já concluiu com sucesso; limpeza é um extra de segurança

        return caminho, info

    def _base_options(self) -> dict:
        return _montar_opcoes_base(self._request.cookies_navegador)

    def _build_options(self) -> dict:
        pasta = Path(self._request.pasta_destino)
        pasta.mkdir(parents=True, exist_ok=True)
        saida = str(pasta / "%(title)s.%(ext)s")

        opts: dict = {
            **self._base_options(),
            "outtmpl": saida,
            "progress_hooks": [self._progress_hook],
            "postprocessor_hooks": [self._postprocessor_hook],
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
        }

        if self._request.formato == DownloadFormat.MP3:
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ]
        else:
            opts["format"] = _resolver_formato(self._request.qualidade)
            opts["merge_output_format"] = "mp4"

        return opts

    def _progress_hook(self, d: dict) -> None:
        if self._cancel_event.is_set():
            raise DownloadCancelledError()
        self._on_progress(d)

    def _postprocessor_hook(self, d: dict) -> None:
        if self._cancel_event.is_set():
            raise DownloadCancelledError()
        self._on_postprocess(d)

    @staticmethod
    def _resolve_output_path(ydl: "yt_dlp.YoutubeDL", info: dict) -> str:
        if info.get("requested_downloads"):
            return info["requested_downloads"][0]["filepath"]
        return ydl.prepare_filename(info)
