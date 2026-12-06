# Starts the Vidhya Bot frontend (Next.js, port 3000). Run from the project root.
Set-Location "$PSScriptRoot\frontend"
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing dependencies..." -ForegroundColor Cyan
    npm install
}
if (-not (Test-Path ".env.local")) { Copy-Item ".env.local.example" ".env.local" }
# Free port 3000 so Next.js doesn't silently fall back to 3001 (which breaks the proxy).
$stale = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue
if ($stale) {
    Write-Host "Port 3000 busy; stopping the old process..." -ForegroundColor Yellow
    $stale | Select-Object -ExpandProperty OwningProcess -Unique |
        ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Seconds 1
}
Write-Host "Starting Next.js on http://localhost:3000" -ForegroundColor Green
npm run dev
