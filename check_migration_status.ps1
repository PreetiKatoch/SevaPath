# PostgreSQL Migration Status Checker
# This script checks the current status of your PostgreSQL migration

Write-Host ""
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host "PostgreSQL Migration Status Checker" -ForegroundColor Cyan
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# Check 1: PostgreSQL Installed
Write-Host "[1/8] Checking PostgreSQL Installation..." -ForegroundColor Yellow
$pgService = Get-Service postgresql* -ErrorAction SilentlyContinue
if ($pgService) {
    if ($pgService.Status -eq "Running") {
        Write-Host "  [OK] PostgreSQL is installed and running" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] PostgreSQL is installed but not running" -ForegroundColor Yellow
        Write-Host "    Run: Start-Service $($pgService.Name)" -ForegroundColor Gray
        $allGood = $false
    }
} else {
    Write-Host "  [FAIL] PostgreSQL is NOT installed" -ForegroundColor Red
    Write-Host "    See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 1" -ForegroundColor Gray
    $allGood = $false
}

# Check 2: psql command available
Write-Host ""
Write-Host "[2/8] Checking psql command..." -ForegroundColor Yellow
$psqlPath = Get-Command psql -ErrorAction SilentlyContinue
if ($psqlPath) {
    Write-Host "  [OK] psql command is available" -ForegroundColor Green
} else {
    Write-Host "  [WARN] psql command not found in PATH" -ForegroundColor Yellow
    Write-Host "    Add to PATH: C:\Program Files\PostgreSQL\16\bin" -ForegroundColor Gray
    $allGood = $false
}

# Check 3: .env file exists
Write-Host ""
Write-Host "[3/8] Checking .env file..." -ForegroundColor Yellow
if (Test-Path ".env") {
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "DATABASE_URL=postgresql://([^:]+):([^@]+)@") {
        $dbUser = $matches[1]
        $dbPass = $matches[2]
        
        if ($dbUser -eq "user" -and $dbPass -eq "password") {
            Write-Host "  [WARN] .env has placeholder credentials" -ForegroundColor Yellow
            Write-Host "    Update DATABASE_URL with actual username/password" -ForegroundColor Gray
            Write-Host "    See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
            $allGood = $false
        } elseif ($dbPass -eq "YourSecurePassword123!") {
            Write-Host "  [WARN] .env has example password" -ForegroundColor Yellow
            Write-Host "    Update DATABASE_URL with your actual password" -ForegroundColor Gray
            Write-Host "    See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
            $allGood = $false
        } else {
            Write-Host "  [OK] .env file configured with PostgreSQL" -ForegroundColor Green
            Write-Host "    User: $dbUser" -ForegroundColor Gray
        }
    } else {
        Write-Host "  [FAIL] .env does not have PostgreSQL DATABASE_URL" -ForegroundColor Red
        Write-Host "    See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
        $allGood = $false
    }
} else {
    Write-Host "  [FAIL] .env file not found" -ForegroundColor Red
    $allGood = $false
}

# Check 4: alembic.ini configured
Write-Host ""
Write-Host "[4/8] Checking alembic.ini..." -ForegroundColor Yellow
if (Test-Path "alembic.ini") {
    $alembicContent = Get-Content "alembic.ini" -Raw
    if ($alembicContent -match "sqlalchemy.url = postgresql://") {
        Write-Host "  [OK] alembic.ini configured for PostgreSQL" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] alembic.ini still uses SQLite" -ForegroundColor Yellow
        Write-Host "    Update sqlalchemy.url to PostgreSQL" -ForegroundColor Gray
        Write-Host "    See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
        $allGood = $false
    }
} else {
    Write-Host "  [FAIL] alembic.ini not found" -ForegroundColor Red
    $allGood = $false
}

# Check 5: SQLite database exists (for migration)
Write-Host ""
Write-Host "[5/8] Checking SQLite database..." -ForegroundColor Yellow
if (Test-Path "ngo_donation.db") {
    $dbSize = (Get-Item "ngo_donation.db").Length / 1KB
    $dbSizeRounded = [math]::Round($dbSize, 2)
    Write-Host "  [OK] SQLite database found (Size: $dbSizeRounded KB)" -ForegroundColor Green
    Write-Host "    Ready for data migration" -ForegroundColor Gray
} else {
    Write-Host "  [WARN] SQLite database not found" -ForegroundColor Yellow
    Write-Host "    No data to migrate (fresh installation)" -ForegroundColor Gray
}

# Check 6: Migration scripts exist
Write-Host ""
Write-Host "[6/8] Checking migration scripts..." -ForegroundColor Yellow
$scripts = @(
    "scripts/validate_postgres_connection.py",
    "scripts/migrate_sqlite_to_postgres.py",
    "scripts/validate_migration.py"
)
$scriptsOk = $true
foreach ($script in $scripts) {
    if (Test-Path $script) {
        Write-Host "  [OK] $script" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] $script missing" -ForegroundColor Red
        $scriptsOk = $false
    }
}
if (-not $scriptsOk) {
    $allGood = $false
}

# Check 7: Python environment
Write-Host ""
Write-Host "[7/8] Checking Python environment..." -ForegroundColor Yellow
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCmd) {
    $pythonVersion = python --version 2>&1
    Write-Host "  [OK] Python available: $pythonVersion" -ForegroundColor Green
    
    # Check if psycopg2 is installed
    $psycopg2Check = python -c "import psycopg2; print('installed')" 2>&1
    if ($psycopg2Check -match "installed") {
        Write-Host "  [OK] psycopg2 library installed" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] psycopg2 not installed" -ForegroundColor Yellow
        Write-Host "    Run: pip install psycopg2-binary" -ForegroundColor Gray
        $allGood = $false
    }
} else {
    Write-Host "  [FAIL] Python not found" -ForegroundColor Red
    $allGood = $false
}

# Check 8: Documentation available
Write-Host ""
Write-Host "[8/8] Checking documentation..." -ForegroundColor Yellow
$docs = @(
    "POSTGRES_SETUP_INSTRUCTIONS.md",
    "POSTGRES_MIGRATION_GUIDE.md",
    "POSTGRES_USER_SETUP.md",
    "MIGRATION_CHECKLIST.md"
)
$docsOk = $true
foreach ($doc in $docs) {
    if (Test-Path $doc) {
        Write-Host "  [OK] $doc" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] $doc missing" -ForegroundColor Yellow
        $docsOk = $false
    }
}

# Summary
Write-Host ""
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host "SUMMARY" -ForegroundColor Cyan
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host ""

if ($allGood) {
    Write-Host "[SUCCESS] All prerequisites met!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Ensure PostgreSQL database and user are created" -ForegroundColor White
    Write-Host "  2. Run: python scripts/validate_postgres_connection.py" -ForegroundColor White
    Write-Host "  3. Run: alembic upgrade head" -ForegroundColor White
    Write-Host "  4. Run: python scripts/migrate_sqlite_to_postgres.py" -ForegroundColor White
    Write-Host "  5. Run: python scripts/validate_migration.py" -ForegroundColor White
    Write-Host ""
    Write-Host "Or run automated migration:" -ForegroundColor Yellow
    Write-Host "  .\migrate_to_postgres.ps1" -ForegroundColor White
} else {
    Write-Host "[INCOMPLETE] Some prerequisites are missing" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please complete the following:" -ForegroundColor Yellow
    Write-Host ""
    
    if (-not $pgService) {
        Write-Host "  1. Install PostgreSQL 16" -ForegroundColor White
        Write-Host "     See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 1" -ForegroundColor Gray
    }
    
    if ($pgService -and $pgService.Status -ne "Running") {
        Write-Host "  2. Start PostgreSQL service" -ForegroundColor White
        Write-Host "     Run: Start-Service $($pgService.Name)" -ForegroundColor Gray
    }
    
    if (-not $psqlPath) {
        Write-Host "  3. Add PostgreSQL to PATH" -ForegroundColor White
        Write-Host "     See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 1" -ForegroundColor Gray
    }
    
    if ($envContent -match "YourSecurePassword123!") {
        Write-Host "  4. Update .env with actual credentials" -ForegroundColor White
        Write-Host "     See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
    }
    
    if ($alembicContent -notmatch "postgresql://") {
        Write-Host "  5. Update alembic.ini with PostgreSQL URL" -ForegroundColor White
        Write-Host "     See: POSTGRES_SETUP_INSTRUCTIONS.md - Step 3" -ForegroundColor Gray
    }
    
    if ($psycopg2Check -notmatch "installed") {
        Write-Host "  6. Install psycopg2 library" -ForegroundColor White
        Write-Host "     Run: pip install psycopg2-binary" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host ""

# Offer to open documentation
Write-Host "Would you like to open the setup instructions? (Y/N): " -NoNewline -ForegroundColor Yellow
$response = Read-Host
if ($response -eq "Y" -or $response -eq "y") {
    if (Test-Path "POSTGRES_SETUP_INSTRUCTIONS.md") {
        Start-Process "POSTGRES_SETUP_INSTRUCTIONS.md"
        Write-Host "Opening POSTGRES_SETUP_INSTRUCTIONS.md..." -ForegroundColor Green
    }
}

Write-Host ""
