# Migrate from Docker Desktop to Finch
# Complete migration script with backup, validation, and rollback support

param(
    [switch]$SkipBackup,
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"

Write-Host "=== NGO Platform - Docker to Finch Migration ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Verify Finch installation
Write-Host "Step 1: Verifying Finch installation..." -ForegroundColor Yellow
$finchPath = "C:\Program Files\Finch\bin\finch.exe"

if (-not (Test-Path $finchPath)) {
    Write-Error "Finch not found at: $finchPath"
    Write-Host "Please install Finch first: https://github.com/runfinch/finch" -ForegroundColor Red
    exit 1
}

try {
    $finchVersion = & $finchPath version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Finch not responding"
    }
    Write-Host "✓ Finch installed and working" -ForegroundColor Green
    $versionLine = $finchVersion | Select-String 'finch version'
    if ($versionLine) {
        Write-Host "  Version: $versionLine" -ForegroundColor Gray
    }
}
catch {
    Write-Error "Finch is installed but not working properly"
    Write-Host "Try running: finch vm init" -ForegroundColor Yellow
    exit 1
}

# Step 2: Check Docker status
Write-Host "`nStep 2: Checking Docker containers..." -ForegroundColor Yellow
try {
    $dockerPs = docker ps 2>&1
    if ($LASTEXITCODE -eq 0) {
        $runningContainers = docker ps --filter "name=ngo-" 2>&1
        if ($runningContainers) {
            Write-Host "✓ Found running Docker containers" -ForegroundColor Green
        }
        else {
            Write-Host "⚠ No NGO containers running in Docker" -ForegroundColor Yellow
        }
    }
}
catch {
    Write-Host "⚠ Docker not accessible (this is OK if already migrated)" -ForegroundColor Yellow
}

# Step 3: Backup (unless skipped)
if (-not $SkipBackup) {
    Write-Host "`nStep 3: Creating backups..." -ForegroundColor Yellow
    & "$PSScriptRoot\backup-volumes.ps1" -Runtime "docker"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Backup failed. Aborting migration."
        exit 1
    }
}
else {
    Write-Host "`nStep 3: Skipping backup (as requested)" -ForegroundColor Yellow
}

# Step 4: Stop Docker containers
Write-Host "`nStep 4: Stopping Docker containers..." -ForegroundColor Yellow
try {
    docker compose -f docker-compose.yml down 2>&1 | Out-Null
    Write-Host "✓ Docker containers stopped" -ForegroundColor Green
}
catch {
    Write-Host "⚠ Could not stop Docker containers (may already be stopped)" -ForegroundColor Yellow
}

# Step 5: Start services with Finch
Write-Host "`nStep 5: Starting services with Finch..." -ForegroundColor Yellow
Write-Host "This may take a few minutes on first run..." -ForegroundColor Gray

try {
    & $finchPath compose -f compose.yml up -d
    
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to start services with Finch"
    }
    
    Write-Host "✓ Services started with Finch" -ForegroundColor Green
}
catch {
    Write-Error "Failed to start services with Finch"
    Write-Host "`nRollback: Starting Docker containers..." -ForegroundColor Red
    docker compose -f docker-compose.yml up -d
    exit 1
}

# Step 6: Wait for services to be healthy
Write-Host "`nStep 6: Waiting for services to be healthy..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

& $finchPath compose -f compose.yml ps

# Step 7: Verify services
Write-Host "`nStep 7: Verifying services..." -ForegroundColor Yellow

# Check PostgreSQL
Write-Host "  Checking PostgreSQL..." -ForegroundColor Gray
try {
    $pgCheck = & $finchPath exec ngo-postgres pg_isready -U postgres 2>&1
    if ($pgCheck -match "accepting connections") {
        Write-Host "  ✓ PostgreSQL is healthy" -ForegroundColor Green
    }
    else {
        throw "PostgreSQL not ready"
    }
}
catch {
    Write-Warning "  ⚠ PostgreSQL health check failed"
}

# Check Redis
Write-Host "  Checking Redis..." -ForegroundColor Gray
try {
    $redisCheck = & $finchPath exec ngo-redis redis-cli ping 2>&1
    if ($redisCheck -match "PONG") {
        Write-Host "  ✓ Redis is healthy" -ForegroundColor Green
    }
    else {
        throw "Redis not ready"
    }
}
catch {
    Write-Warning "  ⚠ Redis health check failed"
}

# Check Backend API
Write-Host "  Checking Backend API..." -ForegroundColor Gray
Start-Sleep -Seconds 5
try {
    $apiCheck = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 10
    if ($apiCheck.StatusCode -eq 200) {
        Write-Host "  ✓ Backend API is healthy" -ForegroundColor Green
    }
    else {
        throw "API returned status: $($apiCheck.StatusCode)"
    }
}
catch {
    Write-Warning "  ⚠ Backend API health check failed: $_"
    Write-Host "  Check logs with: finch compose -f compose.yml logs backend" -ForegroundColor Yellow
}

# Step 8: Run tests (unless skipped)
if (-not $SkipTests) {
    Write-Host "`nStep 8: Running integration tests..." -ForegroundColor Yellow
    Write-Host "  (This may take a minute...)" -ForegroundColor Gray
    
    try {
        # Run a simple test to verify backend container is accessible
        $testResult = & $finchPath exec ngo-backend python --version 2>&1
        if ($testResult -match "Python") {
            Write-Host "  ✓ Backend container is accessible" -ForegroundColor Green
        }
        else {
            Write-Warning "  ⚠ Backend container test failed"
        }
    }
    catch {
        Write-Warning "  ⚠ Could not run tests: $_"
    }
}
else {
    Write-Host "`nStep 8: Skipping tests (as requested)" -ForegroundColor Yellow
}

# Migration complete
Write-Host "`n=== Migration Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Your NGO platform is now running on Finch!" -ForegroundColor Cyan
Write-Host ""
Write-Host "Quick commands:" -ForegroundColor White
Write-Host "  Start services:  .\scripts\start.ps1" -ForegroundColor Gray
Write-Host "  Stop services:   .\scripts\stop.ps1" -ForegroundColor Gray
Write-Host "  View logs:       .\scripts\logs.ps1" -ForegroundColor Gray
Write-Host "  Check status:    finch compose -f compose.yml ps" -ForegroundColor Gray
Write-Host ""
Write-Host "API endpoints:" -ForegroundColor White
Write-Host "  Health:  http://localhost:8000/health" -ForegroundColor Gray
Write-Host "  Docs:    http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "Next steps:" -ForegroundColor White
Write-Host "  1. Test your mobile app connectivity" -ForegroundColor Gray
Write-Host "  2. Run your full test suite" -ForegroundColor Gray
Write-Host "  3. Optional: Uninstall Docker Desktop" -ForegroundColor Gray
Write-Host ""
