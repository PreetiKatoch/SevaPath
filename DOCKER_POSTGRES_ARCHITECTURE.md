# Docker + PostgreSQL Architecture Explained

## Overview

Your FastAPI application runs in a Docker container and connects to PostgreSQL running in another Docker container. They communicate through a Docker network.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Host (Your PC)                    │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Docker Network: ngo-network                │ │
│  │                                                          │ │
│  │  ┌──────────────────┐      ┌──────────────────┐       │ │
│  │  │  Backend Container│      │ Postgres Container│       │ │
│  │  │  (ngo-backend)   │      │  (ngo-postgres)   │       │ │
│  │  │                  │      │                   │       │ │
│  │  │  FastAPI App     │─────▶│  PostgreSQL DB    │       │ │
│  │  │  Port: 8000      │      │  Port: 5432       │       │ │
│  │  │                  │      │                   │       │ │
│  │  └──────────────────┘      └──────────────────┘       │ │
│  │          │                          │                   │ │
│  └──────────┼──────────────────────────┼──────────────────┘ │
│             │                          │                     │
│             │ Port Mapping             │ Port Mapping        │
│             │ 8000:8000                │ 5432:5432           │
│             ▼                          ▼                     │
│      localhost:8000              localhost:5432             │
│      (API Access)                (DB Access)                │
└─────────────────────────────────────────────────────────────┘
         │                                │
         │                                │
         ▼                                ▼
   SevaPath App                    pgAdmin/psql
   (localhost:8081)                (DB Tools)
```

---

## How It Works

### 1. Docker Network

Docker creates a virtual network called `ngo-network` where containers can talk to each other using container names as hostnames.

```yaml
networks:
  ngo-network:
    driver: bridge
```

**Key Point:** Inside the Docker network, containers use container names (not `localhost`):
- Backend connects to PostgreSQL using hostname: `postgres`
- Backend connects to Redis using hostname: `redis`

### 2. PostgreSQL Container

```yaml
postgres:
  image: postgres:15-alpine
  container_name: ngo-postgres
  environment:
    POSTGRES_DB: ngo_donation
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: postgres
  ports:
    - "5432:5432"
  volumes:
    - postgres_data:/var/lib/postgresql/data
  networks:
    - ngo-network
```

**What this does:**
- Runs PostgreSQL 15 in a container named `ngo-postgres`
- Creates database `ngo_donation` with user `postgres`
- Exposes port 5432 to your host machine
- Stores data in Docker volume `postgres_data` (persists when container restarts)
- Joins the `ngo-network` network

### 3. Backend Container

```yaml
backend:
  build:
    context: .
    dockerfile: Dockerfile
  container_name: ngo-backend
  environment:
    DATABASE_URL: postgresql://postgres:postgres@postgres:5432/ngo_donation
    DATABASE_HOST: postgres  # ← Container name, not localhost!
    DATABASE_PORT: 5432
  ports:
    - "8000:8000"
  depends_on:
    postgres:
      condition: service_healthy
  networks:
    - ngo-network
```

**What this does:**
- Builds FastAPI app from Dockerfile
- Sets environment variables for database connection
- Uses `postgres` as hostname (Docker resolves this to the postgres container's IP)
- Waits for PostgreSQL to be healthy before starting
- Exposes port 8000 to your host machine
- Joins the same `ngo-network` network

---

## Connection Flow

### Step 1: Application Startup

```python
# src/database.py
from src.config import settings

# Reads DATABASE_URL from environment
# postgresql://postgres:postgres@postgres:5432/ngo_donation
engine = create_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True
)
```

### Step 2: DNS Resolution

When the app tries to connect to `postgres:5432`:
1. Docker's internal DNS resolves `postgres` to the container's IP (e.g., `172.18.0.2`)
2. Connection is made within the Docker network
3. No traffic leaves your machine

### Step 3: Connection Pooling

```python
# SQLAlchemy creates a connection pool
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Each API request gets a connection from the pool
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Step 4: API Request

```
User Request → SevaPath (localhost:8081)
              ↓
         FastAPI (localhost:8000)
              ↓
         SQLAlchemy Session
              ↓
         Connection Pool
              ↓
         PostgreSQL (postgres:5432 inside Docker)
              ↓
         Query Execution
              ↓
         Results returned
```

---

## Environment Variables

### Inside Backend Container

```bash
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/ngo_donation
DATABASE_HOST=postgres      # ← Container name
DATABASE_PORT=5432
DATABASE_NAME=ngo_donation
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
```

**Why `postgres` and not `localhost`?**
- Inside the Docker network, `postgres` is the hostname of the PostgreSQL container
- `localhost` would refer to the backend container itself, not the database

### From Your Host Machine

If you want to connect to PostgreSQL from your PC (using pgAdmin, psql, etc.):

```bash
DATABASE_HOST=localhost     # ← Use localhost from host
DATABASE_PORT=5432
DATABASE_NAME=ngo_donation
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
```

**Why `localhost` from host?**
- Docker maps container port 5432 to host port 5432
- From your PC, you access it via `localhost:5432`

---

## Data Persistence

### Docker Volumes

```yaml
volumes:
  postgres_data:
    driver: local
```

**What this means:**
- Database data is stored in a Docker volume named `postgres_data`
- Data persists even when containers are stopped or removed
- Located at: `\\wsl$\docker-desktop-data\data\docker\volumes\` (on Windows)

### View Volume Data

```powershell
# List volumes
docker volume ls

# Inspect volume
docker volume inspect postgres_data

# Backup volume
docker run --rm -v postgres_data:/data -v ${PWD}:/backup alpine tar czf /backup/postgres_backup.tar.gz /data
```

---

## Connection String Breakdown

```
postgresql://postgres:postgres@postgres:5432/ngo_donation
│          │        │         │       │    │
│          │        │         │       │    └─ Database name
│          │        │         │       └────── Port
│          │        │         └────────────── Hostname (container name)
│          │        └──────────────────────── Password
│          └───────────────────────────────── Username
└──────────────────────────────────────────── Protocol
```

---

## Health Checks

### PostgreSQL Health Check

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U postgres"]
  interval: 10s
  timeout: 5s
  retries: 5
```

**What this does:**
- Every 10 seconds, runs `pg_isready` command
- Checks if PostgreSQL is accepting connections
- Backend waits for this to pass before starting

### Backend Health Check

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**What this does:**
- Every 30 seconds, calls `/health` endpoint
- Verifies FastAPI is responding
- Waits 40 seconds before starting checks (startup time)

---

## Common Commands

### Check Container Status

```powershell
# List running containers
docker compose ps

# Check logs
docker compose logs backend
docker compose logs postgres

# Follow logs in real-time
docker compose logs -f backend
```

### Database Access

```powershell
# Connect to PostgreSQL from host
psql -h localhost -p 5432 -U postgres -d ngo_donation

# Connect from inside container
docker compose exec postgres psql -U postgres -d ngo_donation

# Run SQL query
docker compose exec postgres psql -U postgres -d ngo_donation -c "SELECT COUNT(*) FROM donors;"
```

### Restart Services

```powershell
# Restart all services
docker compose restart

# Restart specific service
docker compose restart backend
docker compose restart postgres

# Rebuild and restart
docker compose up -d --build
```

---

## Troubleshooting

### Error: "Connection refused"

**Problem:** Backend can't connect to PostgreSQL

**Check:**
```powershell
# Is PostgreSQL running?
docker compose ps postgres

# Check PostgreSQL logs
docker compose logs postgres

# Test connection from backend container
docker compose exec backend ping postgres
```

### Error: "Database does not exist"

**Problem:** Database not created

**Solution:**
```powershell
# Create database manually
docker compose exec postgres psql -U postgres -c "CREATE DATABASE ngo_donation;"

# Or restart with fresh volumes
docker compose down -v
docker compose up -d
```

### Error: "Too many connections"

**Problem:** Connection pool exhausted

**Solution:**
Adjust pool size in `.env`:
```
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
```

---

## Security Notes

### Development vs Production

**Development (Current):**
- Simple passwords (`postgres`)
- Database exposed on host port 5432
- Debug mode enabled

**Production (Recommended):**
- Strong passwords from secrets
- Database NOT exposed to host
- Debug mode disabled
- Use environment-specific `.env` files

### Connection Security

**Inside Docker Network:**
- Connections are encrypted by Docker network
- Containers isolated from host network
- No external access unless ports are mapped

**From Host:**
- Connections to `localhost:5432` are unencrypted
- Use SSL/TLS for production
- Restrict port access with firewall

---

## Summary

**Key Points:**
1. ✅ Backend and PostgreSQL run in separate Docker containers
2. ✅ They communicate via Docker network using container names
3. ✅ Backend uses `postgres:5432` (container name)
4. ✅ Your PC uses `localhost:5432` (port mapping)
5. ✅ Data persists in Docker volumes
6. ✅ SQLAlchemy manages connection pooling
7. ✅ Health checks ensure services are ready

**Connection Path:**
```
SevaPath App → FastAPI (localhost:8000)
              ↓
         Docker Network
              ↓
         PostgreSQL (postgres:5432)
              ↓
         Docker Volume (postgres_data)
```

**Your setup is working correctly!** 🎉
