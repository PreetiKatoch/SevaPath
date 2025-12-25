# Docker Start Script Fixed

## Issue
The `docker-start.ps1` script was failing with errors when trying to start Docker containers locally.

## Root Causes

### 1. Docker Compose Command Syntax
- **Problem**: Script used `docker-compose` (with hyphen) which is the old v1 syntax
- **Solution**: Updated to `docker compose` (with space) for Docker Compose v2
- **Impact**: All docker-compose commands in the script were updated

### 2. Missing alembic.ini in Container
- **Problem**: `alembic.ini` was excluded by `.dockerignore`, causing migrations to fail
- **Solution**: Commented out the `alembic.ini` exclusion in `.dockerignore`
- **Impact**: Database migrations can now run successfully in containers

### 3. Environment Configuration
- **Problem**: Script was trying to create `.env` from `.env.docker` template
- **Solution**: Updated to use `.env.local` which has correct Docker-specific configuration
- **Impact**: Containers now use proper hostnames (postgres, redis) instead of localhost

### 4. Port Configuration
- **Problem**: Script showed frontend at port 80
- **Solution**: Updated to show correct port 8080 (as configured in docker-compose.yml)
- **Impact**: Users can access the frontend at the correct URL

### 5. Obsolete Docker Compose Version
- **Problem**: `docker-compose.yml` had obsolete `version: '3.8'` attribute causing warnings
- **Solution**: Removed the version attribute (not needed in Compose v2)
- **Impact**: Cleaner output without warnings

## Files Modified

### 1. `docker-start.ps1`
- Updated all `docker-compose` commands to `docker compose`
- Changed environment setup to use `.env.local`
- Updated frontend URL to port 8080
- Added graceful error handling for migrations
- Improved Docker Compose availability check

### 2. `.dockerignore`
- Commented out `alembic.ini` exclusion
- Added comment explaining it's needed for migrations

### 3. `docker-compose.yml`
- Removed obsolete `version: '3.8'` attribute

## Testing Results

All services are now running successfully:
- ✅ PostgreSQL (ngo-postgres) - Healthy
- ✅ Redis (ngo-redis) - Healthy  
- ✅ Backend (ngo-backend) - Healthy
- ✅ Nginx (ngo-nginx) - Running

## Access URLs

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## Usage

To start Docker containers locally:
```powershell
.\docker-start.ps1
```

To stop containers:
```powershell
docker compose stop
```

To view logs:
```powershell
docker compose logs -f
```

To clean up (remove containers and volumes):
```powershell
docker compose down -v
```

## Notes

1. **Docker Desktop Required**: Ensure Docker Desktop is running before executing the script
2. **Environment Files**: The script uses `.env.local` for Docker-specific configuration
3. **Database Persistence**: Data is persisted in Docker volumes (postgres_data, redis_data)
4. **Migrations**: Database migrations are handled gracefully - skipped if already up to date
5. **Port 8080**: Frontend uses port 8080 instead of 80 to avoid Windows restrictions

## Next Steps

The Docker setup is now fully functional for local testing. When ready to deploy to AWS:
1. Use `docker-compose.aws.yml` for production configuration
2. Update environment variables in `.env.docker` for production
3. Follow the AWS deployment guide in `AWS_DEPLOYMENT_GUIDE.md`
