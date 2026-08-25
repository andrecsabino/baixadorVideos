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


def test_qualidades_dinamicas_tem_fallback_sem_filtro():
    """Sites como Instagram/TikTok muitas vezes só têm uma faixa de qualidade
    única — sem um '/best' final sem filtro de altura/extensão, pedir uma
    altura que o vídeo não tem faria o yt-dlp recusar o download em vez de
    baixar o que está disponível. Testa alturas arbitrárias, não só as 4
    antigas fixas, já que agora a lista vem do vídeo real."""
    from app.core.downloader import _resolver_formato

    for qualidade in ("melhor", "4320p (8K)", "2160p (4K)", "1440p (2K)", "1080p", "720p", "480p", "360p", "144p"):
        formato = _resolver_formato(qualidade)
        alternativas = formato.split("/")
        assert alternativas[-1] == "best", (
            f"qualidade '{qualidade}' não termina em fallback '/best' sem filtro: {formato}"
        )


def test_resolver_formato_extrai_altura_do_rotulo_com_sufixo():
    from app.core.downloader import _resolver_formato

    # regressão: extrair TODOS os dígitos da string (em vez de só os do
    # início) pegaria o "4" de "(4K)" junto e produziria "height<=21604]"
    assert "height<=2160]" in _resolver_formato("2160p (4K)")
    assert "height<=21604]" not in _resolver_formato("2160p (4K)")
    assert "height<=720]" in _resolver_formato("720p")
    assert _resolver_formato("melhor") == _resolver_formato("")


def test_rotular_altura_marca_resolucoes_conhecidas():
    from app.core.downloader import rotular_altura

    assert rotular_altura(2160) == "2160p (4K)"
    assert rotular_altura(1440) == "1440p (2K)"
    assert rotular_altura(4320) == "4320p (8K)"
    assert rotular_altura(1080) == "1080p"
    assert rotular_altura(360) == "360p"
