# Docker Quick Start Guide

## Prerequisites
- Docker Desktop installed and running
- `.env.local` file exists (already configured)

## Start Docker Containers

```powershell
.\docker-start.ps1
```

This script will:
1. ✅ Check Docker is running
2. ✅ Configure environment for Docker
3. ✅ Build Docker images
4. ✅ Start all services (PostgreSQL, Redis, Backend, Nginx)
5. ✅ Wait for backend to be healthy
6. ✅ Run database migrations (if needed)

## Access Your Application

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:8080 | Main web interface |
| **Backend API** | http://localhost:8000 | REST API endpoints |
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Health Check** | http://localhost:8000/health | Backend health status |
| **PostgreSQL** | localhost:5432 | Database (user: postgres, pass: postgres) |
| **Redis** | localhost:6379 | Cache server |

## Common Commands

### View Logs
```powershell
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f postgres
docker compose logs -f redis
docker compose logs -f nginx
```

### Stop Services
```powershell
docker compose stop
```

### Restart Services
```powershell
# All services
docker compose restart

# Specific service
docker compose restart backend
```

### Check Status
```powershell
docker compose ps
```

### Clean Up (Remove Everything)
```powershell
# Stop and remove containers (keeps data)
docker compose down

# Stop and remove containers + volumes (deletes data)
docker compose down -v
```

### Run Commands in Container
```powershell
# Open shell in backend container
docker compose exec backend bash

# Run Python script
docker compose exec backend python script.py

# Run database migrations
docker compose exec backend alembic upgrade head
```

## Troubleshooting

### Backend Not Starting
```powershell
# Check backend logs
docker compose logs backend

# Restart backend
docker compose restart backend
```

### Database Connection Issues
```powershell
# Check PostgreSQL logs
docker compose logs postgres

# Verify PostgreSQL is healthy
docker compose ps postgres
```

### Port Already in Use
If you get port conflicts:
- Port 8080: Another web server is running
- Port 8000: Another backend is running
- Port 5432: PostgreSQL is already running
- Port 6379: Redis is already running

Solution: Stop the conflicting service or change ports in `docker-compose.yml`

### Rebuild After Code Changes
```powershell
# Rebuild and restart
docker compose build backend
docker compose up -d backend
```

## Switching Between Native and Docker

### From Native to Docker
```powershell
# Stop native server (if running)
.\stop_server.ps1

# Start Docker
.\docker-start.ps1
```

### From Docker to Native
```powershell
# Stop Docker
docker compose stop

# Restore native .env (backup .env.local first if needed)
# Then start native server
.\start_server.ps1
```

## Important Notes

1. **Environment Files**:
   - `.env.local` - Docker configuration (uses container names)
   - `.env` - Native configuration (uses localhost)
   - The script automatically copies `.env.local` to `.env` when starting Docker

2. **Data Persistence**:
   - Database data is stored in Docker volume `postgres_data`
   - Redis data is stored in Docker volume `redis_data`
   - Data persists even after stopping containers
   - Use `docker compose down -v` to delete data

3. **Port 8080 vs 80**:
   - Frontend uses port 8080 (not 80) to avoid Windows restrictions
   - Port 80 requires administrator privileges on Windows

4. **Performance**:
   - First build takes longer (downloads images, installs dependencies)
   - Subsequent starts are much faster (uses cached images)

## Next Steps

- Test the application at http://localhost:8080
- Check API documentation at http://localhost:8000/docs
- View logs to monitor application behavior
- When ready, deploy to AWS using `AWS_DEPLOYMENT_GUIDE.md`
