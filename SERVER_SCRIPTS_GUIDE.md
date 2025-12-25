# Server Start/Stop Scripts Guide

Complete guide for managing your NGO Donation Platform server on Windows.

## Available Scripts

You have **three ways** to run your server:

### 1. Background Mode (Recommended for Development)
**Script:** `start_server.ps1` / `stop_server.ps1`

```powershell
# Start server in background
.\start_server.ps1

# Stop server
.\stop_server.ps1
```

**Features:**
- ✅ Runs in background (survives terminal close)
- ✅ Easy start/stop commands
- ✅ Automatic health checks
- ✅ Saves job ID for easy management
- ❌ Stops when you log out of Windows

**Best for:** Daily development work, testing

---

### 2. Foreground Mode (Recommended for Debugging)
**Script:** `run_server.bat`

```cmd
run_server.bat
```

**Features:**
- ✅ See logs in real-time
- ✅ Easy to stop (Ctrl+C)
- ✅ Auto-reload on code changes
- ❌ Blocks terminal window
- ❌ Stops when you close terminal

**Best for:** Debugging, seeing immediate feedback

---

### 3. Docker Mode (Recommended for Production)
**Script:** `docker-start.ps1` (NEW!)

```powershell
# Start all services in containers
.\docker-start.ps1

# Stop all services
docker-compose down
```

**Features:**
- ✅ Isolated environment (Ubuntu-based)
- ✅ Includes PostgreSQL, Redis, Nginx
- ✅ Perfect AWS deployment parity
- ✅ Easy to reset/rebuild
- ❌ Requires Docker Desktop installation

**Best for:** Production testing, AWS deployment preparation

---

## Quick Reference

| Script | Command | Mode | Survives Terminal Close | Shows Logs | Auto-Reload |
|--------|---------|------|------------------------|------------|-------------|
| `start_server.ps1` | `.\start_server.ps1` | Background | ✅ | ❌ (use `Receive-Job`) | ❌ |
| `run_server.bat` | `run_server.bat` | Foreground | ❌ | ✅ | ✅ |
| `docker-start.ps1` | `.\docker-start.ps1` | Containers | ✅ | ❌ (use `docker-compose logs`) | ❌ |

---

## Detailed Usage

### Background Mode (PowerShell)

#### Start Server
```powershell
.\start_server.ps1
```

**Output:**
```
========================================
NGO Donation Platform - Server Startup
========================================

Starting NGO Donation Platform Server...

✓ Server started successfully!
Job ID: 123

Server Information:
  URL:            http://localhost:8000
  API Docs:       http://localhost:8000/docs
  Health Check:   http://localhost:8000/health

Useful Commands:
  Stop server:    .\stop_server.ps1
  View logs:      Receive-Job -Id 123 -Keep
  Check status:   Get-Job -Id 123
```

#### View Logs
```powershell
# Get job ID
$jobId = Get-Content server_job_id.txt

# View logs (keeps them for next view)
Receive-Job -Id $jobId -Keep

# View logs (clears them)
Receive-Job -Id $jobId
```

#### Check Status
```powershell
# Check if running
Get-Job

# Check specific job
$jobId = Get-Content server_job_id.txt
Get-Job -Id $jobId
```

#### Stop Server
```powershell
.\stop_server.ps1
```

**Output:**
```
========================================
NGO Donation Platform - Server Shutdown
========================================

Stopping NGO Donation Platform Server...
✓ Server stopped successfully (Job ID: 123)
```

---

### Foreground Mode (Batch)

#### Start Server
```cmd
run_server.bat
```

**Output:**
```
========================================
NGO Donation Platform Server
========================================

Activating virtual environment...

Starting server at http://localhost:8000
API Documentation: http://localhost:8000/docs
Health Check: http://localhost:8000/health

Press Ctrl+C to stop the server
========================================

INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Stop Server
- Press `Ctrl+C` in the terminal window
- Or close the terminal window

---

### Docker Mode (Containers)

#### First Time Setup
```powershell
# Install Docker Desktop from https://www.docker.com/products/docker-desktop
# Then run:
.\docker-start.ps1
```

This will:
1. Generate secure keys
2. Create `.env` file
3. Build Docker images
4. Start all services (Backend, PostgreSQL, Redis, Nginx)
5. Run database migrations

#### Start Services
```powershell
docker-compose up -d
```

#### Stop Services
```powershell
docker-compose down
```

#### View Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
```

#### Check Status
```powershell
docker-compose ps
```

---

## Troubleshooting

### Problem: "Port 8000 is already in use"

**Solution 1: Find and stop the process**
```powershell
# Find process using port 8000
Get-NetTCPConnection -LocalPort 8000

# Stop the process (replace PID with actual process ID)
Stop-Process -Id <PID> -Force
```

**Solution 2: Stop background job**
```powershell
.\stop_server.ps1
```

**Solution 3: Stop Docker containers**
```powershell
docker-compose down
```

---

### Problem: "Virtual environment not found"

**Solution:**
```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

---

### Problem: "Server starts but can't access from browser"

**Check 1: Is server actually running?**
```powershell
# Test connection
Test-NetConnection -ComputerName localhost -Port 8000

# Or use curl
curl http://localhost:8000/health
```

**Check 2: Windows Firewall**
```powershell
# Allow port 8000
New-NetFirewallRule -DisplayName "NGO Platform" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

**Check 3: Try different URL**
- http://localhost:8000
- http://127.0.0.1:8000
- http://0.0.0.0:8000

---

### Problem: "Database connection error"

**Check PostgreSQL is running:**
```powershell
# Check if PostgreSQL service is running
Get-Service -Name postgresql*

# Start PostgreSQL service
Start-Service -Name postgresql-x64-15
```

**Check Redis is running:**
```powershell
# Check if Redis is running
Get-Process redis-server

# Or check port
Test-NetConnection -ComputerName localhost -Port 6379
```

---

### Problem: "Background job disappeared"

**Find all Python processes:**
```powershell
Get-Process python | Format-Table -Property Id, ProcessName, StartTime
```

**Kill all Python processes:**
```powershell
Stop-Process -Name python -Force
```

---

## Comparison: Current Setup vs Docker

### Current Setup (What You're Using Now)
```
Your Windows System
├── Python (venv)
├── PostgreSQL (Windows Service)
├── Redis (Windows Service)
└── FastAPI Server (PowerShell Job or Foreground)
```

**Pros:**
- No Docker installation needed
- Direct access to files
- Familiar Windows environment
- Easy debugging

**Cons:**
- Different from AWS production environment
- Manual dependency management
- Harder to reset/clean state
- No environment isolation

---

### Docker Setup (Available, Not Active)
```
Your Windows System
└── Docker Desktop (WSL 2)
    ├── Backend Container (Ubuntu)
    ├── PostgreSQL Container
    ├── Redis Container
    └── Nginx Container
```

**Pros:**
- Identical to AWS production
- Easy to reset (docker-compose down -v)
- Isolated environment
- One command to start everything
- No "works on my machine" issues

**Cons:**
- Requires Docker Desktop installation
- Uses more system resources
- Slightly slower file access
- Learning curve for Docker commands

---

## Recommendations

### For Daily Development
**Use:** `start_server.ps1` (Background Mode)
```powershell
.\start_server.ps1
```
- Quick to start
- Doesn't block terminal
- Easy to stop

### For Debugging Issues
**Use:** `run_server.bat` (Foreground Mode)
```cmd
run_server.bat
```
- See logs immediately
- Easy to restart
- Auto-reload on changes

### For Production Testing
**Use:** `docker-start.ps1` (Docker Mode)
```powershell
.\docker-start.ps1
```
- Test exact AWS environment
- Verify deployment works
- Test with Nginx reverse proxy

### For AWS Deployment
**Use:** Docker containers
```powershell
# Build production image
.\scripts\docker-build.sh latest prod

# Push to AWS ECR
.\scripts\docker-push-aws.sh latest
```

---

## Script Updates Made

### ✅ Updated: `start_server.ps1`
**Changes:**
- Added check for already running server
- Added virtual environment validation
- Better error handling and startup verification
- More informative output with colors
- Shows API docs and health check URLs
- Uses `uvicorn` directly instead of `python -m src.main`

### ✅ Updated: `stop_server.ps1`
**Changes:**
- Better error handling for missing jobs
- Checks for processes on port 8000
- More helpful output and suggestions
- Cleaner shutdown process

### ✅ Updated: `run_server.bat`
**Changes:**
- Added virtual environment validation
- Better error messages
- Shows API docs and health check URLs
- Uses `uvicorn` directly with `--reload` flag
- More informative startup messages

---

## Next Steps

### Option 1: Continue with Current Setup
Your current scripts are now updated and ready to use:
```powershell
.\start_server.ps1  # Start in background
.\stop_server.ps1   # Stop server
```

### Option 2: Try Docker (Recommended for AWS Deployment)
1. Install Docker Desktop: https://www.docker.com/products/docker-desktop
2. Run the quick start script:
   ```powershell
   .\docker-start.ps1
   ```
3. Access your app at http://localhost

### Option 3: Production Windows Service
For always-running production on Windows:
1. See `RUNNING_IN_BACKGROUND.md` for NSSM or Task Scheduler setup
2. Server will auto-start on Windows boot
3. Survives logouts and reboots

---

## Quick Commands Cheat Sheet

```powershell
# Start server (background)
.\start_server.ps1

# Stop server
.\stop_server.ps1

# View logs
Receive-Job -Id (Get-Content server_job_id.txt) -Keep

# Check if running
Get-Job

# Start server (foreground)
run_server.bat

# Docker: Start all services
docker-compose up -d

# Docker: Stop all services
docker-compose down

# Docker: View logs
docker-compose logs -f backend

# Check port 8000
Test-NetConnection -ComputerName localhost -Port 8000

# Kill all Python processes
Stop-Process -Name python -Force
```

---

**Last Updated:** December 23, 2024  
**Scripts Version:** 2.0 (Updated)
