# -*- mode: python ; coding: utf-8 -*-
import glob
from pathlib import Path

PROJECT_ROOT = Path(SPECPATH).resolve().parent
ICON_PATH = PROJECT_ROOT / "resources" / "icon.ico"

# Plugin do provedor de PO Token: arquivos .py puros, copiados como dados
# (não compilados no PYZ) para que app/core/pot_provider.py possa apontar
# sys.path para essa pasta em runtime e o yt-dlp descubra o plugin sozinho.
_PLUGIN_ROOT = PROJECT_ROOT / "resources" / "bgutil-pot" / "plugin"
_PLUGIN_DATAS = [
    (arquivo, str(Path("bgutil-pot", "plugin", Path(arquivo).relative_to(_PLUGIN_ROOT).parent)))
    for arquivo in glob.glob(str(_PLUGIN_ROOT / "**" / "*.py"), recursive=True)
]

a = Analysis(
    [str(PROJECT_ROOT / "main.py")],
    pathex=[str(PROJECT_ROOT)],
    binaries=[
        (str(PROJECT_ROOT / "resources" / "ffmpeg" / "ffmpeg.exe"), "ffmpeg"),
        (str(PROJECT_ROOT / "resources" / "deno" / "deno.exe"), "deno"),
        (str(PROJECT_ROOT / "resources" / "bgutil-pot" / "bgutil-pot.exe"), "bgutil-pot"),
    ],
    datas=_PLUGIN_DATAS,
    hiddenimports=[],
    excludes=[
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtQml",
        "PySide6.Qt3DCore",
        "PySide6.QtNetwork",
        "PySide6.QtMultimedia",
    ],
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BaixadorYoutube",
    icon=str(ICON_PATH) if ICON_PATH.exists() else None,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name="BaixadorYoutube",
)
