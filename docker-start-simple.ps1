# Simple Docker start script for Windows PowerShell

Write-Host "============================================" -ForegroundColor Green
Write-Host "   NGO Donation Platform - Docker Setup    " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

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

# Check if docker-compose exists
Write-Host "Checking docker-compose..." -ForegroundColor Yellow
if (Get-Command docker-compose -ErrorAction SilentlyContinue) {
    Write-Host "docker-compose found" -ForegroundColor Green
} else {
    Write-Host "Error: docker-compose not found" -ForegroundColor Red
    exit 1
}

# Build and start services
Write-Host ""
Write-Host "Building Docker images..." -ForegroundColor Yellow
docker-compose build

Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
docker-compose up -d

Write-Host ""
Write-Host "Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

# Show status
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "          Services Status                   " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
docker-compose ps

Write-Host ""
Write-Host "Access your application:" -ForegroundColor Green
Write-Host "  Frontend:    http://localhost" -ForegroundColor Cyan
Write-Host "  Backend:     http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs:    http://localhost:8000/docs" -ForegroundColor Cyan

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Green
Write-Host "  View logs:   docker-compose logs -f" -ForegroundColor Cyan
Write-Host "  Stop:        docker-compose stop" -ForegroundColor Cyan
Write-Host "  Restart:     docker-compose restart" -ForegroundColor Cyan
Write-Host "  Clean up:    docker-compose down -v" -ForegroundColor Cyan
Write-Host ""
