from app.core.errors import DownloadCancelledError, FfmpegNotFoundError, translate_error
from app.core.models import DownloadStatus


def test_translate_error_video_privado():
    resultado = translate_error(Exception("ERROR: Private video. Sign in if you've been granted access"))
    assert resultado.status == DownloadStatus.ERRO
    assert "privado" in resultado.mensagem.lower()


def test_translate_error_geo_bloqueio():
    resultado = translate_error(Exception("The uploader has not made this video available in your country"))
    assert resultado.status == DownloadStatus.ERRO
    assert "regi" in resultado.mensagem.lower()


def test_translate_error_cancelado():
    resultado = translate_error(DownloadCancelledError())
    assert resultado.status == DownloadStatus.CANCELADO


def test_translate_error_ffmpeg_ausente():
    resultado = translate_error(FfmpegNotFoundError())
    assert resultado.status == DownloadStatus.ERRO
    assert "ffmpeg" in resultado.mensagem.lower()


def test_translate_error_desconhecido_usa_mensagem_generica():
    resultado = translate_error(Exception("algo muito inesperado aconteceu"))
    assert resultado.status == DownloadStatus.ERRO
    assert "algo muito inesperado aconteceu" in resultado.mensagem
