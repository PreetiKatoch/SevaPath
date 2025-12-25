# PostgreSQL Migration Script
# This script automates the entire migration process

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "NGO Donation Platform - PostgreSQL Migration" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python not found in PATH" -ForegroundColor Red
    exit 1
}

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Warning: Virtual environment not activated" -ForegroundColor Yellow
    Write-Host "Activate with: .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    $response = Read-Host "Continue anyway? (y/n)"
    if ($response -ne 'y') {
        exit 1
    }
}

# Step 1: Validate PostgreSQL Connection
Write-Host "`nStep 1: Validating PostgreSQL Connection..." -ForegroundColor Green
Write-Host "-" * 70

python scripts/validate_postgres_connection.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nValidation failed. Please fix the issues above." -ForegroundColor Red
    exit 1
}

# Step 2: Run Alembic Migrations
Write-Host "`n`nStep 2: Running Database Migrations..." -ForegroundColor Green
Write-Host "-" * 70

alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nMigration failed. Check alembic errors above." -ForegroundColor Red
    exit 1
}

Write-Host "`nDatabase schema created successfully!" -ForegroundColor Green

# Step 3: Migrate Data
Write-Host "`n`nStep 3: Migrating Data from SQLite..." -ForegroundColor Green
Write-Host "-" * 70

python scripts/migrate_sqlite_to_postgres.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nData migration failed." -ForegroundColor Red
    exit 1
}

# Step 4: Validate Migration
Write-Host "`n`nStep 4: Validating Migration..." -ForegroundColor Green
Write-Host "-" * 70

python scripts/validate_migration.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nValidation failed. Review the issues above." -ForegroundColor Red
    exit 1
}

# Success
Write-Host "`n`n" + "=" * 70 -ForegroundColor Green
Write-Host "MIGRATION COMPLETED SUCCESSFULLY!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Green

Write-Host "`nYour application is now using PostgreSQL!" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Start your application: python src/main.py"
Write-Host "2. Test all features thoroughly"
Write-Host "3. Monitor PostgreSQL performance"
Write-Host "4. Set up automated PostgreSQL backups"
Write-Host "`nBackup files created:" -ForegroundColor Yellow
Write-Host "- .env.sqlite.backup (original .env)"
Write-Host "- ngo_donation.db.backup.* (SQLite backup)"
Write-Host ""
