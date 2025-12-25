# Running NGO Donation Platform in Background (Windows)

This guide shows you how to run the server in the background on Windows so it keeps running even after you close the terminal.

## Quick Start (Recommended)

### Option 1: PowerShell Background Job (Simplest)

1. **Start the server:**
   ```powershell
   .\start_server.ps1
   ```

2. **Stop the server:**
   ```powershell
   .\stop_server.ps1
   ```

3. **Check server status:**
   ```powershell
   Get-Job
   ```

4. **View server logs:**
   ```powershell
   $jobId = Get-Content server_job_id.txt
   Receive-Job -Id $jobId -Keep
   ```

**Pros:** Simple, no installation needed  
**Cons:** Stops when you log out

---

## Production Methods

### Option 2: Windows Task Scheduler (Recommended)

Best for running the server automatically at Windows startup.

1. **Create the scheduled task (run as Administrator):**
   ```powershell
   .\create_scheduled_task.ps1
   ```

2. **Start the server:**
   ```powershell
   Start-ScheduledTask -TaskName "NGODonationPlatform"
   ```

3. **Stop the server:**
   ```powershell
   Stop-ScheduledTask -TaskName "NGODonationPlatform"
   ```

4. **Check status:**
   ```powershell
   Get-ScheduledTask -TaskName "NGODonationPlatform" | Get-ScheduledTaskInfo
   ```

5. **Remove the task:**
   ```powershell
   Unregister-ScheduledTask -TaskName "NGODonationPlatform" -Confirm:$false
   ```

**Pros:** Starts automatically at boot, survives logouts  
**Cons:** Requires admin rights to set up

---

### Option 3: NSSM (Non-Sucking Service Manager) - Easiest Production Setup

1. **Download NSSM:**
   - Visit: https://nssm.cc/download
   - Extract to a folder (e.g., `C:\nssm`)

2. **Install the service (run as Administrator):**
   ```cmd
   cd C:\nssm\win64
   nssm install NGODonationPlatform
   ```

3. **In the NSSM GUI that opens:**
   - **Path:** `C:\Path\To\Your\Project\venv\Scripts\python.exe`
   - **Startup directory:** `C:\Path\To\Your\Project`
   - **Arguments:** `-m src.main`
   - Click "Install service"

4. **Start the service:**
   ```cmd
   nssm start NGODonationPlatform
   ```

5. **Stop the service:**
   ```cmd
   nssm stop NGODonationPlatform
   ```

6. **Remove the service:**
   ```cmd
   nssm remove NGODonationPlatform confirm
   ```

**Pros:** Full Windows service, auto-restart on failure, survives reboots  
**Cons:** Requires downloading NSSM

---

### Option 4: Windows Service (Advanced)

For full Windows service integration.

1. **Install pywin32:**
   ```bash
   pip install pywin32
   ```

2. **Install the service (run as Administrator):**
   ```cmd
   python install_service.py install
   ```

3. **Start the service:**
   ```cmd
   python install_service.py start
   ```

4. **Stop the service:**
   ```cmd
   python install_service.py stop
   ```

5. **Remove the service:**
   ```cmd
   python install_service.py remove
   ```

**Pros:** Native Windows service, professional setup  
**Cons:** Requires pywin32, more complex

---

## Manual Background Methods

### Using Start-Process (PowerShell)

```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\Activate.ps1; python -m src.main" -WindowStyle Hidden
```

### Using CMD with START

```cmd
start /B python -m src.main
```

---

## Checking if Server is Running

### Method 1: Check Port
```powershell
Test-NetConnection -ComputerName localhost -Port 8000
```

### Method 2: HTTP Request
```powershell
Invoke-WebRequest -Uri http://localhost:8000/health
```

### Method 3: Browser
Open: http://localhost:8000

---

## Viewing Logs

### For PowerShell Background Job:
```powershell
$jobId = Get-Content server_job_id.txt
Receive-Job -Id $jobId -Keep
```

### For Windows Service/Task:
Check Windows Event Viewer:
1. Open Event Viewer
2. Navigate to: Windows Logs > Application
3. Look for "NGODonationPlatform" entries

### For NSSM Service:
```cmd
nssm status NGODonationPlatform
```

---

## Troubleshooting

### Server won't start
1. Check if port 8000 is already in use:
   ```powershell
   Get-NetTCPConnection -LocalPort 8000
   ```

2. Check if virtual environment is activated:
   ```powershell
   .\venv\Scripts\Activate.ps1
   python -m src.main
   ```

3. Check database and Redis are running

### Can't access from browser
1. Check Windows Firewall:
   ```powershell
   New-NetFirewallRule -DisplayName "NGO Donation Platform" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
   ```

2. Try accessing: http://127.0.0.1:8000

### Service won't stop
```powershell
# Find the process
Get-Process python | Where-Object {$_.Path -like "*venv*"}

# Kill it
Stop-Process -Name python -Force
```

---

## Recommended Setup for Different Scenarios

### Development (Local Testing)
- **Use:** PowerShell Background Job (`start_server.ps1`)
- **Why:** Easy to start/stop, see logs immediately

### Production (Server/Always Running)
- **Use:** NSSM or Windows Task Scheduler
- **Why:** Auto-restart, survives reboots, runs as service

### Demo/Presentation
- **Use:** Regular terminal window
- **Why:** Easy to show logs and control

---

## Environment Variables

Make sure your `.env` file is properly configured:

```env
# Database
DATABASE_URL=sqlite:///./ngo_donation.db

# Redis
REDIS_URL=redis://localhost:6379

# Server
DEBUG=False
LOG_LEVEL=INFO

# Security
SECRET_KEY=your-secret-key-here
ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

---

## Next Steps

1. Choose a method based on your needs
2. Start the server using your chosen method
3. Access the UI at: http://localhost:8000
4. Monitor logs for any issues
5. Set up monitoring/alerting for production

---

## Quick Reference

| Method | Start | Stop | Auto-Start | Survives Logout |
|--------|-------|------|------------|-----------------|
| PowerShell Job | `.\start_server.ps1` | `.\stop_server.ps1` | ❌ | ❌ |
| Task Scheduler | `Start-ScheduledTask` | `Stop-ScheduledTask` | ✅ | ✅ |
| NSSM | `nssm start` | `nssm stop` | ✅ | ✅ |
| Windows Service | `python install_service.py start` | `python install_service.py stop` | ✅ | ✅ |

---

## Support

For issues or questions:
1. Check the logs
2. Review the troubleshooting section
3. Ensure all dependencies are installed
4. Verify database and Redis are running
