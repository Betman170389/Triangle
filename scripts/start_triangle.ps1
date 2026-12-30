# Unified Triangle startup script for Windows 11 (PowerShell).
# NOTE: Authored on Linux CI/VM; native Windows 11 execution must be verified on a Windows host.
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$VenvPy = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$ApiHost = if ($env:TRIANGLE_API_HOST) { $env:TRIANGLE_API_HOST } else { "127.0.0.1" }
$ApiPort = if ($env:TRIANGLE_API_PORT) { [int]$env:TRIANGLE_API_PORT } else { 8899 }
$WebPort = if ($env:TRIANGLE_WEB_PORT) { [int]$env:TRIANGLE_WEB_PORT } else { 5173 }

if (-not (Test-Path $VenvPy)) {
    Write-Host "Creating virtual environment at $RepoRoot\.venv ..."
    python -m venv (Join-Path $RepoRoot ".venv")
    & $VenvPy -m pip install --upgrade pip
    & $VenvPy -m pip install -r (Join-Path $RepoRoot "agent\requirements.txt")
}

$inUse = Get-NetTCPConnection -LocalPort $ApiPort -State Listen -ErrorAction SilentlyContinue
if ($inUse) {
    Write-Error "Port $ApiPort is already in use by PID $($inUse.OwningProcess). Stop it or set TRIANGLE_API_PORT."
    exit 1
}

Write-Host "Starting Triangle API server on http://${ApiHost}:${ApiPort} ..."
$env:PYTHONPATH = Join-Path $RepoRoot "agent"
$apiProc = Start-Process -FilePath $VenvPy `
    -ArgumentList "-m", "uvicorn", "api_server:app", "--host", $ApiHost, "--port", "$ApiPort" `
    -WorkingDirectory (Join-Path $RepoRoot "agent") `
    -PassThru -NoNewWindow

try {
    Write-Host "Starting Triangle frontend on http://127.0.0.1:${WebPort} ..."
    $FrontendDir = Join-Path $RepoRoot "frontend"
    Push-Location $FrontendDir
    if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
        Write-Host "Installing frontend dependencies (npm ci) ..."
        npm ci
    }
    npm run dev -- --host 127.0.0.1 --port "$WebPort"
} finally {
    Pop-Location
    if ($apiProc -and -not $apiProc.HasExited) {
        Stop-Process -Id $apiProc.Id -Force -ErrorAction SilentlyContinue
    }
}
