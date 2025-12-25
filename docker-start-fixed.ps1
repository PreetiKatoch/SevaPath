# Docker start script with proper configuration

Write-Host "============================================" -ForegroundColor Green
Write-Host "   NGO Donation Platform - Docker Setup    " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

# Stop native server if running
Write-Host "Checking for running native server..." -ForegroundColor Yellow
if (Test-Path "server_job_id.txt") {
    Write-Host "Stopping native server..." -ForegroundColor Yellow
    .\stop_server.ps1
    Start-Sleep -Seconds 2
}

# Check if Docker is running
Write-Host "Checking Docker..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "Docker is running" -ForegroundColor Green
} catch {
    Write-Host "Error: Docker is not running" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again" -ForegroundColor Yellow
    exit 1
}

# Use .env.local for Docker
Write-Host "Using Docker-specific environment configuration..." -ForegroundColor Yellow
if (Test-Path ".env.local") {
    Copy-Item .env.local .env -Force
    Write-Host ".env configured for Docker" -ForegroundColor Green
} else {
    Write-Host "Error: .env.local not found" -ForegroundColor Red
    exit 1
}

# Clean up any existing containers
Write-Host ""
Write-Host "Cleaning up existing containers..." -ForegroundColor Yellow
docker-compose down 2>$null

# Build images
Write-Host ""
Write-Host "Building Docker images (this may take a few minutes)..." -ForegroundColor Yellow
docker-compose build

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Docker build failed" -ForegroundColor Red
    exit 1
}

# Start services
Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
docker-compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Failed to start services" -ForegroundColor Red
    Write-Host "Check logs with: docker-compose logs" -ForegroundColor Yellow
    exit 1
}

# Wait for services
Write-Host ""
Write-Host "Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

# Check backend health
Write-Host "Checking backend health..." -ForegroundColor Yellow
$maxRetries = 30
$retryCount = 0
$backendHealthy = $false

while ($retryCount -lt $maxRetries) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Host "Backend is healthy!" -ForegroundColor Green
            $backendHealthy = $true
            break
        }
    } catch {
        $retryCount++
        if ($retryCount % 5 -eq 0) {
            Write-Host "Still waiting... ($retryCount/$maxRetries)" -ForegroundColor Yellow
        }
        Start-Sleep -Seconds 2
    }
}

if (-not $backendHealthy) {
    Write-Host ""
    Write-Host "Warning: Backend health check failed" -ForegroundColor Yellow
    Write-Host "The backend may still be starting up. Check logs:" -ForegroundColor Yellow
    Write-Host "  docker-compose logs backend" -ForegroundColor Cyan
    Write-Host ""
}

# Run migrations
Write-Host ""
Write-Host "Running database migrations..." -ForegroundColor Yellow
docker-compose exec -T backend alembic upgrade head

# Show status
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "          Docker Setup Complete!            " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green

Write-Host ""
Write-Host "Services Status:" -ForegroundColor Green
docker-compose ps

Write-Host ""
Write-Host "Access your application:" -ForegroundColor Green
Write-Host "  Frontend:    http://localhost:8080" -ForegroundColor Cyan
Write-Host "  Backend:     http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs:    http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Health:      http://localhost:8000/health" -ForegroundColor Cyan

Write-Host ""
Write-Host "Database Access:" -ForegroundColor Green
Write-Host "  PostgreSQL:  localhost:5432" -ForegroundColor Cyan
Write-Host "  Username:    postgres" -ForegroundColor Cyan
Write-Host "  Password:    postgres" -ForegroundColor Cyan
Write-Host "  Database:    ngo_donation" -ForegroundColor Cyan

Write-Host ""
Write-Host "Useful Commands:" -ForegroundColor Green
Write-Host "  View logs:       docker-compose logs -f" -ForegroundColor Cyan
Write-Host "  View backend:    docker-compose logs -f backend" -ForegroundColor Cyan
Write-Host "  Stop services:   docker-compose stop" -ForegroundColor Cyan
Write-Host "  Restart:         docker-compose restart" -ForegroundColor Cyan
Write-Host "  Clean up:        docker-compose down -v" -ForegroundColor Cyan

Write-Host ""
Write-Host "Note: Port 8080 is used instead of 80 to avoid Windows restrictions" -ForegroundColor Yellow
Write-Host ""
