$ErrorActionPreference = "Stop"

Write-Host "Preparando entorno del backend..." -ForegroundColor Green
Set-Location "$PSScriptRoot\backend"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
}

Write-Host ""
Write-Host "Listo. Ahora ejecuta:" -ForegroundColor Cyan
Write-Host "  .\run_backend_windows.ps1"
Write-Host "y en otra terminal:"
Write-Host "  .\run_frontend_windows.ps1"
