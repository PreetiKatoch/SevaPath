# PostgreSQL Setup Instructions - Step by Step

## Current Status

✅ Migration scripts created  
✅ Documentation prepared  
✅ Configuration files ready  
⏳ **PostgreSQL needs to be installed**  
⏳ **Database and user need to be created**  
⏳ **Configuration needs actual credentials**  

---

## Step 1: Install PostgreSQL on Windows

### Option A: Official Installer (Recommended)

1. **Download PostgreSQL 16**
   - Go to: https://www.postgresql.org/download/windows/
   - Click "Download the installer"
   - Download PostgreSQL 16.x for Windows (64-bit)

2. **Run the Installer**
   - Run the downloaded `.exe` file as Administrator
   - Click "Next" through welcome screens
   - **IMPORTANT**: When asked for password, set a strong password for the `postgres` superuser
   - **Write down this password!** You'll need it
   - Port: Keep default `5432`
   - Locale: Select your locale
   - Complete installation

3. **Verify Installation**
   ```powershell
   # Check if PostgreSQL service is running
   Get-Service postgresql*
   
   # Should show "Running" status
   ```

### Option B: Using Chocolatey

```powershell
# Install Chocolatey if not already installed
# Then run:
choco install postgresql16 -y

# Start the service
Start-Service postgresql-x64-16
```

### Option C: Using Docker (Alternative)

```powershell
docker run --name ngo-postgres `
  -e POSTGRES_PASSWORD=YourSecurePassword123! `
  -e POSTGRES_DB=ngo_donation_platform `
  -p 5432:5432 `
  -d postgres:16
```

---

## Step 2: Create Database and User

### Method 1: Using psql Command Line

1. **Add PostgreSQL to PATH** (if not already)
   ```powershell
   # Run as Administrator
   $env:Path += ";C:\Program Files\PostgreSQL\16\bin"
   
   # Make it permanent
   [Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Program Files\PostgreSQL\16\bin", "Machine")
   ```

2. **Connect to PostgreSQL**
   ```powershell
   psql -U postgres
   # Enter the password you set during installation
   ```

3. **Create Database and User**
   ```sql
   -- Create the database
   CREATE DATABASE ngo_donation_platform;
   
   -- Create application user with a strong password
   CREATE USER ngo_user WITH PASSWORD 'YourSecurePassword123!';
   
   -- Grant privileges
   GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
   
   -- Connect to the database
   \c ngo_donation_platform
   
   -- Grant schema privileges
   GRANT ALL ON SCHEMA public TO ngo_user;
   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ngo_user;
   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ngo_user;
   
   -- Verify
   \l  -- List databases
   \du -- List users
   
   -- Exit
   \q
   ```

### Method 2: Using pgAdmin (GUI)

1. **Open pgAdmin 4** (installed with PostgreSQL)
2. **Enter postgres password** when prompted
3. **Create User:**
   - Right-click "Login/Group Roles" → "Create" → "Login/Group Role"
   - General tab: Name = `ngo_user`
   - Definition tab: Password = `YourSecurePassword123!`
   - Privileges tab: Check "Can login?"
   - Click "Save"
4. **Create Database:**
   - Right-click "Databases" → "Create" → "Database"
   - Name: `ngo_donation_platform`
   - Owner: `ngo_user`
   - Click "Save"

---

## Step 3: Update Configuration Files

### Update .env File

Replace the placeholder credentials with your actual credentials:

```bash
# Current (placeholder):
DATABASE_URL=postgresql://user:password@localhost:5432/ngo_donation_platform

# Update to (use your actual password):
DATABASE_URL=postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

**Full .env example:**
```bash
# Database Configuration
DATABASE_URL=postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=5

# Keep all other settings as they are...
```

### Update alembic.ini File

Find the line with `sqlalchemy.url` and update it:

```ini
# Current:
sqlalchemy.url = sqlite:///./ngo_donation.db

# Change to (use your actual password):
sqlalchemy.url = postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

---

## Step 4: Validate PostgreSQL Connection

Run the validation script to ensure everything is set up correctly:

```powershell
python scripts/validate_postgres_connection.py
```

**Expected Output:**
```
✓ PASS | PostgreSQL Installed
✓ PASS | Database URL Format
✓ PASS | PostgreSQL Connection
✓ PASS | Database Access
✓ PASS | Existing Tables Check
✓ PASS | Basic Operations
✓ PASS | Performance Settings

✓ ALL CHECKS PASSED
PostgreSQL is ready for migration!
```

**If any checks fail:**
- Read the error messages carefully
- Check the troubleshooting section below
- Verify your username/password
- Ensure PostgreSQL service is running

---

## Step 5: Run Database Migrations

Create the database schema (all 13 tables):

```powershell
alembic upgrade head
```

**Expected Output:**
```
INFO  [alembic.runtime.migration] Running upgrade -> 001_initial_schema
INFO  [alembic.runtime.migration] Running upgrade 001 -> 002_add_ngos
...
INFO  [alembic.runtime.migration] Running upgrade 007 -> 008_add_scheduling_features
```

This creates all tables with proper structure, indexes, and constraints.

---

## Step 6: Migrate Data from SQLite

Run the data migration script:

```powershell
python scripts/migrate_sqlite_to_postgres.py
```

**What it does:**
1. ✅ Backs up your SQLite database
2. ✅ Analyzes source data
3. ✅ Migrates all 13 tables in correct order
4. ✅ Preserves encrypted PII fields
5. ✅ Maintains all relationships
6. ✅ Updates PostgreSQL sequences
7. ✅ Verifies row counts

**Expected Output:**
```
Analyzing SQLite database...
Found 150 donors, 45 ngos, 320 donations...

Migrating data...
✓ Migrated donors: 150 rows
✓ Migrated ngos: 45 rows
✓ Migrated donations: 320 rows
...

Migration completed successfully!
```

---

## Step 7: Validate Migration

Run comprehensive validation tests:

```powershell
python scripts/validate_migration.py
```

**Tests performed:**
1. ✅ Table row counts match
2. ✅ Foreign key integrity
3. ✅ Encrypted fields work
4. ✅ Timestamps preserved
5. ✅ JSON fields intact
6. ✅ Enum values valid
7. ✅ Indexes created
8. ✅ Queries working
9. ✅ Application can start

**Expected Output:**
```
✓ PASS | Table Counts
✓ PASS | Foreign Key Integrity
✓ PASS | Encrypted Fields
✓ PASS | Timestamps
✓ PASS | JSON Fields
✓ PASS | Enum Values
✓ PASS | Indexes
✓ PASS | Query Operations
✓ PASS | Application Startup

✓ ALL VALIDATION TESTS PASSED
Migration successful!
```

---

## Step 8: Test Your Application

Start your application and test key features:

```powershell
# Start the server
python -m uvicorn src.main:app --reload
```

**Test these features:**
- [ ] Login as donor
- [ ] Create a donation
- [ ] View donation history
- [ ] Create recurring donation
- [ ] View scheduled donations
- [ ] Generate receipt
- [ ] Search NGOs
- [ ] Admin functions

---

## Automated Migration (All Steps at Once)

If you prefer to run everything automatically:

```powershell
.\migrate_to_postgres.ps1
```

This script runs all steps 4-7 automatically.

---

## Troubleshooting

### Issue: "psql: command not found"

**Solution:** Add PostgreSQL to PATH

```powershell
# Run as Administrator
$env:Path += ";C:\Program Files\PostgreSQL\16\bin"
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Program Files\PostgreSQL\16\bin", "Machine")

# Restart PowerShell
```

### Issue: "Connection refused"

**Solution:** Check if PostgreSQL is running

```powershell
# Check service status
Get-Service postgresql*

# Start if stopped
Start-Service postgresql-x64-16

# Check if port 5432 is listening
netstat -ano | findstr :5432
```

### Issue: "password authentication failed"

**Solutions:**
1. Verify password is correct in .env and alembic.ini
2. Check pg_hba.conf authentication method:
   ```
   File: C:\Program Files\PostgreSQL\16\data\pg_hba.conf
   
   Should have:
   host    all             all             127.0.0.1/32            scram-sha-256
   ```
3. Restart PostgreSQL after changes:
   ```powershell
   Restart-Service postgresql-x64-16
   ```

### Issue: "database does not exist"

**Solution:** Create the database

```sql
psql -U postgres
CREATE DATABASE ngo_donation_platform;
\q
```

### Issue: "permission denied"

**Solution:** Grant proper privileges

```sql
psql -U postgres -d ngo_donation_platform
GRANT ALL ON SCHEMA public TO ngo_user;
GRANT ALL ON ALL TABLES IN SCHEMA public TO ngo_user;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO ngo_user;
\q
```

### Issue: "role does not exist"

**Solution:** Create the user

```sql
psql -U postgres
CREATE USER ngo_user WITH PASSWORD 'YourPassword';
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
\q
```

---

## Rollback Plan

If something goes wrong, you can easily rollback:

```powershell
# 1. Restore original .env
copy .env.sqlite.backup .env

# 2. Your SQLite database is untouched
# Original: ngo_donation.db
# Backup: ngo_donation.db.backup.YYYYMMDD_HHMMSS

# 3. Restart your application
# It will use SQLite again
```

---

## Security Best Practices

### 1. Use Strong Passwords

✅ **Good password:**
```
YourSecurePassword123!
Ng0D0n@ti0nPlatf0rm!
S3cur3P@ssw0rd#2024
```

✗ **Bad password:**
```
password
123456
postgres
```

### 2. Don't Commit Credentials

```powershell
# Ensure .env is in .gitignore
echo ".env" >> .gitignore

# Make .env read-only
attrib +r .env
```

### 3. Use Application User (Not postgres)

✅ Use: `ngo_user` (limited privileges)  
✗ Don't use: `postgres` (superuser)

### 4. Backup Regularly

```powershell
# Backup PostgreSQL database
pg_dump -U ngo_user -d ngo_donation_platform -F c -f backup.dump

# Restore if needed
pg_restore -U ngo_user -d ngo_donation_platform backup.dump
```

---

## Quick Reference Commands

```powershell
# Check PostgreSQL service
Get-Service postgresql*

# Start PostgreSQL
Start-Service postgresql-x64-16

# Stop PostgreSQL
Stop-Service postgresql-x64-16

# Connect to database
psql -U ngo_user -d ngo_donation_platform

# List databases
psql -U postgres -c "\l"

# List users
psql -U postgres -c "\du"

# Check database size
psql -U ngo_user -d ngo_donation_platform -c "SELECT pg_size_pretty(pg_database_size('ngo_donation_platform'));"

# Check active connections
psql -U ngo_user -d ngo_donation_platform -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'ngo_donation_platform';"
```

---

## Checklist

Use this checklist to track your progress:

- [ ] PostgreSQL 16 installed
- [ ] PostgreSQL service running
- [ ] postgres superuser password set
- [ ] Database `ngo_donation_platform` created
- [ ] User `ngo_user` created with password
- [ ] Privileges granted to `ngo_user`
- [ ] .env file updated with actual credentials
- [ ] alembic.ini updated with actual credentials
- [ ] Connection validation passed
- [ ] Database migrations completed (alembic upgrade head)
- [ ] Data migration completed
- [ ] Migration validation passed
- [ ] Application tested and working
- [ ] Backups created

---

## Next Steps After Migration

1. **Monitor Performance**
   - Watch query performance
   - Check connection pool usage
   - Monitor database size

2. **Setup Automated Backups**
   - Schedule daily backups
   - Test restore procedures
   - Store backups securely

3. **Optimize Configuration**
   - Tune PostgreSQL settings
   - Adjust connection pool size
   - Configure logging

4. **Plan for Scaling**
   - Consider read replicas
   - Plan for high availability
   - Implement monitoring

---

## Support

If you encounter issues:

1. Check PostgreSQL logs:
   ```
   C:\Program Files\PostgreSQL\16\data\log\
   ```

2. Review error messages carefully

3. Consult documentation:
   - `POSTGRES_MIGRATION_GUIDE.md` - Detailed guide
   - `POSTGRES_USER_SETUP.md` - User setup help
   - `MIGRATION_CHECKLIST.md` - Step-by-step checklist

4. Test connection manually:
   ```powershell
   psql -U ngo_user -d ngo_donation_platform
   ```

---

**Ready to start? Begin with Step 1: Install PostgreSQL**
