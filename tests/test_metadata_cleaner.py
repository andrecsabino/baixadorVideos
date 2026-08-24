import subprocess

import pytest

from app.core.ffmpeg_locator import ffmpeg_path
from app.core.ffmpeg_locator import is_available as ffmpeg_disponivel
from app.core.metadata_cleaner import limpar_metadados

pytestmark = pytest.mark.skipif(not ffmpeg_disponivel(), reason="ffmpeg não disponível neste ambiente")


def _criar_arquivo_com_metadados(caminho, titulo="Video de teste", autor="Autor de teste"):
    subprocess.run(
        [
            str(ffmpeg_path()),
            "-y",
            "-f", "lavfi",
            "-i", "testsrc=duration=1:size=64x64:rate=1",
            "-metadata", f"title={titulo}",
            "-metadata", f"artist={autor}",
            "-metadata", "comment=https://www.youtube.com/watch?v=abc123",
            str(caminho),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _dump_metadados(caminho):
    resultado = subprocess.run(
        [str(ffmpeg_path()), "-i", str(caminho), "-f", "ffmetadata", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return resultado.stdout.decode(errors="replace").lower()


def test_limpar_metadados_remove_titulo_autor_e_comentario(tmp_path):
    arquivo = tmp_path / "teste.mp4"
    _criar_arquivo_com_metadados(arquivo)

    antes = _dump_metadados(arquivo)
    assert "video de teste" in antes
    assert "youtube.com" in antes

    limpar_metadados(str(arquivo))

    depois = _dump_metadados(arquivo)
    assert "video de teste" not in depois
    assert "autor de teste" not in depois
    assert "youtube.com" not in depois


def test_limpar_metadados_mantem_arquivo_reproduzivel(tmp_path):
    arquivo = tmp_path / "teste.mp4"
    _criar_arquivo_com_metadados(arquivo)

    limpar_metadados(str(arquivo))

    assert arquivo.exists()
    assert arquivo.stat().st_size > 0
