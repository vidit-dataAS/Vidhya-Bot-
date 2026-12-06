# Starts the Vidhya Bot backend (FastAPI, port 8000). Run from the project root.
Set-Location "$PSScriptRoot\backend"
if (-not (Test-Path ".venv")) {
    Write-Host "Creating venv + installing dependencies..." -ForegroundColor Cyan
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
# Free port 8000 if an old backend is still holding it (avoids "address already in use").
$stale = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($stale) {
    Write-Host "Port 8000 busy; stopping the old process..." -ForegroundColor Yellow
    $stale | Select-Object -ExpandProperty OwningProcess -Unique |
        ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Seconds 1
}
Write-Host "Starting FastAPI on http://localhost:8000  (API docs: /docs)" -ForegroundColor Green
Write-Host "First run loads the embedding model (~90s) before it answers." -ForegroundColor DarkGray
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
