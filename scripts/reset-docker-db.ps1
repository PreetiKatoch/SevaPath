# Reset Docker database - USE WITH CAUTION
# This script completely resets the database and re-runs migrations

Write-Host "╔════════════════════════════════════════════╗" -ForegroundColor Red
Write-Host "║   WARNING: Database Reset Script          ║" -ForegroundColor Red
Write-Host "║   This will DELETE ALL DATA!               ║" -ForegroundColor Red
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Red
Write-Host ""

# Confirm action
$confirm = Read-Host "Are you sure you want to reset the database? (type 'yes' to confirm)"
if ($confirm -ne "yes") {
    Write-Host "Aborted." -ForegroundColor Yellow
    exit 0
}

Write-Host "`nStep 1: Stopping containers..." -ForegroundColor Yellow
docker-compose stop backend

Write-Host "`nStep 2: Dropping database..." -ForegroundColor Yellow
docker-compose exec postgres psql -U postgres -c "DROP DATABASE IF EXISTS ngo_donation;"

Write-Host "`nStep 3: Creating fresh database..." -ForegroundColor Yellow
docker-compose exec postgres psql -U postgres -c "CREATE DATABASE ngo_donation;"

Write-Host "`nStep 4: Running init script..." -ForegroundColor Yellow
docker-compose exec postgres psql -U postgres -d ngo_donation -f /docker-entrypoint-initdb.d/init-db.sql

Write-Host "`nStep 5: Starting backend..." -ForegroundColor Yellow
docker-compose start backend

Write-Host "`nStep 6: Waiting for backend to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host "`nStep 7: Running migrations..." -ForegroundColor Yellow
docker-compose exec backend alembic upgrade head

Write-Host "`n╔════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║   Database Reset Complete! ✓               ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Green

Write-Host "`nNext steps:" -ForegroundColor Green
Write-Host "  1. Seed test data: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python populate_test_ngos.py" -ForegroundColor Yellow
Write-Host "  2. Create test donor: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python create_test_donor.py" -ForegroundColor Yellow
Write-Host "  3. Verify setup: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python verify_setup.py" -ForegroundColor Yellow
