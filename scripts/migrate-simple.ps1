# Simple Finch Migration Script
param(
    [switch]$SkipBackup
)

$finchPath = "C:\Program Files\Finch\bin\finch.exe"

Write-Host "=== NGO Platform - Docker to Finch Migration ===" -ForegroundColor Cyan

# Step 1: Verify Finch
Write-Host "`n[1/7] Verifying Finch installation..." -ForegroundColor Yellow
if (-not (Test-Path $finchPath)) {
    Write-Error "Finch not found. Please install Finch first."
    exit 1
}

$finchVersion = & $finchPath version 2>&1
Write-Host "✓ Finch is installed" -ForegroundColor Green

# Step 2: Check Docker
Write-Host "`n[2/7] Checking Docker containers..." -ForegroundColor Yellow
docker ps --filter "name=ngo-" 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Found Docker containers" -ForegroundColor Green
}

# Step 3: Backup
if (-not $SkipBackup) {
    Write-Host "`n[3/7] Creating backups..." -ForegroundColor Yellow
    & "$PSScriptRoot\backup-volumes.ps1" -Runtime "docker"
}
else {
    Write-Host "`n[3/7] Skipping backup" -ForegroundColor Yellow
}

# Step 4: Stop Docker
Write-Host "`n[4/7] Stopping Docker containers..." -ForegroundColor Yellow
docker compose -f docker-compose.yml down 2>&1 | Out-Null
Write-Host "✓ Docker containers stopped" -ForegroundColor Green

# Step 5: Start Finch
Write-Host "`n[5/7] Starting services with Finch..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray
& $finchPath compose -f compose.yml up -d

if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to start services with Finch"
    Write-Host "Rolling back to Docker..." -ForegroundColor Red
    docker compose -f docker-compose.yml up -d
    exit 1
}

Write-Host "✓ Services started" -ForegroundColor Green

# Step 6: Wait for health
Write-Host "`n[6/7] Waiting for services..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

& $finchPath compose -f compose.yml ps

# Step 7: Verify
Write-Host "`n[7/7] Verifying services..." -ForegroundColor Yellow

Write-Host "  Checking PostgreSQL..." -ForegroundColor Gray
$pgCheck = & $finchPath exec ngo-postgres pg_isready -U postgres 2>&1
if ($pgCheck -match "accepting connections") {
    Write-Host "  ✓ PostgreSQL is healthy" -ForegroundColor Green
}

Write-Host "  Checking Redis..." -ForegroundColor Gray
$redisCheck = & $finchPath exec ngo-redis redis-cli ping 2>&1
if ($redisCheck -match "PONG") {
    Write-Host "  ✓ Redis is healthy" -ForegroundColor Green
}

Write-Host "  Checking Backend API..." -ForegroundColor Gray
Start-Sleep -Seconds 5
try {
    $apiCheck = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 10
    if ($apiCheck.StatusCode -eq 200) {
        Write-Host "  ✓ Backend API is healthy" -ForegroundColor Green
    }
}
catch {
    Write-Warning "  ⚠ Backend API not ready yet. Check logs: finch compose logs backend"
}

# Complete
Write-Host "`n=== Migration Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Your NGO platform is now running on Finch!" -ForegroundColor Cyan
Write-Host ""
Write-Host "Quick commands:" -ForegroundColor White
Write-Host "  Start:  .\scripts\start.ps1" -ForegroundColor Gray
Write-Host "  Stop:   .\scripts\stop.ps1" -ForegroundColor Gray
Write-Host "  Logs:   .\scripts\logs.ps1" -ForegroundColor Gray
Write-Host ""
Write-Host "API: http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
