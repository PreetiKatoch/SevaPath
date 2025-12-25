# PostgreSQL Migration Guide

## Overview

This guide walks through migrating your NGO Donation Platform from SQLite to PostgreSQL.

## Prerequisites

- Windows system
- Administrator access
- Existing SQLite database with data
- Python environment activated

---

## Step 1: Install PostgreSQL on Windows

### Option A: Using Official Installer (Recommended)

1. **Download PostgreSQL**
   - Visit: https://www.postgresql.org/download/windows/
   - Download PostgreSQL 16.x installer
   - Run the installer

2. **Installation Settings**
   ```
   Port: 5432 (default)
   Superuser: postgres
   Password: [Choose a strong password]
   Locale: English, United States
   ```

3. **Verify Installation**
   ```powershell
   # Check PostgreSQL service is running
   Get-Service -Name postgresql*
   
   # Should show "Running" status
   ```

### Option B: Using Chocolatey

```powershell
# Install Chocolatey if not installed
# Run as Administrator
choco install postgresql16 -y

# Start PostgreSQL service
Start-Service postgresql-x64-16
```

### Option C: Using Docker (Alternative)

```powershell
# Pull PostgreSQL image
docker pull postgres:16

# Run PostgreSQL container
docker run --name ngo-postgres `
  -e POSTGRES_PASSWORD=your_password `
  -e POSTGRES_DB=ngo_donation_platform `
  -p 5432:5432 `
  -d postgres:16
```

---

## Step 2: Create Database and User

### Using psql Command Line

```powershell
# Connect to PostgreSQL as postgres user
psql -U postgres

# In psql prompt:
```

```sql
-- Create database
CREATE DATABASE ngo_donation_platform;

-- Create user
CREATE USER ngo_user WITH PASSWORD 'secure_password_here';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;

-- Connect to the database
\c ngo_donation_platform

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO ngo_user;

-- Exit
\q
```

### Using pgAdmin (GUI)

1. Open pgAdmin
2. Right-click "Databases" → "Create" → "Database"
3. Name: `ngo_donation_platform`
4. Owner: `postgres`
5. Save

---

## Step 3: Update Configuration

### Update .env File

```bash
# Backup current .env
copy .env .env.sqlite.backup

# Update DATABASE_URL
DATABASE_URL=postgresql://ngo_user:secure_password_here@localhost:5432/ngo_donation_platform
```

### Update alembic.ini

```ini
# Change this line:
sqlalchemy.url = sqlite:///./ngo_donation.db

# To:
sqlalchemy.url = postgresql://ngo_user:secure_password_here@localhost:5432/ngo_donation_platform
```

---

## Step 4: Verify PostgreSQL Connection

Run the validation script (created next).

---

## Step 5: Run Database Migrations

```powershell
# Run Alembic migrations to create schema
alembic upgrade head
```

---

## Step 6: Migrate Data from SQLite to PostgreSQL

Use the migration script (created next).

---

## Step 7: Validate Migration

Run the validation script to ensure all data migrated correctly.

---

## Step 8: Update Application

The application will automatically use PostgreSQL based on the DATABASE_URL in .env.

---

## Rollback Plan

If something goes wrong:

1. **Restore .env**
   ```powershell
   copy .env.sqlite.backup .env
   ```

2. **Your SQLite database is untouched**
   - Original file: `ngo_donation.db`
   - Backup created: `ngo_donation.db.backup`

---

## Performance Tuning (Optional)

### PostgreSQL Configuration

Edit `postgresql.conf` (usually in `C:\Program Files\PostgreSQL\16\data\`):

```ini
# Memory Settings
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
work_mem = 16MB

# Connection Settings
max_connections = 100

# Query Planning
random_page_cost = 1.1
effective_io_concurrency = 200
```

Restart PostgreSQL after changes:
```powershell
Restart-Service postgresql-x64-16
```

---

## Monitoring

### Check Database Size

```sql
SELECT pg_size_pretty(pg_database_size('ngo_donation_platform'));
```

### Check Table Sizes

```sql
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Check Active Connections

```sql
SELECT count(*) FROM pg_stat_activity 
WHERE datname = 'ngo_donation_platform';
```

---

## Troubleshooting

### Connection Refused

```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# Start if stopped
Start-Service postgresql-x64-16
```

### Authentication Failed

- Verify username/password in .env
- Check `pg_hba.conf` for authentication method
- Default should be `md5` or `scram-sha-256`

### Port Already in Use

```powershell
# Check what's using port 5432
netstat -ano | findstr :5432

# Change port in postgresql.conf if needed
```

### Permission Denied

```sql
-- Grant all privileges again
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
GRANT ALL ON SCHEMA public TO ngo_user;
GRANT ALL ON ALL TABLES IN SCHEMA public TO ngo_user;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO ngo_user;
```

---

## Next Steps

1. Run `python scripts/validate_postgres_connection.py`
2. Run `python scripts/migrate_sqlite_to_postgres.py`
3. Run `python scripts/validate_migration.py`
4. Test application thoroughly
5. Update backup procedures for PostgreSQL

---

## Backup Strategy

### Automated Backups

```powershell
# Create backup script
$env:PGPASSWORD="your_password"
pg_dump -U ngo_user -h localhost ngo_donation_platform > backup_$(Get-Date -Format "yyyyMMdd_HHmmss").sql
```

### Restore from Backup

```powershell
$env:PGPASSWORD="your_password"
psql -U ngo_user -h localhost ngo_donation_platform < backup_file.sql
```

---

## Benefits of PostgreSQL

✅ **Better Performance** - Handles concurrent connections better  
✅ **ACID Compliance** - Full transaction support  
✅ **Advanced Features** - JSON, full-text search, etc.  
✅ **Scalability** - Can handle millions of records  
✅ **Production Ready** - Industry standard for production  
✅ **Better Locking** - Row-level locking vs table-level  
✅ **Replication** - Built-in replication support  

---

## Important Notes

1. **Encrypted Data**: PII fields will remain encrypted during migration
2. **Passwords**: Password hashes will be migrated as-is
3. **Timestamps**: All timestamps will be preserved
4. **Foreign Keys**: All relationships will be maintained
5. **Indexes**: Will be recreated by Alembic migrations

---

## Support

If you encounter issues:
1. Check PostgreSQL logs: `C:\Program Files\PostgreSQL\16\data\log\`
2. Check application logs
3. Verify .env configuration
4. Ensure PostgreSQL service is running
