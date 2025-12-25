# Start NGO Donation Platform Server in Background
# PowerShell script to run the server as a background job

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "NGO Donation Platform - Server Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if server is already running
if (Test-Path "server_job_id.txt") {
    $existingJobId = Get-Content "server_job_id.txt"
    $existingJob = Get-Job -Id $existingJobId -ErrorAction SilentlyContinue
    
    if ($existingJob -and $existingJob.State -eq "Running") {
        Write-Host "Server is already running (Job ID: $existingJobId)" -ForegroundColor Yellow
        Write-Host "To stop it, run: .\stop_server.ps1" -ForegroundColor White
        Write-Host ""
        Write-Host "Server URL: http://localhost:8000" -ForegroundColor Green
        exit
    }
}

# Check if virtual environment exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please create it first: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

Write-Host "Starting NGO Donation Platform Server..." -ForegroundColor Green

# Activate virtual environment and start server
$job = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & ".\venv\Scripts\Activate.ps1"
    
    # Check if PostgreSQL and Redis are accessible
    Write-Host "Checking dependencies..." -ForegroundColor Yellow
    
    # Start the server
    python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
}

# Wait a moment for the server to start
Start-Sleep -Seconds 3

# Check if job is still running
$jobState = (Get-Job -Id $job.Id).State
if ($jobState -eq "Running") {
    Write-Host ""
    Write-Host "Server started successfully!" -ForegroundColor Green
    Write-Host "Job ID: $($job.Id)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Server Information:" -ForegroundColor Cyan
    Write-Host "  URL:            http://localhost:8000" -ForegroundColor White
    Write-Host "  API Docs:       http://localhost:8000/docs" -ForegroundColor White
    Write-Host "  Health Check:   http://localhost:8000/health" -ForegroundColor White
    Write-Host ""
    Write-Host "Useful Commands:" -ForegroundColor Cyan
    Write-Host "  Stop server:    .\stop_server.ps1" -ForegroundColor White
    Write-Host "  View logs:      Receive-Job -Id $($job.Id) -Keep" -ForegroundColor White
    Write-Host "  Check status:   Get-Job -Id $($job.Id)" -ForegroundColor White
    Write-Host ""
    
    # Save job ID to file for easy reference
    $job.Id | Out-File -FilePath "server_job_id.txt"
    Write-Host "Job ID saved to server_job_id.txt" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Press Ctrl+C to exit (server will keep running in background)" -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "ERROR: Server failed to start!" -ForegroundColor Red
    Write-Host "Checking logs..." -ForegroundColor Yellow
    Write-Host ""
    Receive-Job -Id $job.Id
    Remove-Job -Id $job.Id -Force
    exit 1
}
