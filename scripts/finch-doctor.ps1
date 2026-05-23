#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Finch VM Doctor - Diagnoses and auto-repairs Finch VM startup issues on Windows/WSL2.

.DESCRIPTION
    Handles common Finch VM problems after laptop reboots:
    1. VHD already attached (WSL_E_USER_VHD_ALREADY_ATTACHED)
    2. VM fails to start / SSH timeout
    3. Stale Lima instance data after WSL unregister
    4. Containers not running after VM recovery

    Collects all diagnostic data into a timestamped log file.

.PARAMETER Force
    Skip confirmation prompts for destructive operations.

.PARAMETER LogPath
    Custom path for the diagnostic log file.

.PARAMETER SkipContainers
    Only fix the VM, don't start containers afterward.

.EXAMPLE
    .\scripts\finch-doctor.ps1
    .\scripts\finch-doctor.ps1 -Force
    .\scripts\finch-doctor.ps1 -LogPath "C:\temp\finch-debug.txt"
#>

param(
    [switch]$Force,
    [string]$LogPath = "",
    [switch]$SkipContainers
)

# --- Configuration ---
$FINCH_LOCAL = "$env:LOCALAPPDATA\.finch"
$FINCH_DISKS = "$FINCH_LOCAL\.disks"
$FINCH_YAML = "$FINCH_LOCAL\finch.yaml"
$LIMA_DATA = "C:\Program Files\Finch\lima\data"
$LIMA_INSTANCE = "$LIMA_DATA\finch"
$WSL_DISTRO = "lima-finch"
$COMPOSE_DIR = $PSScriptRoot | Split-Path -Parent  # project root
$MAX_VM_START_SEC = 180
$MAX_HEALTH_WAIT_SEC = 90
$FIXED = $false

if (-not $LogPath) {
    $LogPath = Join-Path $PSScriptRoot "finch-doctor-log-$(Get-Date -Format 'yyyyMMdd-HHmmss').txt"
}

# --- Helpers ---
function Log {
    param([string]$Message, [string]$Level = "INFO")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "[$timestamp] [$Level] $Message"
    $color = switch ($Level) {
        "ERROR" { "Red" }
        "WARN"  { "Yellow" }
        "OK"    { "Green" }
        "FIX"   { "Cyan" }
        default { "White" }
    }
    Write-Host $line -ForegroundColor $color
    Add-Content -Path $LogPath -Value $line
}

function Run-Cmd {
    param([string]$Command, [string]$Description = "")
    if ($Description) { Log "  > $Description" }
    Add-Content -Path $LogPath -Value "--- CMD: $Command ---"
    try {
        $output = Invoke-Expression $Command 2>&1 | Out-String
        Add-Content -Path $LogPath -Value $output
        return $output.Trim()
    } catch {
        $err = $_.Exception.Message
        Add-Content -Path $LogPath -Value "EXCEPTION: $err"
        Log "  Command failed: $err" "ERROR"
        return "ERROR: $err"
    }
}

function Test-VmRunning {
    $status = Run-Cmd "finch vm status 2>&1"
    return ($status -match "Running")
}

function Test-BackendHealthy {
    try {
        $null = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5 -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

function Wait-ForCondition {
    param(
        [scriptblock]$Condition,
        [int]$TimeoutSeconds,
        [int]$IntervalSeconds = 5,
        [string]$Description = "condition"
    )
    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        if (& $Condition) { return $true }
        Write-Host "  Waiting for $Description... ($elapsed/$TimeoutSeconds sec)" -ForegroundColor Gray -NoNewline
        Write-Host "`r" -NoNewline
        Start-Sleep -Seconds $IntervalSeconds
        $elapsed += $IntervalSeconds
    }
    Write-Host ""
    return $false
}

function Start-Containers {
    if ($SkipContainers) {
        Log "Skipping container startup (--SkipContainers)" "INFO"
        return
    }

    Log "" "INFO"
    Log "--- Starting Containers ---" "FIX"

    Push-Location $COMPOSE_DIR
    $composeUp = Run-Cmd "finch compose up -d 2>&1" "Running finch compose up -d"
    Pop-Location
    Log "Compose output:`n$composeUp" "INFO"

    Start-Sleep -Seconds 10

    $containerList = Run-Cmd "finch ps 2>&1" "Listing containers"
    Log "Containers:`n$containerList" "INFO"

    # Wait for backend health
    Log "Waiting for backend health check (up to $MAX_HEALTH_WAIT_SEC sec)..." "INFO"
    $healthy = Wait-ForCondition -Condition { Test-BackendHealthy } `
        -TimeoutSeconds $MAX_HEALTH_WAIT_SEC -IntervalSeconds 10 `
        -Description "backend health"

    if ($healthy) {
        $healthResp = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 10
        Log "Backend HEALTHY: $($healthResp | ConvertTo-Json -Compress)" "OK"
    } else {
        Log "Backend did not become healthy within $MAX_HEALTH_WAIT_SEC seconds" "ERROR"
        $logs = Run-Cmd "finch logs --tail 50 ngo-backend 2>&1" "Backend logs (last 50)"
        Log "Backend logs:`n$logs" "ERROR"
    }

    # Port connectivity check
    Log "" "INFO"
    Log "--- Port Connectivity ---" "INFO"
    foreach ($port in @(8000, 5432, 6379)) {
        try {
            $tcp = New-Object System.Net.Sockets.TcpClient
            $tcp.Connect("localhost", $port)
            $tcp.Close()
            Log "  Port $port - OPEN" "OK"
        } catch {
            Log "  Port $port - CLOSED" "ERROR"
        }
    }
}

function Show-Summary {
    Log "" "INFO"
    Log "========================================" "INFO"
    Log "  DIAGNOSTIC SUMMARY" "INFO"
    Log "========================================" "INFO"

    $s1 = Run-Cmd "finch vm status 2>&1"
    Log "VM Status: $s1" $(if ($s1 -match "Running") { "OK" } else { "ERROR" })

    $s2 = Run-Cmd "finch ps 2>&1"
    Log "Containers:`n$s2" "INFO"

    $s3 = Run-Cmd "wsl --list --verbose 2>&1"
    Log "WSL:`n$s3" "INFO"

    Log "" "INFO"
    Log "Full log saved to: $LogPath" "INFO"
    Log "Share this log file if issues persist." "INFO"
    Log "========================================" "INFO"
}

# ============================================================
#  MAIN
# ============================================================
"" | Set-Content -Path $LogPath
Log "========================================" "INFO"
Log "  FINCH VM DOCTOR - $(Get-Date)" "INFO"
Log "  Machine: $env:COMPUTERNAME" "INFO"
Log "========================================" "INFO"
Log "" "INFO"

# ============================================================
# PHASE 1: Collect Diagnostics
# ============================================================
Log "--- PHASE 1: Collecting Diagnostics ---" "INFO"

$finchVer = Run-Cmd "finch version 2>&1" "Finch version"
Log "Finch: $finchVer" "INFO"

$wslAll = Run-Cmd "wsl --list --verbose 2>&1" "WSL distributions"
Log "WSL distros:`n$wslAll" "INFO"

$wslRun = Run-Cmd "wsl --list --running 2>&1" "WSL running"
Log "WSL running:`n$wslRun" "INFO"

$vmStat = Run-Cmd "finch vm status 2>&1" "VM status"
Log "VM status: $vmStat" "INFO"

if (Test-Path $FINCH_LOCAL) {
    $fl = Run-Cmd "Get-ChildItem '$FINCH_LOCAL' | Format-Table Name,LastWriteTime,Length -AutoSize | Out-String"
    Log "Finch local dir:`n$fl" "INFO"
}
if (Test-Path $FINCH_DISKS) {
    $fd = Run-Cmd "Get-ChildItem '$FINCH_DISKS' | Format-Table Name,LastWriteTime,Length -AutoSize | Out-String"
    Log "Finch disks:`n$fd" "INFO"
}
if (Test-Path $LIMA_DATA) {
    $ld = Run-Cmd "Get-ChildItem '$LIMA_DATA' | Format-Table Name,LastWriteTime -AutoSize | Out-String"
    Log "Lima data:`n$ld" "INFO"
}
if (Test-Path $FINCH_YAML) {
    $yc = Get-Content $FINCH_YAML -Raw
    Log "finch.yaml: $yc" "INFO"
}

# ============================================================
# PHASE 2: Check if already healthy
# ============================================================
Log "" "INFO"
Log "--- PHASE 2: Health Check ---" "INFO"

if (Test-VmRunning) {
    Log "VM is already running" "OK"

    $containers = Run-Cmd "finch ps --format '{{.Names}}' 2>&1"
    $hasAll = ($containers -match "ngo-backend") -and ($containers -match "ngo-postgres") -and ($containers -match "ngo-redis")

    if ($hasAll -and (Test-BackendHealthy)) {
        Log "All containers running and backend is healthy!" "OK"
        Log "No fixes needed." "OK"
        Show-Summary
        exit 0
    }

    if (-not $hasAll) {
        Log "VM running but some containers are missing" "WARN"
    } else {
        Log "VM running, containers up, but backend not responding" "WARN"
    }

    Start-Containers
    Show-Summary
    exit 0
}

# ============================================================
# PHASE 3: VM is down - Progressive fixes
# ============================================================
Log "" "INFO"
Log "--- PHASE 3: VM Recovery ---" "INFO"

# --- FIX LEVEL 1: Force stop + start ---
Log "" "FIX"
Log "=== FIX LEVEL 1: Force Stop + Start ===" "FIX"

Run-Cmd "finch vm stop --force 2>&1" "Force stopping VM"
Start-Sleep -Seconds 3

Log "Starting VM..." "FIX"
$out1 = Run-Cmd "finch vm start 2>&1" "VM start attempt 1"

if (Test-VmRunning) {
    Log "FIX LEVEL 1 SUCCEEDED!" "OK"
    $FIXED = $true
}

# --- FIX LEVEL 2: WSL shutdown + start ---
if (-not $FIXED) {
    Log "" "FIX"
    Log "=== FIX LEVEL 2: WSL Shutdown + Start ===" "FIX"

    if ($out1 -match "VHD_ALREADY_ATTACHED|0x80040312") {
        Log "Detected: VHD already attached error" "WARN"
    }
    if ($out1 -match "did not receive.*running.*status") {
        Log "Detected: SSH/startup timeout" "WARN"
    }

    Run-Cmd "finch vm stop --force 2>&1" "Force stop"
    Run-Cmd "wsl --shutdown 2>&1" "WSL shutdown"
    Start-Sleep -Seconds 5

    $wr = Run-Cmd "wsl --list --running 2>&1"
    Log "WSL running after shutdown: $wr" "INFO"

    Log "Starting VM after WSL shutdown..." "FIX"
    $out2 = Run-Cmd "finch vm start 2>&1" "VM start attempt 2"

    if (Test-VmRunning) {
        Log "FIX LEVEL 2 SUCCEEDED!" "OK"
        $FIXED = $true
    }
}

# --- FIX LEVEL 3: Unregister WSL + clean Lima + re-init ---
if (-not $FIXED) {
    Log "" "FIX"
    Log "=== FIX LEVEL 3: Clean Lima State + Re-init ===" "FIX"
    Log "This will unregister the WSL distro and clean Lima metadata." "WARN"
    Log "Container images will need to be rebuilt, but compose volumes may survive." "WARN"

    if (-not $Force) {
        $confirm = Read-Host "  Proceed with Level 3 fix? (y/N)"
        if ($confirm -ne 'y' -and $confirm -ne 'Y') {
            Log "User declined Level 3. Stopping." "INFO"
            Show-Summary
            exit 1
        }
    }

    Run-Cmd "wsl --shutdown 2>&1" "WSL shutdown"
    Start-Sleep -Seconds 3

    # Unregister WSL distro if it exists
    $wslCheck = Run-Cmd "wsl --list --verbose 2>&1"
    if ($wslCheck -match $WSL_DISTRO) {
        Log "Unregistering WSL distro: $WSL_DISTRO" "FIX"
        Run-Cmd "wsl --unregister $WSL_DISTRO 2>&1" "Unregister"
        Start-Sleep -Seconds 2
    } else {
        Log "WSL distro $WSL_DISTRO not found (already removed)" "INFO"
    }

    # Clean Lima instance data
    if (Test-Path $LIMA_INSTANCE) {
        Log "Removing stale Lima data: $LIMA_INSTANCE" "FIX"
        Remove-Item -Recurse -Force $LIMA_INSTANCE -ErrorAction SilentlyContinue
        Log "Lima instance data removed" "OK"
    } else {
        Log "Lima instance data already clean" "INFO"
    }

    # Re-init
    Log "Initializing fresh Finch VM..." "FIX"
    $initOut = Run-Cmd "finch vm init 2>&1" "VM init"

    if ($initOut -match "fatal|unrecognized") {
        Log "VM init failed. Trying with disk cleanup..." "WARN"

        if (-not $Force) {
            Log "WARNING: This deletes ALL container images and volume data!" "ERROR"
            $confirm2 = Read-Host "  Delete Finch disks and fully reinitialize? (y/N)"
            if ($confirm2 -ne 'y' -and $confirm2 -ne 'Y') {
                Log "User declined disk cleanup. Stopping." "INFO"
                Show-Summary
                exit 1
            }
        }

        if (Test-Path $FINCH_DISKS) {
            Log "Removing Finch disks: $FINCH_DISKS" "FIX"
            Remove-Item -Recurse -Force $FINCH_DISKS -ErrorAction SilentlyContinue
        }

        $initOut2 = Run-Cmd "finch vm init 2>&1" "VM init (clean disk)"
        if ($initOut2 -match "fatal") {
            Log "VM init still failing after full cleanup!" "ERROR"
            Show-Summary
            exit 1
        }
    }

    Log "Starting VM after re-init..." "FIX"
    Run-Cmd "finch vm start 2>&1" "VM start attempt 3"

    if (Test-VmRunning) {
        Log "FIX LEVEL 3 SUCCEEDED!" "OK"
        $FIXED = $true
    }
}

# ============================================================
# PHASE 4: Start containers or report failure
# ============================================================
if ($FIXED) {
    Start-Containers
} else {
    Log "" "ERROR"
    Log "ALL FIX LEVELS EXHAUSTED - VM could not be started." "ERROR"
    Log "Manual intervention required." "ERROR"
    Log "" "ERROR"
    Log "Things to try manually:" "ERROR"
    Log "  1. Reboot your laptop and run this script again" "ERROR"
    Log "  2. Reinstall Finch: winget install --id Amazon.Finch" "ERROR"
    Log "  3. Check Windows Event Viewer for WSL/Hyper-V errors" "ERROR"
}

Show-Summary
