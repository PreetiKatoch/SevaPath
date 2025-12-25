# Running Scripts Inside Docker Container

## Why Run Scripts Inside Container?

When using Docker, your database (PostgreSQL) is running inside a container, not on your local machine. Scripts that need to access the database must run inside the container where they can connect to the database.

## Method 1: Run Script Directly (Recommended)

### Verify a Donor by Phone
```powershell
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

### Verify a Donor by Email
```powershell
docker compose exec backend python force_verify_donor.py --email testdocker@example.com
```

### List All Unverified Donors
```powershell
docker compose exec backend python force_verify_donor.py --list
```

### Verify All Unverified Donors
```powershell
docker compose exec backend python force_verify_donor.py --all
```

## Method 2: Interactive Mode

Run the script in interactive mode inside the container:

```powershell
docker compose exec backend python force_verify_donor.py
```

This will show you a menu:
```
Options:
1. List unverified donors
2. Verify donor by phone number
3. Verify donor by email
4. Verify all unverified donors
5. Exit

Enter your choice (1-5):
```

## Method 3: Open Shell in Container

You can also open a shell inside the container and run commands:

```powershell
# Open bash shell
docker compose exec backend bash

# Now you're inside the container, run any script
python force_verify_donor.py --list
python force_verify_donor.py --phone +919999999999

# Exit the container shell
exit
```

## Common Scripts to Run in Docker

### 1. Force Verify Donor
```powershell
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

### 2. Populate Test NGOs
```powershell
docker compose exec backend python populate_test_ngos_20.py
```

### 3. Seed Planetary Mappings
```powershell
docker compose exec backend python seed_planetary_mappings.py
```

### 4. Run Database Migrations
```powershell
docker compose exec backend alembic upgrade head
```

### 5. Check Database Status
```powershell
docker compose exec backend alembic current
```

## Quick Example: Register and Verify a Donor

### Step 1: Register a donor (from your terminal)
```powershell
python test_docker_registration.py
```

Output:
```
✓ Registration successful!
Phone: +919999999999
Email: testdocker@example.com
```

### Step 2: Verify the donor (inside Docker)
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

### Step 3: Login (from your terminal or browser)
Now you can login at http://localhost:8000/login or http://localhost:8080/login

## Troubleshooting

### Error: "Cannot connect to database"
**Solution**: Make sure Docker containers are running
```powershell
docker compose ps
```

All containers should show "Up" or "Healthy" status.

### Error: "Script not found"
**Solution**: The script might not be in the container. Check if it exists:
```powershell
docker compose exec backend ls -la *.py
```

If missing, rebuild the container:
```powershell
docker compose build backend
docker compose up -d backend
```

### Error: "Module not found"
**Solution**: Make sure you're running the script inside the container, not locally:
```powershell
# ❌ Wrong (runs on your local machine)
python force_verify_donor.py

# ✅ Correct (runs inside Docker container)
docker compose exec backend python force_verify_donor.py
```

## Understanding Docker Exec

The `docker compose exec` command runs a command inside a running container:

```
docker compose exec [container-name] [command]
                    ↓                  ↓
                    backend            python script.py
```

- `docker compose exec` - Execute command in container
- `backend` - Name of the service (from docker-compose.yml)
- `python script.py` - Command to run inside container

## Useful Docker Commands

### View Container Logs
```powershell
docker compose logs backend --tail 50
```

### Check Container Status
```powershell
docker compose ps
```

### Restart Backend
```powershell
docker compose restart backend
```

### Stop All Containers
```powershell
docker compose stop
```

### Start All Containers
```powershell
docker compose up -d
```

## Summary

| Task | Command |
|------|---------|
| Verify donor by phone | `docker compose exec backend python force_verify_donor.py --phone +91XXXXXX` |
| Verify donor by email | `docker compose exec backend python force_verify_donor.py --email test@ex.com` |
| List unverified donors | `docker compose exec backend python force_verify_donor.py --list` |
| Verify all donors | `docker compose exec backend python force_verify_donor.py --all` |
| Open container shell | `docker compose exec backend bash` |
| Run any Python script | `docker compose exec backend python script_name.py` |

---

**Remember**: When using Docker, always run database scripts inside the container using `docker compose exec backend python script.py`
