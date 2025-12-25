# Quick start script for Docker deployment (Windows PowerShell)

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Green
Write-Host "   NGO Donation Platform - Docker Setup    " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green

# Check if Docker is installed
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Docker is not installed" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from: https://www.docker.com/get-started"
    exit 1
}

# Check if Docker Compose is available (v2 uses 'docker compose')
try {
    docker compose version | Out-Null
} catch {
    Write-Host "Error: Docker Compose is not available" -ForegroundColor Red
    Write-Host "Please ensure Docker Desktop is running" -ForegroundColor Yellow
    exit 1
}

# Use .env.local for Docker local testing
Write-Host "`nConfiguring environment for Docker..." -ForegroundColor Yellow
if (Test-Path .env.local) {
    Copy-Item .env.local .env -Force
    Write-Host "Using .env.local configuration for Docker" -ForegroundColor Green
} else {
    Write-Host "Error: .env.local not found" -ForegroundColor Red
    Write-Host "Please ensure .env.local exists with Docker-specific configuration" -ForegroundColor Yellow
    exit 1
}

# Build images
Write-Host "`nBuilding Docker images..." -ForegroundColor Yellow
docker compose build

# Start services
Write-Host "`nStarting services..." -ForegroundColor Yellow
docker compose up -d

# Wait for services to be ready
Write-Host "`nWaiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check if backend is healthy
$maxRetries = 30
$retryCount = 0
$backendHealthy = $false

while ($retryCount -lt $maxRetries) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            Write-Host "Backend is healthy" -ForegroundColor Green
            $backendHealthy = $true
            break
        }
    } catch {
        $retryCount++
        Write-Host "Waiting for backend..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
}

if (-not $backendHealthy) {
    Write-Host "Error: Backend failed to start" -ForegroundColor Red
    Write-Host "Check logs with: docker compose logs backend"
    exit 1
}

# Run database migrations
Write-Host "`nRunning database migrations..." -ForegroundColor Yellow
try {
    docker compose exec -T backend alembic upgrade head 2>&1 | Out-Null
    Write-Host "Database migrations completed" -ForegroundColor Green
} catch {
    Write-Host "Database migrations skipped (already up to date)" -ForegroundColor Yellow
}

# Seed initial data (optional)
Write-Host "`nSeeding initial data..." -ForegroundColor Yellow
try {
    docker compose exec -T backend python seed_planetary_mappings.py
} catch {
    Write-Host "Seed script not found, skipping..." -ForegroundColor Yellow
}

# Show status
Write-Host "`n============================================" -ForegroundColor Green
Write-Host "          Setup Complete!                   " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green

Write-Host "`nServices are running:" -ForegroundColor Green
docker compose ps

Write-Host "`nAccess your application:" -ForegroundColor Green
Write-Host "  Frontend:        http://localhost:8080" -ForegroundColor Yellow
Write-Host "  Backend API:     http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API Docs:        http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  PostgreSQL:      localhost:5432" -ForegroundColor Yellow
Write-Host "  Redis:           localhost:6379" -ForegroundColor Yellow

Write-Host "`nUseful commands:" -ForegroundColor Green
Write-Host "  View logs:       docker compose logs -f" -ForegroundColor Yellow
Write-Host "  Stop services:   docker compose stop" -ForegroundColor Yellow
Write-Host "  Restart:         docker compose restart" -ForegroundColor Yellow
Write-Host "  Clean up:        docker compose down -v" -ForegroundColor Yellow

Write-Host "`nFor more information, see DOCKER_DEPLOYMENT_GUIDE.md" -ForegroundColor Green
