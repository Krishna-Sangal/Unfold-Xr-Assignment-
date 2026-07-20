# start.ps1 — One-command launcher (Windows PowerShell)
# Usage: .\start.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "===== UnfoldXR Field-Service Assistant =====" -ForegroundColor Cyan

# ── .env check ───────────────────────────────────────────────────────────────
$EnvFile = Join-Path $Root "backend\.env"
if (-not (Test-Path $EnvFile)) {
    Write-Host "ERROR: backend\.env not found." -ForegroundColor Red
    Write-Host "  Run: copy backend\.env.example backend\.env" -ForegroundColor Yellow
    Write-Host "  Then add your GROQ_API_KEY to the file." -ForegroundColor Yellow
    exit 1
}
if ((Get-Content $EnvFile) -match "your_groq_api_key_here") {
    Write-Host "ERROR: Replace 'your_groq_api_key_here' in backend\.env with your actual key." -ForegroundColor Red
    exit 1
}

# ── Python virtual environment ────────────────────────────────────────────────
$VenvDir  = Join-Path $Root "backend\.venv"
$PipExe   = Join-Path $VenvDir "Scripts\pip.exe"
$Uvicorn  = Join-Path $VenvDir "Scripts\uvicorn.exe"
$BackendDir = Join-Path $Root "backend"

if (-not (Test-Path $VenvDir)) {
    Write-Host "[1/4] Creating Python virtual environment..." -ForegroundColor Green
    python -m venv $VenvDir
} else {
    Write-Host "[1/4] Virtual environment already exists." -ForegroundColor Green
}

Write-Host "[2/4] Installing Python dependencies..." -ForegroundColor Green
& $PipExe install -r (Join-Path $BackendDir "requirements.txt") -q

# ── Start backend ─────────────────────────────────────────────────────────────
Write-Host "[3/4] Starting FastAPI backend (http://localhost:8000)..." -ForegroundColor Green
Start-Process -FilePath $Uvicorn `
    -ArgumentList "main:app --reload --port 8000" `
    -WorkingDirectory $BackendDir `
    -WindowStyle Normal

Start-Sleep -Seconds 2

# ── Frontend ──────────────────────────────────────────────────────────────────
$FrontendDir = Join-Path $Root "frontend"

Write-Host "[4/4] Installing frontend deps & starting Vite (http://localhost:5173)..." -ForegroundColor Green
Push-Location $FrontendDir
npm install --silent
Start-Process -FilePath "npm" -ArgumentList "run dev" -WorkingDirectory $FrontendDir -WindowStyle Normal
Pop-Location

Write-Host ""
Write-Host "Both servers are starting." -ForegroundColor Cyan
Write-Host "Open http://localhost:5173 in your browser." -ForegroundColor Cyan
Write-Host "Close the two terminal windows to stop." -ForegroundColor Yellow
Write-Host ""
