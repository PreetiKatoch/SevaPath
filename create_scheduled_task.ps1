# Create Windows Scheduled Task to run server at startup
# Run this script as Administrator

$taskName = "NGODonationPlatform"
$scriptPath = Join-Path $PSScriptRoot "run_server.bat"
$workingDir = $PSScriptRoot

Write-Host "Creating scheduled task: $taskName" -ForegroundColor Green

# Create the batch file to run the server
$batchContent = @"
@echo off
cd /d "$workingDir"
call venv\Scripts\activate.bat
python -m src.main
"@

$batchContent | Out-File -FilePath $scriptPath -Encoding ASCII

# Create scheduled task
$action = New-ScheduledTaskAction -Execute $scriptPath -WorkingDirectory $workingDir
$trigger = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register the task
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force

Write-Host "Scheduled task created successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "The server will now start automatically when Windows starts." -ForegroundColor Cyan
Write-Host ""
Write-Host "To manage the task:" -ForegroundColor Yellow
Write-Host "  Start now:   Start-ScheduledTask -TaskName '$taskName'" -ForegroundColor White
Write-Host "  Stop:        Stop-ScheduledTask -TaskName '$taskName'" -ForegroundColor White
Write-Host "  Remove:      Unregister-ScheduledTask -TaskName '$taskName' -Confirm:`$false" -ForegroundColor White
Write-Host "  View status: Get-ScheduledTask -TaskName '$taskName' | Get-ScheduledTaskInfo" -ForegroundColor White
