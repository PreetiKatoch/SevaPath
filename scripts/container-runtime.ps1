# Container Runtime Detection Script
# Detects whether to use Docker or Finch based on availability

function Get-ContainerRuntime {
    <#
    .SYNOPSIS
    Detects the available container runtime (Docker or Finch)
    
    .DESCRIPTION
    Checks for Docker Desktop and Finch availability, returns the appropriate command
    
    .OUTPUTS
    String - The container runtime command to use
    #>
    
    # Check for Finch first (preferred)
    $finchPath = "C:\Program Files\Finch\bin\finch.exe"
    if (Test-Path $finchPath) {
        try {
            $finchVersion = & $finchPath version 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✓ Finch detected" -ForegroundColor Green
                return $finchPath
            }
        }
        catch {
            Write-Verbose "Finch found but not responding"
        }
    }
    
    # Check for Docker as fallback
    try {
        $dockerVersion = docker version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Docker detected" -ForegroundColor Yellow
            return "docker"
        }
    }
    catch {
        Write-Verbose "Docker not found"
    }
    
    # No runtime found
    Write-Error "No container runtime found. Please install Docker Desktop or Finch."
    exit 1
}

# Export the runtime command
$runtime = Get-ContainerRuntime
Write-Output $runtime
