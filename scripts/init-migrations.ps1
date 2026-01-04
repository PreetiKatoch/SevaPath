# Safe database migration script for Docker
# Handles both fresh setups and existing databases

Write-Host "╔════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║   Database Migration Script                ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Green

# Check if backend container is running
$backendStatus = docker-compose ps backend | Select-String "Up"
if (-not $backendStatus) {
    Write-Host "Error: Backend container is not running" -ForegroundColor Red
    Write-Host "Start it with: docker-compose up -d backend" -ForegroundColor Yellow
    exit 1
}

# Check if database is accessible
Write-Host "`nChecking database connection..." -ForegroundColor Yellow
$dbTest = docker-compose exec backend python -c "from src.database import engine; engine.connect()" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Cannot connect to database" -ForegroundColor Red
    Write-Host "Make sure PostgreSQL container is running and healthy" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Database connection successful" -ForegroundColor Green

# Check current migration status
Write-Host "`nChecking migration status..." -ForegroundColor Yellow
$currentVersion = docker-compose exec backend alembic current 2>$null | Select-String "\(head\)" | ForEach-Object { $_ -replace '.*\(head\)\s+(\d+).*', '$1' }

if (-not $currentVersion) {
    Write-Host "No migrations applied yet. This appears to be a fresh database." -ForegroundColor Yellow
    
    # Check if ENUMs already exist (partial migration)
    $enumExists = docker-compose exec postgres psql -U postgres -d ngo_donation -tAc "SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'languageenum');" 2>$null
    
    if ($enumExists -eq "t") {
        Write-Host "⚠ Warning: Database has partial migration (ENUMs exist but tables don't)" -ForegroundColor Yellow
        Write-Host "This usually happens when a previous migration failed." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Options:" -ForegroundColor Yellow
        Write-Host "  1. Reset database completely: " -NoNewline -ForegroundColor White
        Write-Host ".\scripts\reset-docker-db.ps1" -ForegroundColor Green
        Write-Host "  2. Try migration anyway (may fail): " -NoNewline -ForegroundColor White
        Write-Host "docker-compose exec backend alembic upgrade head" -ForegroundColor Green
        Write-Host ""
        $resetChoice = Read-Host "Do you want to reset the database? (y/n)"
        if ($resetChoice -eq "y") {
            .\scripts\reset-docker-db.ps1
            exit 0
        }
    }
} else {
    Write-Host "✓ Current migration version: $currentVersion" -ForegroundColor Green
}

# Run migrations
Write-Host "`nRunning migrations..." -ForegroundColor Yellow
docker-compose exec backend alembic upgrade head
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Migrations completed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Migration failed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Common solutions:" -ForegroundColor Yellow
    Write-Host "  1. Check logs: " -NoNewline -ForegroundColor White
    Write-Host "docker-compose logs backend" -ForegroundColor Green
    Write-Host "  2. Reset database: " -NoNewline -ForegroundColor White
    Write-Host ".\scripts\reset-docker-db.ps1" -ForegroundColor Green
    Write-Host "  3. Check if ENUMs exist: " -NoNewline -ForegroundColor White
    Write-Host "docker-compose exec postgres psql -U postgres -d ngo_donation -c `"\dT`"" -ForegroundColor Green
    exit 1
}

# Verify migration
Write-Host "`nVerifying migration..." -ForegroundColor Yellow
$newVersion = docker-compose exec backend alembic current 2>$null | Select-String "\(head\)" | ForEach-Object { $_ -replace '.*\(head\)\s+(\d+).*', '$1' }
Write-Host "✓ Current version: $newVersion" -ForegroundColor Green

# Check if tables were created
$tableCount = docker-compose exec postgres psql -U postgres -d ngo_donation -tAc "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';" 2>$null
Write-Host "✓ Tables created: $tableCount" -ForegroundColor Green

Write-Host "`n╔════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║   Migration Complete! ✓                    ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Green

Write-Host "`nNext steps:" -ForegroundColor Green
Write-Host "  1. Seed test data: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python populate_test_ngos.py" -ForegroundColor Yellow
Write-Host "  2. Create test donor: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python create_test_donor.py" -ForegroundColor Yellow
Write-Host "  3. Verify setup: " -NoNewline -ForegroundColor White
Write-Host "docker-compose exec backend python verify_setup.py" -ForegroundColor Yellow
