import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QComboBox

from app.core.models import DownloadFormat


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_currentdata_precisa_ser_normalizado_para_enum(qapp):
    """PySide6 desmarshala o QVariant de volta para 'str' puro (perde a
    subclasse Enum) ao guardar um DownloadFormat como userData de um
    QComboBox. DownloadRequest.formato deve sempre ser um DownloadFormat de
    verdade (history_repository.py chama .value nele), então o código que lê
    currentData() precisa re-envolver o valor com DownloadFormat(...)."""
    combo = QComboBox()
    combo.addItem("Vídeo (MP4)", DownloadFormat.MP4)
    combo.setCurrentIndex(0)

    valor_bruto = combo.currentData()
    assert not hasattr(valor_bruto, "value") or DownloadFormat(valor_bruto) == DownloadFormat.MP4

    formato_normalizado = DownloadFormat(valor_bruto)
    assert formato_normalizado == DownloadFormat.MP4
    assert formato_normalizado.value == "mp4"
