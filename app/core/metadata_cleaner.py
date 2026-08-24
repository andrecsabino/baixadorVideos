from __future__ import annotations

import subprocess
from pathlib import Path

from app.core.ffmpeg_locator import ffmpeg_path


def limpar_metadados(caminho_arquivo: str) -> None:
    """Remove todos os metadados (título, autor, encoder, handler_name,
    capítulos etc.) do arquivo final via remux sem reencodar (-c copy).

    É uma camada de segurança/privacidade permanente, independente do que a
    origem (YouTube) ou o próprio ffmpeg tenham gravado no container — não
    depende de sabermos hoje exatamente o que está sendo embutido.
    """
    origem = Path(caminho_arquivo)
    temporario = origem.with_name(f"{origem.stem}.limpo{origem.suffix}")

    comando = [
        str(ffmpeg_path()),
        "-y",
        "-i", str(origem),
        "-map_metadata", "-1",
        "-map_chapters", "-1",
        "-c", "copy",
        str(temporario),
    ]
    resultado = subprocess.run(
        comando,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )

    if resultado.returncode != 0 or not temporario.exists():
        temporario.unlink(missing_ok=True)
        raise RuntimeError(
            "Falha ao limpar metadados: "
            + resultado.stderr.decode(errors="replace")[-300:]
        )

    origem.unlink()
    temporario.rename(origem)
