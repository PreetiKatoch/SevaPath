# Running Scripts Inside Docker Containers - Complete Guide

## Quick Reference

### Run Any Python Script Inside Container
```powershell
docker compose exec backend python <script_name>.py
```

### Common Scripts

```powershell
# Verify a donor account
docker compose exec backend python force_verify_donor.py --email user@example.com

# List unverified donors
docker compose exec backend python force_verify_donor.py --list

# Verify all donors (bulk)
docker compose exec backend python force_verify_donor.py --all

# Populate Himachal Pradesh NGOs with Dasha tags
docker compose exec backend python populate_himachal_dasha_ngos.py

# Seed planetary mappings
docker compose exec backend python seed_planetary_mappings.py
```

---

## Understanding Docker Script Execution

### Why Scripts Must Run Inside Container

When your application runs in Docker:
- Database is inside the container network (postgres:5432, not localhost:5432)
- Redis is inside the container network (redis:6379, not localhost:6379)
- Python environment is inside the container
- All dependencies are inside the container

Running scripts from your Windows terminal won't work because:
- ❌ Can't connect to database (wrong host)
- ❌ Can't connect to Redis (wrong host)
- ❌ May have different Python version
- ❌ May have missing dependencies

### Solution: Run Inside Container

Use `docker compose exec backend` to run commands inside the backend container where everything is configured correctly.

---

## Registration Issue - SOLVED ✅

### Problem
User was getting "Failed to register donor" error.

### Root Causes
1. **Wrong endpoint**: Was using `/api/donors/register` but should be `/donors/register`
2. **Wrong field names**: API expects different field names than what was being sent

### Correct Registration Format

```json
{
  "name": "Full Name",
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "phone_number": "9876543210",
  "address": "123 Street, City",
  "pan": "ABCDE1234F",
  "aadhaar": "123456789012",
  "preferred_language": "en",
  "privacy_settings": {
    "share_contact_with_ngos": false,
    "share_contact_with_third_parties": false,
    "allow_marketing_communications": false
  }
}
```

### Field Name Mapping

| Frontend/UI Field | API Field Name | Format |
|------------------|----------------|--------|
| Full Name | `name` | String |
| Email | `email` | Email format |
| Password | `password` | Min 8 characters |
| Phone | `phone_number` | 10-15 digits |
| PAN Card | `pan` | ABCDE1234F (10 chars) |
| Aadhaar | `aadhaar` | 12 digits |
| Language | `preferred_language` | `en`, `hi`, `ta`, etc. |

### Correct Endpoint

```
POST http://localhost:8000/donors/register
```

NOT: ~~`/api/donors/register`~~

---

## Running Scripts - Step by Step

### 1. Check Container Status

```powershell
docker compose ps
```

All containers should show "Up" and "healthy":
- ngo-backend
- ngo-postgres
- ngo-redis
- ngo-nginx

### 2. Run Script Inside Container

```powershell
docker compose exec backend python <script_name>.py [arguments]
```

**Examples:**

```powershell
# Interactive mode (no arguments)
docker compose exec backend python force_verify_donor.py

# With command-line arguments
docker compose exec backend python force_verify_donor.py --email test@example.com
docker compose exec backend python force_verify_donor.py --phone 9876543210
docker compose exec backend python force_verify_donor.py --list
docker compose exec backend python force_verify_donor.py --all
```

### 3. View Script Output

The script output will appear directly in your terminal.

---

## Common Scripts Reference

### Force Verify Donor

**Purpose**: Bypass OTP verification for testing

**Usage:**
```powershell
# Interactive menu
docker compose exec backend python force_verify_donor.py

# Verify by email
docker compose exec backend python force_verify_donor.py --email user@example.com

# Verify by phone
docker compose exec backend python force_verify_donor.py --phone 9876543210

# List all unverified donors
docker compose exec backend python force_verify_donor.py --list

# Verify all unverified donors
docker compose exec backend python force_verify_donor.py --all
```

### Populate Himachal Pradesh NGOs

**Purpose**: Create 20 NGOs in Himachal Pradesh with Dasha remedy tags

**Usage:**
```powershell
docker compose exec backend python populate_himachal_dasha_ngos.py
```

**What it creates:**
- 20 NGOs across 10 cities in Himachal Pradesh
- Each NGO tagged with relevant planets (Navagraha)
- All NGOs are APPROVED and ready for donations
- ~42 dasha tags total

**Planet-Cause Mappings:**
- Sun: Education, Leadership
- Moon: Healthcare, Women Empowerment
- Mars: Disaster Relief
- Mercury: Education, Technology
- Jupiter: Religious, Spiritual
- Venus: Arts & Culture, Environment
- Saturn: Rural Development
- Rahu: Technology, Innovation
- Ketu: Spiritual, Animal Welfare

### Seed Planetary Mappings

**Purpose**: Initialize planetary remedy mappings for Vedic Astrology

**Usage:**
```powershell
docker compose exec backend python seed_planetary_mappings.py
```

---

## Troubleshooting

### Error: "Cannot connect to database"

**Problem**: Script can't reach PostgreSQL

**Solution**: Make sure you're running inside the container:
```powershell
docker compose exec backend python script.py
```

NOT from Windows terminal:
```powershell
python script.py  # ❌ Won't work with Docker
```

### Error: "Script not found"

**Problem**: Script is excluded by `.dockerignore`

**Solution 1 - Copy file to container:**
```powershell
docker cp script.py ngo-backend:/app/script.py
docker compose exec backend python script.py
```

**Solution 2 - Update .dockerignore and rebuild:**
1. Edit `.dockerignore` to allow the script
2. Rebuild: `docker compose build --no-cache`
3. Restart: `docker compose up -d`

### Error: "Module not found"

**Problem**: Missing Python dependency

**Solution**: Add to `requirements.txt` and rebuild:
```powershell
# Add dependency to requirements.txt
# Then rebuild
docker compose build --no-cache
docker compose up -d
```

### Container Not Running

**Check status:**
```powershell
docker compose ps
```

**Restart containers:**
```powershell
docker compose restart
```

**View logs:**
```powershell
docker compose logs backend
```

---

## Database Access

### Run Database Queries

```powershell
# Access PostgreSQL shell
docker compose exec postgres psql -U postgres -d ngo_donation

# Run SQL query
docker compose exec postgres psql -U postgres -d ngo_donation -c "SELECT * FROM donors;"
```

### Run Alembic Migrations

```powershell
# Upgrade to latest
docker compose exec backend alembic upgrade head

# Check current version
docker compose exec backend alembic current

# View migration history
docker compose exec backend alembic history
```

---

## Testing Registration Flow

### 1. Register New Donor

```powershell
python test_registration_docker.py
```

This will:
- Send POST request to `/donors/register`
- Create a new donor account
- Return donor ID and details

### 2. Verify Donor Account

```powershell
docker compose exec backend python force_verify_donor.py --email test_docker_user@example.com
```

This will:
- Find donor by email
- Set `is_verified = True`
- Set `is_active = True`
- Allow login

### 3. Test Login

Now you can login at: http://localhost:8080/login

---

## Best Practices

### 1. Always Use `docker compose exec`

✅ **Correct:**
```powershell
docker compose exec backend python script.py
```

❌ **Wrong:**
```powershell
python script.py  # Runs on Windows, not in container
```

### 2. Check Container Health First

```powershell
docker compose ps
```

Make sure backend is "healthy" before running scripts.

### 3. View Logs for Debugging

```powershell
# All logs
docker compose logs

# Backend only
docker compose logs backend

# Follow logs (live)
docker compose logs -f backend

# Last 50 lines
docker compose logs backend --tail 50
```

### 4. Use Correct Environment

- Docker uses `.env.local` configuration
- Native Windows uses `.env` configuration
- Don't mix them!

---

## Quick Commands Cheat Sheet

```powershell
# Container Management
docker compose ps                          # Check status
docker compose up -d                       # Start all services
docker compose down                        # Stop all services
docker compose restart                     # Restart all services
docker compose restart backend             # Restart backend only

# Logs
docker compose logs -f backend             # Follow backend logs
docker compose logs --tail 50 backend      # Last 50 lines

# Execute Commands
docker compose exec backend python script.py              # Run Python script
docker compose exec backend alembic upgrade head          # Run migrations
docker compose exec backend bash                          # Open shell in container
docker compose exec postgres psql -U postgres -d ngo_donation  # Database shell

# File Operations
docker cp local_file.py ngo-backend:/app/  # Copy file to container
docker cp ngo-backend:/app/file.txt ./     # Copy file from container

# Rebuild
docker compose build --no-cache            # Rebuild images
docker compose up -d --build               # Rebuild and restart
```

---

## Summary

✅ **Registration is working** - Use correct endpoint and field names
✅ **Scripts run inside container** - Use `docker compose exec backend`
✅ **20 Himachal NGOs created** - With Dasha remedy tags
✅ **Donor verification working** - Use `force_verify_donor.py`

**Key Takeaway**: When using Docker, always run scripts inside the container using `docker compose exec backend python script.py`
