# View NGO Platform Service Logs
# Automatically detects and uses Docker or Finch

param(
    [string]$Service = "",
    [switch]$Follow = $true,
    [int]$Tail = 100,
    [string]$ComposeFile = "compose.yml"
)

Write-Host "=== NGO Platform - Service Logs ===" -ForegroundColor Cyan

# Detect container runtime
$runtime = & "$PSScriptRoot\container-runtime.ps1"
if (-not $runtime) {
    Write-Error "Failed to detect container runtime"
    exit 1
}

# Build compose command
$composeArgs = @("compose", "-f", $ComposeFile, "logs")

if ($Follow) {
    $composeArgs += "-f"
}

$composeArgs += "--tail=$Tail"

if ($Service) {
    $composeArgs += $Service
    Write-Host "Viewing logs for: $Service" -ForegroundColor Green
}
else {
    Write-Host "Viewing logs for all services" -ForegroundColor Green
}

Write-Host "Press Ctrl+C to exit`n" -ForegroundColor Gray

# View logs
& $runtime $composeArgs
