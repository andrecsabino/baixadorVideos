from app.core.downloader import YoutubeDownloader
from app.core.models import DownloadFormat, DownloadRequest


def _downloader(pasta_destino, formato, qualidade="melhor"):
    request = DownloadRequest(
        url="https://youtube.com/watch?v=abc",
        formato=formato,
        qualidade=qualidade,
        pasta_destino=str(pasta_destino),
    )
    return YoutubeDownloader(request, on_progress=lambda d: None, on_postprocess=lambda d: None)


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
