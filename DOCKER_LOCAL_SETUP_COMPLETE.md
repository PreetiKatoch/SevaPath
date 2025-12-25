# Docker Local Setup - Complete Guide

## What Was Fixed

### 1. Port 80 Conflict ✅
**Problem**: Windows restricts port 80 access  
**Solution**: Changed Nginx to use port 8080 instead

### 2. Missing Environment Variables ✅
**Problem**: Backend couldn't start due to missing REDIS_URL and other config  
**Solution**: Created `.env.local` with all required Docker-specific variables

### 3. Database Connection ✅
**Problem**: Backend trying to connect to localhost instead of container  
**Solution**: Updated DATABASE_URL to use container name `postgres`

## Quick Start

### Step 1: Start Docker
```powershell
.\docker-start-fixed.ps1
```

This script will:
1. Stop your native server (if running)
2. Configure environment for Docker
3. Build Docker images
4. Start all services
5. Run database migrations
6. Show you how to access everything

### Step 2: Access Your Application
- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## What's Running

When Docker is running, you have 4 containers:

1. **ngo-backend** - Your FastAPI application
2. **ngo-postgres** - PostgreSQL database
3. **ngo-redis** - Redis cache
4. **ngo-nginx** - Nginx web server

## Useful Commands

### View Logs
```powershell
# All services
docker-compose logs -f

# Just backend
docker-compose logs -f backend

# Just database
docker-compose logs -f postgres
```

### Check Status
```powershell
# See all containers
docker-compose ps

# Check backend health
curl http://localhost:8000/health
```

### Stop/Start
```powershell
# Stop services (keeps data)
docker-compose stop

# Start services again
docker-compose start

# Restart a specific service
docker-compose restart backend

# Stop and remove everything
docker-compose down

# Stop and remove including data
docker-compose down -v
```

### Access Database
```powershell
# Connect to PostgreSQL
docker-compose exec postgres psql -U postgres -d ngo_donation

# Run SQL commands
docker-compose exec postgres psql -U postgres -d ngo_donation -c "SELECT COUNT(*) FROM donors;"
```

### Execute Commands in Backend
```powershell
# Run Python script
docker-compose exec backend python your_script.py

# Run migrations
docker-compose exec backend alembic upgrade head

# Access Python shell
docker-compose exec backend python
```

## Switching Between Native and Docker

### From Native to Docker
```powershell
# 1. Stop native server
.\stop_server.ps1

# 2. Start Docker
.\docker-start-fixed.ps1
```

### From Docker to Native
```powershell
# 1. Stop Docker
docker-compose down

# 2. Restore native .env (backup your Docker .env first if needed)
# Your original .env is still there

# 3. Start native server
.\start_server.ps1
```

## Configuration Files

### .env.local (Docker Configuration)
Used when running with Docker. Key differences from native .env:
- `DATABASE_HOST=postgres` (container name, not localhost)
- `REDIS_HOST=redis` (container name, not localhost)
- `REDIS_URL=redis://redis:6379/0` (uses container name)
- Ports configured for Docker networking

### docker-compose.yml (Updated)
- Nginx port changed from 80 to 8080
- Added REDIS_URL environment variable
- Added all required application settings

## Troubleshooting

### Backend Keeps Restarting
```powershell
# Check backend logs
docker-compose logs backend

# Common issues:
# - Missing environment variable
# - Database not ready
# - Redis not ready
```

### Port Already in Use
```powershell
# Check what's using the port
netstat -ano | findstr :8000
netstat -ano | findstr :8080

# Stop your native server
.\stop_server.ps1

# Or change ports in .env.local
```

### Database Connection Failed
```powershell
# Check if postgres is healthy
docker-compose ps

# Restart postgres
docker-compose restart postgres

# Check postgres logs
docker-compose logs postgres
```

### Can't Access Frontend
```powershell
# Check if nginx is running
docker-compose ps

# Check nginx logs
docker-compose logs nginx

# Try accessing backend directly
curl http://localhost:8000/health
```

### Build Fails
```powershell
# Clean everything and rebuild
docker-compose down -v
docker system prune -f
.\docker-start-fixed.ps1
```

## Data Persistence

### Where is Data Stored?
Docker creates volumes for persistent data:
- `projectd_postgres_data` - Database files
- `projectd_redis_data` - Redis persistence
- `./storage` - Uploaded files (mounted from your project)

### Backup Data
```powershell
# Backup database
docker-compose exec postgres pg_dump -U postgres ngo_donation > backup.sql

# Restore database
docker-compose exec -T postgres psql -U postgres ngo_donation < backup.sql
```

### Reset Everything
```powershell
# Remove all containers and data
docker-compose down -v

# Start fresh
.\docker-start-fixed.ps1
```

## Performance Tips

### First Build is Slow
- Docker downloads base images (Python, PostgreSQL, Redis, Nginx)
- Installs all Python dependencies
- Can take 5-10 minutes
- Subsequent builds are much faster (cached)

### Improve Build Speed
```powershell
# Use BuildKit for faster builds
$env:DOCKER_BUILDKIT=1
docker-compose build
```

### Free Up Space
```powershell
# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

## Comparing Native vs Docker

### Native Setup (Current)
```
Pros:
✅ Faster startup
✅ Direct access to code
✅ Easier debugging
✅ No Docker overhead

Cons:
❌ Windows-specific setup
❌ Manual service management
❌ Different from production
```

### Docker Setup
```
Pros:
✅ Same as production
✅ Isolated environment
✅ Easy cleanup
✅ Team consistency
✅ One command to start

Cons:
❌ Slower first build
❌ Extra resource usage
❌ Learning curve
```

## Next Steps

### For Development
Keep using whichever setup you prefer:
- **Native**: Faster, easier debugging
- **Docker**: Production-like, isolated

### For Testing Production Setup
Use Docker to test:
- Multi-container orchestration
- Container networking
- Volume management
- Environment configuration

### For AWS Deployment
Your Docker setup is ready:
- `Dockerfile` - Production-optimized
- `docker-compose.aws.yml` - AWS configuration
- All environment variables documented

## Files Created/Modified

### New Files
- `.env.local` - Docker-specific environment config
- `docker-start-fixed.ps1` - Fixed startup script
- `DOCKER_LOCAL_SETUP_COMPLETE.md` - This guide

### Modified Files
- `docker-compose.yml` - Fixed ports and environment variables

### Unchanged Files
- `.env` - Your native configuration (still works)
- `Dockerfile` - Production-ready
- `docker-compose.aws.yml` - AWS deployment ready

## Success Checklist

After running `.\docker-start-fixed.ps1`, verify:

- [ ] All 4 containers are running (`docker-compose ps`)
- [ ] Backend is healthy (http://localhost:8000/health)
- [ ] API docs accessible (http://localhost:8000/docs)
- [ ] Frontend loads (http://localhost:8080)
- [ ] No errors in logs (`docker-compose logs`)

## Getting Help

### Check Logs
```powershell
docker-compose logs -f backend
```

### Check Container Status
```powershell
docker-compose ps
```

### Access Container Shell
```powershell
docker-compose exec backend bash
```

### Test Database Connection
```powershell
docker-compose exec backend python -c "from src.database import engine; print(engine.connect())"
```

## Summary

✅ **Docker is now configured for local testing**  
✅ **Port conflicts resolved (using 8080 instead of 80)**  
✅ **All environment variables configured**  
✅ **Database and Redis properly networked**  
✅ **Ready to test production-like environment**  

Run `.\docker-start-fixed.ps1` to get started!

---

**Date**: December 25, 2024  
**Status**: Ready for local Docker testing
