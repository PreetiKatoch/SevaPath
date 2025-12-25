# Copying Files to Docker Container

## The Problem

Files in your local codebase may not be in the Docker container because:
1. They're excluded by `.dockerignore`
2. They were created after the Docker image was built
3. They're in the exclusion patterns (like `force_*.py`, `test_*.py`, etc.)

## Solution 1: Copy File Directly (Quick & Temporary)

### Copy a Single File
```powershell
docker cp force_verify_donor.py ngo-backend:/app/force_verify_donor.py
```

### Copy Multiple Files
```powershell
docker cp populate_test_ngos_20.py ngo-backend:/app/
docker cp seed_planetary_mappings.py ngo-backend:/app/
docker cp force_verify_donor.py ngo-backend:/app/
```

### Verify File is Copied
```powershell
docker compose exec backend ls -la force_verify_donor.py
```

### Now Run the Script
```powershell
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

## Solution 2: Update .dockerignore (Permanent)

### Step 1: Edit .dockerignore

The `.dockerignore` file excludes certain patterns. To include specific files, comment out or modify the exclusion:

**Before:**
```
force_*.py
seed_*.py
```

**After:**
```
# force_*.py - ALLOW force_verify_donor.py for testing
# seed_*.py - ALLOW seed scripts for initial data
```

### Step 2: Rebuild Docker Image
```powershell
# Rebuild the backend image
docker compose build backend

# Restart the backend container
docker compose up -d backend

# Wait for backend to be healthy
Start-Sleep -Seconds 10

# Verify file exists
docker compose exec backend ls -la force_verify_donor.py
```

### Step 3: Run the Script
```powershell
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

## Solution 3: Mount as Volume (Development)

For active development, you can mount your local directory as a volume. This is already configured in `docker-compose.yml` for some directories:

```yaml
volumes:
  - ./storage:/app/storage
  - ./alembic:/app/alembic
```

To add more:
```yaml
volumes:
  - ./storage:/app/storage
  - ./alembic:/app/alembic
  - ./force_verify_donor.py:/app/force_verify_donor.py  # Add this
```

Then restart:
```powershell
docker compose restart backend
```

## Quick Reference: Docker Copy Commands

### Copy File TO Container
```powershell
docker cp <local-file> <container-name>:<container-path>
```

Example:
```powershell
docker cp force_verify_donor.py ngo-backend:/app/force_verify_donor.py
```

### Copy File FROM Container
```powershell
docker cp <container-name>:<container-path> <local-file>
```

Example:
```powershell
docker cp ngo-backend:/app/logs/app.log ./app.log
```

### Copy Entire Directory
```powershell
docker cp ./scripts ngo-backend:/app/scripts
```

## Common Files to Copy

### Utility Scripts
```powershell
docker cp force_verify_donor.py ngo-backend:/app/
docker cp populate_test_ngos_20.py ngo-backend:/app/
docker cp seed_planetary_mappings.py ngo-backend:/app/
docker cp verify_donor.py ngo-backend:/app/
```

### Test Scripts
```powershell
docker cp test_docker_registration.py ngo-backend:/app/
docker cp test_donor_login.py ngo-backend:/app/
```

## Checking What's in the Container

### List Files in /app
```powershell
docker compose exec backend ls -la /app
```

### List Python Scripts
```powershell
docker compose exec backend ls -la /app/*.py
```

### Search for a Specific File
```powershell
docker compose exec backend find /app -name "force_verify_donor.py"
```

## Understanding .dockerignore

The `.dockerignore` file works like `.gitignore` but for Docker builds:

```
# These patterns are EXCLUDED from the Docker image
test_*.py          # Excludes: test_donor.py, test_login.py
force_*.py         # Excludes: force_verify_donor.py
*.md               # Excludes: README.md, GUIDE.md
!README.md         # Exception: Include README.md
```

### Current Exclusions (that affect utility scripts)
- `test_*.py` - Test files
- `*_test.py` - Test files
- `populate_*.py` - Population scripts
- `verify_*.py` - Verification scripts
- `debug_*.py` - Debug scripts
- `force_*.py` - Force scripts (like force_verify_donor.py)
- `seed_*.py` - Seed scripts

## Recommended Approach

**For Development (Docker):**
1. Use `docker cp` for quick testing
2. Update `.dockerignore` for permanent changes
3. Rebuild image when needed

**For Production:**
- Keep utility scripts OUT of the image
- Use `docker cp` or `docker exec` to run one-off scripts
- Or create a separate "admin" container with these tools

## Complete Example: Verify a Donor

### Step 1: Copy the script
```powershell
docker cp force_verify_donor.py ngo-backend:/app/
```

### Step 2: Verify it's there
```powershell
docker compose exec backend ls -la force_verify_donor.py
```

Output:
```
-rwxr-xr-x 1 root root 5234 Dec 25 07:00 force_verify_donor.py
```

### Step 3: Run the script
```powershell
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

Output:
```
✓ Donor verified successfully!
  ID: 401a737e-b198-4971-8112-40248917f856
  Name: Test Donor Docker
  Email: testdocker@example.com
  Phone: +919999999999

✓ You can now login with this account
```

## Troubleshooting

### Error: "No such file or directory"
**Solution**: The file wasn't copied. Use `docker cp` to copy it.

### Error: "Container not found"
**Solution**: Check container name with `docker compose ps`. Use the exact name (e.g., `ngo-backend`).

### Error: "Permission denied"
**Solution**: The file might not have execute permissions. Run:
```powershell
docker compose exec backend chmod +x force_verify_donor.py
```

### File disappears after restart
**Solution**: Files copied with `docker cp` are temporary. Either:
1. Update `.dockerignore` and rebuild
2. Copy the file again after restart
3. Use volume mounts

## Summary

| Method | When to Use | Persistence |
|--------|-------------|-------------|
| `docker cp` | Quick testing, one-time scripts | Temporary (lost on rebuild) |
| Update `.dockerignore` + rebuild | Permanent inclusion | Permanent |
| Volume mount | Active development | Permanent (synced with local) |

**Recommended for your case:**
```powershell
# Quick fix (do this now)
docker cp force_verify_donor.py ngo-backend:/app/

# Then run
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

I've already updated `.dockerignore` to allow `force_verify_donor.py`, so next time you rebuild, it will be included automatically!
