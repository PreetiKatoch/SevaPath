# Docker Start Script Fix

## Issue
The `docker-start.ps1` script had syntax errors due to smart quotes and special characters that PowerShell couldn't parse correctly.

## Root Cause
- Smart quotes (curly quotes) instead of straight quotes
- Special Unicode characters in box-drawing characters
- File encoding issues

## Solution

### Fixed Files
1. **docker-start.ps1** - Fixed with straight quotes and proper encoding
2. **docker-start-simple.ps1** - NEW simplified version (recommended)

## How to Use

### Option 1: Use the Simple Script (Recommended)
```powershell
.\docker-start-simple.ps1
```

This script:
- Checks if Docker is running
- Builds Docker images
- Starts all services
- Shows status and useful commands

### Option 2: Use Docker Compose Directly
```powershell
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose stop

# Remove everything
docker-compose down -v
```

## Prerequisites

Before running Docker:

1. **Docker Desktop must be installed**
   - Download from: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer

2. **Docker Desktop must be running**
   - Look for Docker icon in system tray
   - If not running, start Docker Desktop application

3. **WSL 2 must be enabled** (for Windows)
   - Docker Desktop will prompt you to install it
   - Follow the prompts to enable WSL 2

## Important Notes

### Docker is Installed But...
Your system shows Docker is installed, but you need to:
1. **Start Docker Desktop** - It's not running automatically
2. **Wait for Docker to start** - Can take 1-2 minutes
3. **Check Docker status** - Run `docker ps` to verify

### Current Setup vs Docker

**You are currently running WITHOUT Docker:**
- Server runs directly on Windows
- PostgreSQL runs as Windows service
- Redis runs as Windows service
- Uses `start_server.ps1` to start

**To run WITH Docker:**
- Stop your current server: `.\stop_server.ps1`
- Start Docker Desktop
- Run: `.\docker-start-simple.ps1`
- Everything runs in containers

## Troubleshooting

### Error: "Docker is not running"
**Solution**: Start Docker Desktop application
- Find Docker Desktop in Start Menu
- Wait for it to fully start (whale icon in system tray)
- Try the script again

### Error: "docker-compose not found"
**Solution**: Docker Compose should come with Docker Desktop
- Restart Docker Desktop
- Or install Docker Compose separately

### Error: "Port already in use"
**Solution**: Stop your current server first
```powershell
# Stop Windows-native server
.\stop_server.ps1

# Stop any Docker containers
docker-compose down

# Then start fresh
.\docker-start-simple.ps1
```

### Error: Building images fails
**Solution**: Check your internet connection
- Docker needs to download base images
- First build can take 5-10 minutes
- Subsequent builds are faster (cached)

## What Gets Created

When you run Docker Compose, it creates:

### Containers
- `ngo-backend` - FastAPI application
- `ngo-postgres` - PostgreSQL database
- `ngo-redis` - Redis cache
- `ngo-nginx` - Nginx web server

### Volumes (Persistent Data)
- `postgres_data` - Database files
- `redis_data` - Redis persistence
- `./storage` - Uploaded files

### Network
- `ngo-network` - Internal network for containers

## Checking Status

```powershell
# See all running containers
docker-compose ps

# View logs from all services
docker-compose logs

# View logs from specific service
docker-compose logs backend

# Follow logs in real-time
docker-compose logs -f backend

# Check Docker Desktop dashboard
# Open Docker Desktop app and click "Containers"
```

## Stopping Docker

```powershell
# Stop services (keeps data)
docker-compose stop

# Stop and remove containers (keeps data)
docker-compose down

# Stop and remove everything including data
docker-compose down -v
```

## Switching Between Native and Docker

### From Native to Docker:
```powershell
# 1. Stop native server
.\stop_server.ps1

# 2. Start Docker
.\docker-start-simple.ps1
```

### From Docker to Native:
```powershell
# 1. Stop Docker
docker-compose down

# 2. Start native server
.\start_server.ps1
```

## Benefits of Using Docker

1. **Isolation** - No conflicts with other projects
2. **Consistency** - Same environment everywhere
3. **Easy cleanup** - Remove everything with one command
4. **Production-ready** - Same setup works on AWS
5. **Team collaboration** - Everyone has identical environment

## When to Use Docker vs Native

### Use Native (Current Setup) When:
- Quick development and testing
- Don't want Docker overhead
- Familiar with Windows services
- Limited system resources

### Use Docker When:
- Preparing for AWS deployment
- Want production-like environment
- Working in a team
- Need easy cleanup/reset
- Want to test full stack together

## Next Steps

1. **Start Docker Desktop** - Make sure it's running
2. **Run the simple script** - `.\docker-start-simple.ps1`
3. **Access the application** - http://localhost:8000
4. **Check the logs** - `docker-compose logs -f`

## Files Modified
- `docker-start.ps1` - Fixed encoding and quotes
- `docker-start-simple.ps1` - NEW simplified version (recommended)

## Date
December 24, 2024
