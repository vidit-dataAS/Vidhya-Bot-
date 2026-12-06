# ===========================================================================
#  Vidhya Bot — one-click launcher
#  Starts the FastAPI backend (port 8000) and the Next.js frontend (port 3000)
#  each in its own window. First run installs dependencies automatically.
#
#  Usage:  right-click > "Run with PowerShell"   OR   ./start-all.ps1
#  If you get an execution-policy error, run this once:
#     Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
# ===========================================================================

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "==============================================" -ForegroundColor Magenta
Write-Host "  Vidhya Bot - Agentic AI Tutor launcher" -ForegroundColor Magenta
Write-Host "==============================================" -ForegroundColor Magenta

# ---------------------------------------------------------------------------
# 1. BACKEND  (FastAPI)
# ---------------------------------------------------------------------------
$backend = Join-Path $root "backend"
Write-Host "`n[1/2] Preparing backend..." -ForegroundColor Cyan

if (-not (Test-Path (Join-Path $backend ".venv"))) {
    Write-Host "  Creating Python virtual environment + installing deps (one-time)..." -ForegroundColor Yellow
    Push-Location $backend
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    Pop-Location
}
if (-not (Test-Path (Join-Path $backend ".env"))) {
    Copy-Item (Join-Path $backend ".env.example") (Join-Path $backend ".env")
}

# Free the ports if a previous run is still holding them, otherwise uvicorn fails
# to bind with "[Errno 10048] address already in use" and Next.js silently jumps
# to port 3001 (which breaks the /api/v1 proxy). We clear BOTH 8000 and 3000.
function Clear-Port([int]$port) {
    $stale = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($stale) {
        Write-Host "  Port $port is busy; stopping the old process..." -ForegroundColor Yellow
        $stale | Select-Object -ExpandProperty OwningProcess -Unique |
            ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
        Start-Sleep -Seconds 1
    }
}
Clear-Port 8000
Clear-Port 3000

Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Set-Location '$backend'; " +
    "Write-Host 'BACKEND -> http://localhost:8000/docs' -ForegroundColor Green; " +
    ".\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"
)
Write-Host "  Backend starting at http://localhost:8000  (API docs: /docs)" -ForegroundColor Green

# ---------------------------------------------------------------------------
# 2. FRONTEND  (Next.js)
# ---------------------------------------------------------------------------
$frontend = Join-Path $root "frontend"
Write-Host "`n[2/2] Preparing frontend..." -ForegroundColor Cyan

if (-not (Test-Path (Join-Path $frontend "node_modules"))) {
    Write-Host "  Installing npm packages (one-time, ~2 min)..." -ForegroundColor Yellow
    Push-Location $frontend
    npm install
    Pop-Location
}
if (-not (Test-Path (Join-Path $frontend ".env.local"))) {
    Copy-Item (Join-Path $frontend ".env.local.example") (Join-Path $frontend ".env.local")
}

Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Set-Location '$frontend'; " +
    "Write-Host 'FRONTEND -> http://localhost:3000' -ForegroundColor Green; " +
    "npm run dev"
)
Write-Host "  Frontend starting at http://localhost:3000" -ForegroundColor Green

# ---------------------------------------------------------------------------
# The backend's first boot loads PyTorch + the embedding model and can take
# ~90s. Opening the browser too early makes the app look broken (chat fails
# while the API is still starting), so we poll /health until it is actually
# ready before launching the browser.
Write-Host "`nWaiting for the backend to finish loading models (first run ~90s)..." -ForegroundColor Cyan
$deadline = (Get-Date).AddSeconds(180)
$ready = $false
while ((Get-Date) -lt $deadline) {
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/health" -UseBasicParsing -TimeoutSec 3
        if ($r.StatusCode -eq 200) { $ready = $true; break }
    } catch { }
    Write-Host "  ...still starting" -ForegroundColor DarkGray
    Start-Sleep -Seconds 3
}
if ($ready) {
    Write-Host "  Backend is up." -ForegroundColor Green
} else {
    Write-Host "  Backend did not respond within 3 min; opening anyway (check the backend window)." -ForegroundColor Yellow
}
Start-Process "http://localhost:3000"

Write-Host "`n==============================================" -ForegroundColor Magenta
Write-Host "  Vidhya Bot is running!" -ForegroundColor Green
Write-Host "   App:      http://localhost:3000" -ForegroundColor White
Write-Host "   API docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "  Close the two PowerShell windows to stop." -ForegroundColor White
Write-Host "==============================================" -ForegroundColor Magenta
