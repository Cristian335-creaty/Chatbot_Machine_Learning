$ErrorActionPreference = "Stop"

Set-Location "$PSScriptRoot\backend"

if (-not (Test-Path ".venv\Scripts\Activate.ps1")) {
    Write-Host "No encontré el entorno virtual. Ejecuta primero .\setup_windows.ps1" -ForegroundColor Yellow
    exit 1
}

. .\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
