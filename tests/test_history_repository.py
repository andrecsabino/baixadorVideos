import pytest

from app.core.models import DownloadFormat, DownloadItem, DownloadRequest, DownloadStatus
from app.persistence.database import connect
from app.persistence.history_repository import HistoryRepository


@pytest.fixture
def repo(tmp_path):
    conn = connect(tmp_path / "test.db")
    return HistoryRepository(conn)


def _novo_item(url="https://youtube.com/watch?v=abc"):
    request = DownloadRequest(
        url=url, formato=DownloadFormat.MP4, qualidade="720p", pasta_destino="C:/tmp"
    )
    return DownloadItem(id="item-1", request=request)


def test_add_grava_item_e_retorna_id(repo):
    item = _novo_item()
    history_id = repo.add(item)
    assert history_id == 1

    linhas = repo.list_all()
    assert len(linhas) == 1
    assert linhas[0]["url"] == item.request.url
    assert linhas[0]["status"] == DownloadStatus.NA_FILA.value


def test_update_status_atualiza_campos(repo):
    item = _novo_item()
    history_id = repo.add(item)

    repo.update_status(
        history_id,
        DownloadStatus.CONCLUIDO,
        titulo="Meu vídeo",
        caminho_arquivo="C:/tmp/video.mp4",
    )

    linha = repo.list_all()[0]
    assert linha["status"] == DownloadStatus.CONCLUIDO.value
    assert linha["titulo"] == "Meu vídeo"
    assert linha["caminho_arquivo"] == "C:/tmp/video.mp4"
    assert linha["data_conclusao"] is not None


def test_delete_remove_item(repo):
    item = _novo_item()
    history_id = repo.add(item)
    repo.delete(history_id)
    assert repo.list_all() == []


def test_clear_remove_todos_os_itens(repo):
    repo.add(_novo_item("https://youtube.com/watch?v=1"))
    repo.add(_novo_item("https://youtube.com/watch?v=2"))
    repo.clear()
    assert repo.list_all() == []
