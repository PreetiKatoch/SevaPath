# Stop NGO Donation Platform Server
# PowerShell script to stop the background server

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "NGO Donation Platform - Server Shutdown" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Stopping NGO Donation Platform Server..." -ForegroundColor Yellow

# Read job ID from file
if (Test-Path "server_job_id.txt") {
    $jobId = Get-Content "server_job_id.txt"
    
    # Check if job exists
    $job = Get-Job -Id $jobId -ErrorAction SilentlyContinue
    
    if ($job) {
        # Stop and remove the job
        Stop-Job -Id $jobId -ErrorAction SilentlyContinue
        Remove-Job -Id $jobId -ErrorAction SilentlyContinue
        
        Write-Host "Server stopped successfully (Job ID: $jobId)" -ForegroundColor Green
        
        # Remove the job ID file
        Remove-Item "server_job_id.txt" -ErrorAction SilentlyContinue
    } else {
        Write-Host "Job ID $jobId not found (server may have already stopped)" -ForegroundColor Yellow
        Remove-Item "server_job_id.txt" -ErrorAction SilentlyContinue
    }
} else {
    Write-Host "No server job ID found." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Checking for running background jobs..." -ForegroundColor Cyan
    
    # List all jobs
    $jobs = Get-Job
    if ($jobs) {
        Write-Host "Found running jobs:" -ForegroundColor Yellow
        $jobs | Format-Table -Property Id, State, Command
        Write-Host ""
        Write-Host "To stop a specific job, run:" -ForegroundColor White
        Write-Host "  Stop-Job -Id <JobId>; Remove-Job -Id <JobId>" -ForegroundColor Gray
    } else {
        Write-Host "No background jobs found." -ForegroundColor Gray
        Write-Host ""
        Write-Host "Checking for Python processes on port 8000..." -ForegroundColor Cyan
        
        # Check if any process is using port 8000
        $port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
        if ($port8000) {
            Write-Host "Found process using port 8000:" -ForegroundColor Yellow
            $port8000 | Format-Table -Property LocalAddress, LocalPort, State, OwningProcess
            Write-Host ""
            Write-Host "To stop it, run:" -ForegroundColor White
            Write-Host "  Stop-Process -Id <OwningProcess> -Force" -ForegroundColor Gray
        } else {
            Write-Host "No process found using port 8000." -ForegroundColor Gray
        }
    }
}

Write-Host ""
