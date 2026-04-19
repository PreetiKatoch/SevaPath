# Start NGO Platform Services
# Automatically detects and uses Docker or Finch

param(
    [switch]$Build,
    [switch]$Detached = $true,
    [string]$ComposeFile = "compose.yml"
)

Write-Host "=== NGO Platform - Starting Services ===" -ForegroundColor Cyan

# Detect container runtime
$runtime = & "$PSScriptRoot\container-runtime.ps1"
if (-not $runtime) {
    Write-Error "Failed to detect container runtime"
    exit 1
}

Write-Host "Using runtime: $runtime" -ForegroundColor Green

# Build compose command
$composeArgs = @("compose", "-f", $ComposeFile)

if ($Build) {
    Write-Host "Building images..." -ForegroundColor Yellow
    $buildArgs = $composeArgs + @("build")
    & $runtime $buildArgs
    
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Build failed"
        exit 1
    }
}

# Start services
Write-Host "Starting services..." -ForegroundColor Yellow
$upArgs = $composeArgs + @("up")
if ($Detached) {
    $upArgs += "-d"
}

& $runtime $upArgs

if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to start services"
    exit 1
}

# Wait for services to be healthy
if ($Detached) {
    Write-Host "`nWaiting for services to be healthy..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    
    # Check service status
    & $runtime $composeArgs ps
    
    Write-Host "`n✓ Services started successfully!" -ForegroundColor Green
    Write-Host "`nAPI available at: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "Health check: http://localhost:8000/health" -ForegroundColor Cyan
    Write-Host "API docs: http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host "`nTo view logs: .\scripts\logs.ps1" -ForegroundColor Gray
    Write-Host "To stop: .\scripts\stop.ps1" -ForegroundColor Gray
}
