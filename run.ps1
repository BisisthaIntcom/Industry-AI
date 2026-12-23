# GCP25 — Gen AI ROI Stories Dashboard
# Run this script from the gcp25 folder

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

if (-Not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& .\venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt -q

Write-Host "Launching GCP25 dashboard on http://localhost:8529" -ForegroundColor Green
streamlit run app.py --server.port 8529
