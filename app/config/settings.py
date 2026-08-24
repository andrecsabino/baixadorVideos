from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSettings

from app.config.paths import default_download_dir

_ORG = "Hostweb"
_APP = "BaixadorYoutube"


@dataclass
class AppSettings:
    pasta_destino: str
    max_downloads_simultaneos: int
    formato_padrao: str
    qualidade_padrao: str
    cookies_navegador: str
    limpar_metadados: bool

    @classmethod
    def load(cls) -> "AppSettings":
        s = QSettings(_ORG, _APP)
        return cls(
            pasta_destino=s.value("pasta_destino", str(default_download_dir()), type=str),
            max_downloads_simultaneos=int(s.value("max_downloads_simultaneos", 2, type=int)),
            formato_padrao=s.value("formato_padrao", "mp4", type=str),
            qualidade_padrao=s.value("qualidade_padrao", "melhor", type=str),
            cookies_navegador=s.value("cookies_navegador", "", type=str),
            limpar_metadados=bool(s.value("limpar_metadados", True, type=bool)),
        )

    def save(self) -> None:
        s = QSettings(_ORG, _APP)
        s.setValue("pasta_destino", self.pasta_destino)
        s.setValue("max_downloads_simultaneos", self.max_downloads_simultaneos)
        s.setValue("formato_padrao", self.formato_padrao)
        s.setValue("qualidade_padrao", self.qualidade_padrao)
        s.setValue("cookies_navegador", self.cookies_navegador)
        s.setValue("limpar_metadados", self.limpar_metadados)
        s.sync()
