# Docker: Volume-Mounted Code vs Baked-In Code

## Current Setup

Your current setup **bakes the code into the Docker image**:

```dockerfile
# Dockerfile
COPY . .
```

This means:
- Code is copied into the image during `docker build`
- Changes to host files don't affect running container
- Need to rebuild image to see code changes

---

## Two Approaches Compared

### Approach 1: Baked-In Code (Current)

**How it works:**
```dockerfile
# Dockerfile
COPY . .
```

```yaml
# docker-compose.yml
backend:
  build:
    context: .
    dockerfile: Dockerfile
  # No source code volume
```

**Pros:**
- ✅ **Production-ready**: Image is self-contained
- ✅ **Consistent**: Same code everywhere (dev, staging, prod)
- ✅ **Portable**: Can deploy image anywhere
- ✅ **Fast startup**: No file sync needed
- ✅ **Secure**: Code can't be modified at runtime
- ✅ **Version control**: Image tag = code version

**Cons:**
- ❌ **Slow iteration**: Must rebuild image for every code change
- ❌ **Rebuild time**: 30-60 seconds per change
- ❌ **Disk space**: Each rebuild creates new image layer
- ❌ **Testing friction**: Harder to test quick fixes

**Best for:**
- Production deployments
- CI/CD pipelines
- Staging environments
- When stability > speed

---

### Approach 2: Volume-Mounted Code

**How it works:**
```yaml
# docker-compose.yml
backend:
  build:
    context: .
    dockerfile: Dockerfile
  volumes:
    - ./src:/app/src          # Mount source code
    - ./alembic:/app/alembic  # Mount migrations
    # Don't mount venv, __pycache__, etc.
```

**Pros:**
- ✅ **Instant changes**: Edit code, see changes immediately
- ✅ **Fast iteration**: No rebuild needed
- ✅ **Easy debugging**: Can add print statements on the fly
- ✅ **Hot reload**: Works with `--reload` flag
- ✅ **Quick fixes**: Test changes without rebuild

**Cons:**
- ❌ **Platform differences**: Windows/Mac/Linux file sync issues
- ❌ **Performance**: File I/O slower on Windows/Mac (Docker Desktop)
- ❌ **Permissions**: File ownership issues (especially Linux)
- ❌ **Not production-ready**: Can't deploy with volumes
- ❌ **Inconsistent**: Host and container might differ
- ❌ **Security risk**: Host can modify running code
- ❌ **Dependency issues**: If you add packages, still need rebuild

**Best for:**
- Active development
- Rapid prototyping
- Learning/experimentation
- When speed > stability

---

## Hybrid Approach (Recommended for Development)

Use **both** approaches with separate compose files:

### docker-compose.yml (Production-like)
```yaml
services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile
    # No source volumes - baked in
```

### docker-compose.dev.yml (Development)
```yaml
services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile
    volumes:
      - ./src:/app/src
      - ./alembic:/app/alembic
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
    environment:
      - DEBUG=true
```

**Usage:**
```powershell
# Production-like (current)
docker compose up -d

# Development mode
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

---

## Your Specific Situation

### Current Pain Point

You edited `src/main.py` but changes weren't reflected because:
1. Code is baked into image
2. Container was using old image
3. Had to recreate container to pick up `.env` changes

### Should You Switch to Volumes?

**Consider your workflow:**

**If you're actively developing backend:**
- ✅ **Yes, use volumes** - faster iteration
- You'll make many code changes
- Want to see changes immediately
- Don't want to rebuild constantly

**If you're mostly done with backend:**
- ✅ **No, keep baked-in** - more stable
- Backend is mostly stable
- Only occasional changes
- Prefer production-like environment

---

## Recommendation for Your Project

Based on your current state (SevaPath integration phase), I recommend:

### Option 1: Keep Current Setup (Baked-In)

**Why:**
- Backend is mostly stable
- You're working on frontend (SevaPath) now
- Production-like environment is valuable
- Occasional rebuilds are acceptable

**When you need to change backend:**
```powershell
# Make your changes to src/main.py or other files
# Then rebuild:
docker compose up -d --build backend
```

### Option 2: Add Development Mode

**Why:**
- Best of both worlds
- Use volumes when actively developing
- Use baked-in for testing/stability

**Setup:**

1. Create `docker-compose.dev.yml`:
```yaml
services:
  backend:
    volumes:
      - ./src:/app/src
      - ./alembic:/app/alembic
      - ./tests:/app/tests
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
    environment:
      - DEBUG=true
      - LOG_LEVEL=DEBUG
```

2. Use it when developing:
```powershell
# Development mode (with volumes)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Production mode (baked-in)
docker compose up -d
```

---

## Performance Considerations

### Volume Performance on Windows

Docker Desktop on Windows uses a VM, so volume mounts have overhead:

- **Read performance**: ~50% slower than native
- **Write performance**: ~70% slower than native
- **File watching**: Can be unreliable

**Mitigation:**
- Use WSL2 backend (faster than Hyper-V)
- Keep volumes minimal (only mount what you need)
- Don't mount `node_modules`, `__pycache__`, `venv`

### When Volumes Are Too Slow

If you experience slowness with volumes:

1. **Use named volumes for dependencies:**
```yaml
volumes:
  - ./src:/app/src
  - backend-cache:/app/__pycache__  # Named volume
```

2. **Exclude patterns:**
```yaml
volumes:
  - ./src:/app/src
  - /app/src/__pycache__  # Exclude from mount
```

3. **Consider native development:**
```powershell
# Run backend natively (no Docker)
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.main:app --reload
```

---

## Migration Guide

### If You Want to Add Volume Mounting

**Step 1: Create docker-compose.dev.yml**

```yaml
services:
  backend:
    volumes:
      # Mount source code
      - ./src:/app/src
      - ./alembic:/app/alembic
      - ./tests:/app/tests
      
      # Keep these as-is (don't mount)
      # - ./storage:/app/storage  (already mounted)
      
    # Enable hot reload
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
    
    # Development environment
    environment:
      - DEBUG=true
      - LOG_LEVEL=DEBUG
```

**Step 2: Test it**

```powershell
# Stop current containers
docker compose down

# Start with dev config
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Check logs
docker compose logs -f backend
```

**Step 3: Make a change**

Edit `src/main.py` and save. You should see:
```
INFO:     Detected file change in 'src/main.py'. Reloading...
INFO:     Application startup complete.
```

**Step 4: Verify**

```powershell
# Test the API
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

---

## Common Issues with Volumes

### Issue 1: Changes Not Reflected

**Cause:** File watcher not working

**Solution:**
```yaml
environment:
  - WATCHFILES_FORCE_POLLING=true  # Force polling instead of inotify
```

### Issue 2: Permission Errors

**Cause:** Container user != host user

**Solution:**
```dockerfile
# In Dockerfile
ARG USER_ID=1000
ARG GROUP_ID=1000
RUN groupadd -g ${GROUP_ID} appuser && \
    useradd -u ${USER_ID} -g appuser appuser
USER appuser
```

### Issue 3: Slow Performance

**Cause:** Docker Desktop file sync overhead

**Solutions:**
- Use WSL2 backend
- Reduce mounted directories
- Use named volumes for caches
- Consider native development

---

## My Recommendation

**For your current situation:**

**Keep the baked-in approach** because:

1. ✅ You're in integration phase (frontend work)
2. ✅ Backend is mostly stable
3. ✅ Production-like environment is valuable
4. ✅ Occasional rebuilds are fine
5. ✅ Simpler setup (no volume complexity)

**When to rebuild:**
```powershell
# Quick rebuild (uses cache)
docker compose up -d --build backend

# Full rebuild (no cache)
docker compose build --no-cache backend
docker compose up -d backend
```

**If you start heavy backend development:**
- Create `docker-compose.dev.yml` with volumes
- Use it during active development
- Switch back to baked-in for testing

---

## Summary

| Aspect | Baked-In | Volume-Mounted |
|--------|----------|----------------|
| **Speed of changes** | Slow (rebuild) | Fast (instant) |
| **Production-ready** | ✅ Yes | ❌ No |
| **Consistency** | ✅ High | ⚠️ Medium |
| **Performance** | ✅ Fast | ⚠️ Slower on Windows |
| **Debugging** | ⚠️ Harder | ✅ Easier |
| **Best for** | Stable code | Active development |

**Your current setup (baked-in) is appropriate for your stage of development.**

If you want the flexibility, add a `docker-compose.dev.yml` file but keep using the baked-in approach by default.
