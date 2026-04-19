# Stop NGO Platform Services
# Automatically detects and uses Docker or Finch

param(
    [switch]$RemoveVolumes,
    [string]$ComposeFile = "compose.yml"
)

Write-Host "=== NGO Platform - Stopping Services ===" -ForegroundColor Cyan

# Detect container runtime
$runtime = & "$PSScriptRoot\container-runtime.ps1"
if (-not $runtime) {
    Write-Error "Failed to detect container runtime"
    exit 1
}

Write-Host "Using runtime: $runtime" -ForegroundColor Green

# Build compose command
$composeArgs = @("compose", "-f", $ComposeFile, "down")

if ($RemoveVolumes) {
    Write-Host "WARNING: This will remove all volumes and data!" -ForegroundColor Red
    $confirm = Read-Host "Are you sure? (yes/no)"
    if ($confirm -eq "yes") {
        $composeArgs += "-v"
        Write-Host "Removing volumes..." -ForegroundColor Yellow
    }
    else {
        Write-Host "Cancelled. Stopping services without removing volumes." -ForegroundColor Yellow
    }
}

# Stop services
& $runtime $composeArgs

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Services stopped successfully!" -ForegroundColor Green
}
else {
    Write-Error "Failed to stop services"
    exit 1
}
