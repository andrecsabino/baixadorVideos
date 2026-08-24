$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot

Write-Host "Criando ambiente virtual com Python 3.12..."
py -3.12 -m venv "$ProjectRoot\.venv"

Write-Host "Instalando dependencias..."
& "$ProjectRoot\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "$ProjectRoot\.venv\Scripts\pip.exe" install -r "$ProjectRoot\requirements.txt" -r "$ProjectRoot\requirements-dev.txt"

Write-Host "Ambiente pronto. Ative com: $ProjectRoot\.venv\Scripts\Activate.ps1"
