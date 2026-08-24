from app.core.downloader import VideoDownloader
from app.core.models import DownloadFormat, DownloadRequest


def _downloader(pasta_destino, formato, qualidade="melhor", url="https://youtube.com/watch?v=abc"):
    request = DownloadRequest(
        url=url,
        formato=formato,
        qualidade=qualidade,
        pasta_destino=str(pasta_destino),
    )
    return VideoDownloader(request, on_progress=lambda d: None, on_postprocess=lambda d: None)


def test_build_options_mp4_define_format_e_merge(tmp_path):
    downloader = _downloader(tmp_path, DownloadFormat.MP4, "720p")
    opts = downloader._build_options()
    assert "720" in opts["format"]
    assert opts["merge_output_format"] == "mp4"
    assert "postprocessors" not in opts


def test_build_options_mp3_define_postprocessor(tmp_path):
    downloader = _downloader(tmp_path, DownloadFormat.MP3)
    opts = downloader._build_options()
    assert opts["format"] == "bestaudio/best"
    assert opts["postprocessors"][0]["key"] == "FFmpegExtractAudio"
    assert opts["postprocessors"][0]["preferredcodec"] == "mp3"


def test_build_options_funciona_com_sites_alem_do_youtube(tmp_path):
    """Instagram/TikTok/etc. são detectados automaticamente pela URL — o
    downloader não precisa saber qual site é, só monta as opções do yt-dlp."""
    downloader = _downloader(
        tmp_path, DownloadFormat.MP4, "1080p", url="https://www.tiktok.com/@user/video/123"
    )
    opts = downloader._build_options()
    assert opts["merge_output_format"] == "mp4"


def test_todas_as_faixas_de_qualidade_tem_fallback_sem_filtro():
    """Sites como Instagram/TikTok muitas vezes só têm uma faixa de qualidade
    única — sem um '/best' final sem filtro de altura/extensão, pedir
    '1080p' num vídeo que só existe em outra resolução faria o yt-dlp
    recusar o download em vez de baixar o que está disponível."""
    from app.core.downloader import _QUALIDADE_PARA_FORMATO

    for qualidade, formato in _QUALIDADE_PARA_FORMATO.items():
        alternativas = formato.split("/")
        assert alternativas[-1] == "best", (
            f"qualidade '{qualidade}' não termina em fallback '/best' sem filtro: {formato}"
        )
