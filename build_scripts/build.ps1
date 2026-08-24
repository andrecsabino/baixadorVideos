param(
    [string]$DistPath = "C:\Build\baixador-youtube\dist",
    [string]$WorkPath = "C:\Build\baixador-youtube\build"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot

Write-Host "Ativando ambiente virtual..."
& "$ProjectRoot\.venv\Scripts\Activate.ps1"

Write-Host "Instalando dependencias..."
pip install -r "$ProjectRoot\requirements.txt" -r "$ProjectRoot\requirements-dev.txt"

if (-not (Test-Path "$ProjectRoot\resources\ffmpeg\ffmpeg.exe")) {
    throw "ffmpeg.exe nao encontrado em resources\ffmpeg\. Baixe antes de continuar (ver README.md)."
}
if (-not (Test-Path "$ProjectRoot\resources\deno\deno.exe")) {
    throw "deno.exe nao encontrado em resources\deno\. Baixe antes de continuar (ver README.md)."
}
if (-not (Test-Path "$ProjectRoot\resources\bgutil-pot\bgutil-pot.exe")) {
    throw "bgutil-pot.exe nao encontrado em resources\bgutil-pot\. Baixe antes de continuar (ver README.md)."
}

Write-Host "Gerando executavel com PyInstaller (fora do OneDrive: $DistPath)..."
pyinstaller "$ProjectRoot\build_scripts\baixador_youtube.spec" --noconfirm --distpath $DistPath --workpath $WorkPath

$exePath = Join-Path $DistPath "BaixadorYoutube\BaixadorYoutube.exe"
if (Test-Path $exePath) {
    Write-Host "Build concluido: $exePath"
} else {
    throw "Build falhou: executavel nao encontrado em $exePath"
}
