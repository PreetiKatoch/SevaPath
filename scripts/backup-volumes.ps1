# Backup Docker Volumes Before Migration
# Creates compressed backups of PostgreSQL and Redis data

param(
    [string]$BackupDir = "backups",
    [string]$Runtime = "docker"
)

Write-Host "=== NGO Platform - Volume Backup ===" -ForegroundColor Cyan

# Create backup directory
if (-not (Test-Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir | Out-Null
    Write-Host "Created backup directory: $BackupDir" -ForegroundColor Green
}

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$postgresBackup = "$BackupDir/postgres_backup_$timestamp.tar.gz"
$redisBackup = "$BackupDir/redis_backup_$timestamp.tar.gz"

# Backup PostgreSQL volume
Write-Host "`nBacking up PostgreSQL data..." -ForegroundColor Yellow
$postgresCmd = @(
    "run", "--rm",
    "-v", "projectd_postgres_data:/data",
    "-v", "${PWD}/${BackupDir}:/backup",
    "alpine",
    "tar", "czf", "/backup/postgres_backup_$timestamp.tar.gz", "-C", "/data", "."
)

& $Runtime $postgresCmd

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ PostgreSQL backup created: $postgresBackup" -ForegroundColor Green
}
else {
    Write-Error "Failed to backup PostgreSQL data"
    exit 1
}

# Backup Redis volume
Write-Host "`nBacking up Redis data..." -ForegroundColor Yellow
$redisCmd = @(
    "run", "--rm",
    "-v", "projectd_redis_data:/data",
    "-v", "${PWD}/${BackupDir}:/backup",
    "alpine",
    "tar", "czf", "/backup/redis_backup_$timestamp.tar.gz", "-C", "/data", "."
)

& $Runtime $redisCmd

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Redis backup created: $redisBackup" -ForegroundColor Green
}
else {
    Write-Error "Failed to backup Redis data"
    exit 1
}

# Backup environment file
Write-Host "`nBacking up environment configuration..." -ForegroundColor Yellow
Copy-Item .env "$BackupDir/.env.backup_$timestamp"
Write-Host "✓ Environment backup created: $BackupDir/.env.backup_$timestamp" -ForegroundColor Green

Write-Host "`n=== Backup Complete ===" -ForegroundColor Green
Write-Host "Backups saved in: $BackupDir" -ForegroundColor Cyan
Write-Host "- PostgreSQL: postgres_backup_$timestamp.tar.gz" -ForegroundColor Gray
Write-Host "- Redis: redis_backup_$timestamp.tar.gz" -ForegroundColor Gray
Write-Host "- Environment: .env.backup_$timestamp" -ForegroundColor Gray
