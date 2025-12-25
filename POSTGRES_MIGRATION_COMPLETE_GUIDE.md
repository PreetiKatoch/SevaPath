# PostgreSQL Migration - Complete Guide

## 🎯 Overview

This guide will help you migrate your NGO Donation Platform from **SQLite** to **PostgreSQL** for production use.

---

## 📚 Documentation Structure

We've created comprehensive documentation to guide you through the migration:

### 1. **POSTGRES_SETUP_INSTRUCTIONS.md** ⭐ START HERE
   - **Purpose**: Step-by-step instructions for complete migration
   - **Audience**: Anyone performing the migration
   - **Content**: 8 detailed steps from installation to testing
   - **Use when**: You're ready to start the migration process

### 2. **POSTGRES_MIGRATION_GUIDE.md**
   - **Purpose**: Detailed technical guide with troubleshooting
   - **Audience**: Technical users who want deep understanding
   - **Content**: Installation options, configuration details, advanced topics
   - **Use when**: You need detailed technical information

### 3. **POSTGRES_USER_SETUP.md**
   - **Purpose**: Comprehensive guide for setting up PostgreSQL users
   - **Audience**: Users who need help with PostgreSQL authentication
   - **Content**: 4 methods for creating users, password management, security
   - **Use when**: You're stuck on user/password setup

### 4. **POSTGRES_MIGRATION_SUMMARY.md**
   - **Purpose**: Quick reference and overview
   - **Audience**: Users who want a quick overview
   - **Content**: Checklists, quick commands, troubleshooting
   - **Use when**: You need a quick reference

### 5. **MIGRATION_CHECKLIST.md**
   - **Purpose**: Detailed checklist for tracking progress
   - **Audience**: Project managers and systematic users
   - **Content**: Pre-migration, migration, post-migration checklists
   - **Use when**: You want to track your progress systematically

---

## 🚀 Quick Start (3 Options)

### Option 1: Automated Migration (Easiest)

```powershell
# 1. Check current status
.\check_migration_status.ps1

# 2. Follow the instructions to install PostgreSQL and create database

# 3. Run automated migration
.\migrate_to_postgres.ps1
```

### Option 2: Step-by-Step (Recommended)

```powershell
# 1. Check status
.\check_migration_status.ps1

# 2. Follow POSTGRES_SETUP_INSTRUCTIONS.md
# Complete all 8 steps

# 3. Test your application
python -m uvicorn src.main:app --reload
```

### Option 3: Manual (For Advanced Users)

```powershell
# 1. Install PostgreSQL
# 2. Create database and user
# 3. Update .env and alembic.ini
# 4. python scripts/validate_postgres_connection.py
# 5. alembic upgrade head
# 6. python scripts/migrate_sqlite_to_postgres.py
# 7. python scripts/validate_migration.py
```

---

## 📋 Current Status

### ✅ Completed

- [x] Migration scripts created
- [x] Documentation prepared
- [x] Configuration files updated with placeholders
- [x] Validation scripts ready
- [x] Automated migration script ready
- [x] Status checker script created

### ⏳ Pending (Your Action Required)

- [ ] Install PostgreSQL 16
- [ ] Create database: `ngo_donation_platform`
- [ ] Create user: `ngo_user` with password
- [ ] Update .env with actual credentials
- [ ] Update alembic.ini with actual credentials
- [ ] Run validation
- [ ] Run migrations
- [ ] Migrate data
- [ ] Test application

---

## 🛠️ Tools and Scripts

### Status Checker
```powershell
.\check_migration_status.ps1
```
**What it does:**
- Checks if PostgreSQL is installed
- Verifies configuration files
- Checks Python environment
- Lists missing prerequisites
- Provides next steps

### Validation Script
```powershell
python scripts/validate_postgres_connection.py
```
**What it does:**
- Tests PostgreSQL connection
- Verifies database access
- Checks user privileges
- Tests basic operations
- Validates performance settings

### Migration Script
```powershell
python scripts/migrate_sqlite_to_postgres.py
```
**What it does:**
- Backs up SQLite database
- Migrates all 13 tables
- Preserves encrypted data
- Maintains relationships
- Updates sequences
- Verifies row counts

### Validation Script
```powershell
python scripts/validate_migration.py
```
**What it does:**
- Validates table counts
- Checks foreign keys
- Tests encrypted fields
- Verifies timestamps
- Tests JSON fields
- Validates enums
- Checks indexes
- Tests queries
- Validates app startup

### Automated Migration
```powershell
.\migrate_to_postgres.ps1
```
**What it does:**
- Runs all scripts in sequence
- Validates connection
- Runs migrations
- Migrates data
- Validates migration
- Provides summary

---

## 📊 What Gets Migrated

### All 13 Tables

| Table | Description | Rows (Example) |
|-------|-------------|----------------|
| donors | Donor accounts with encrypted PII | ~150 |
| ngos | NGO organizations | ~45 |
| donations | Donation transactions | ~320 |
| recurring_donations | Recurring donation configs | ~25 |
| scheduled_donations | Scheduled donations | ~50 |
| campaigns | Fundraising campaigns | ~10 |
| receipts | Tax receipts | ~280 |
| fraud_alerts | Fraud detection events | ~5 |
| rating_history | NGO rating history | ~100 |
| audit_logs | Audit trail records | ~500 |
| api_keys | API integration keys | ~3 |
| webhooks | Webhook configurations | ~2 |
| webhook_deliveries | Webhook delivery logs | ~50 |

### Data Integrity

✅ **Encrypted Fields** - PAN, Aadhaar, email, phone remain encrypted  
✅ **Passwords** - All bcrypt hashes preserved  
✅ **Timestamps** - All created_at/updated_at preserved  
✅ **Relationships** - All foreign keys maintained  
✅ **JSON Data** - All scheduling configs intact  
✅ **Enums** - All enum values preserved  

---

## 🔍 Configuration Files

### .env File

**Current state:**
```bash
DATABASE_URL=postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

**What you need to do:**
- Replace `YourSecurePassword123!` with your actual password
- Keep the username as `ngo_user` (or change if you used different name)

### alembic.ini File

**Current state:**
```ini
sqlalchemy.url = postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

**What you need to do:**
- Replace `YourSecurePassword123!` with your actual password
- Must match the credentials in .env file

---

## 🎯 Step-by-Step Workflow

### Phase 1: Preparation (15-30 minutes)

1. **Check current status**
   ```powershell
   .\check_migration_status.ps1
   ```

2. **Install PostgreSQL 16**
   - Download from: https://www.postgresql.org/download/windows/
   - Run installer
   - Set postgres password (write it down!)
   - Complete installation

3. **Verify installation**
   ```powershell
   Get-Service postgresql*
   # Should show "Running"
   ```

### Phase 2: Database Setup (10-15 minutes)

4. **Add PostgreSQL to PATH**
   ```powershell
   $env:Path += ";C:\Program Files\PostgreSQL\16\bin"
   ```

5. **Create database and user**
   ```powershell
   psql -U postgres
   ```
   ```sql
   CREATE DATABASE ngo_donation_platform;
   CREATE USER ngo_user WITH PASSWORD 'YourSecurePassword123!';
   GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
   \c ngo_donation_platform
   GRANT ALL ON SCHEMA public TO ngo_user;
   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ngo_user;
   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ngo_user;
   \q
   ```

6. **Update configuration files**
   - Edit `.env` - Replace password
   - Edit `alembic.ini` - Replace password

### Phase 3: Validation (5 minutes)

7. **Validate connection**
   ```powershell
   python scripts/validate_postgres_connection.py
   ```
   - All checks should pass
   - If any fail, fix issues before proceeding

### Phase 4: Migration (10-20 minutes)

8. **Run database migrations**
   ```powershell
   alembic upgrade head
   ```
   - Creates all 13 tables
   - Sets up indexes and constraints

9. **Migrate data**
   ```powershell
   python scripts/migrate_sqlite_to_postgres.py
   ```
   - Backs up SQLite database
   - Migrates all data
   - Preserves encryption and relationships

10. **Validate migration**
    ```powershell
    python scripts/validate_migration.py
    ```
    - All tests should pass
    - Verifies data integrity

### Phase 5: Testing (15-30 minutes)

11. **Start application**
    ```powershell
    python -m uvicorn src.main:app --reload
    ```

12. **Test key features**
    - [ ] Login as donor
    - [ ] Create donation
    - [ ] View donation history
    - [ ] Create recurring donation
    - [ ] View scheduled donations
    - [ ] Generate receipt
    - [ ] Search NGOs

---

## ⚡ Performance Benefits

| Feature | SQLite | PostgreSQL |
|---------|--------|------------|
| **Concurrent Users** | Limited (1 writer) | Unlimited |
| **Write Performance** | Moderate | High |
| **Read Performance** | Good | Excellent |
| **Locking** | Table-level | Row-level |
| **Max DB Size** | ~140 TB | Unlimited |
| **Production Ready** | No | Yes ✓ |
| **Replication** | No | Yes ✓ |
| **Full-text Search** | Limited | Advanced ✓ |
| **JSON Support** | Basic | Advanced ✓ |
| **Concurrent Writes** | No | Yes ✓ |

---

## 🔐 Security Considerations

### Password Security

✅ **Use strong passwords:**
- Minimum 12 characters
- Mix of uppercase, lowercase, numbers, symbols
- Example: `Ng0D0n@ti0nPlatf0rm!2024`

✗ **Avoid weak passwords:**
- password, 123456, postgres, admin

### Credential Management

✅ **Do:**
- Store credentials in .env file
- Add .env to .gitignore
- Use application user (ngo_user), not superuser (postgres)
- Make .env read-only: `attrib +r .env`

✗ **Don't:**
- Commit credentials to git
- Use superuser for application
- Share credentials in plain text
- Hardcode credentials in code

### Data Protection

✅ **Encrypted data:**
- PAN numbers remain encrypted
- Aadhaar numbers remain encrypted
- Email addresses remain encrypted
- Phone numbers remain encrypted

✅ **Password hashes:**
- All bcrypt hashes preserved
- No passwords stored in plain text

---

## 🔄 Rollback Plan

If something goes wrong, you can easily rollback:

### Immediate Rollback

```powershell
# 1. Stop your application

# 2. Restore original .env
copy .env.sqlite.backup .env

# 3. Restart application
python -m uvicorn src.main:app --reload

# Your SQLite database is untouched!
```

### Your Data is Safe

- **Original SQLite database**: `ngo_donation.db` (untouched)
- **Backup created**: `ngo_donation.db.backup.YYYYMMDD_HHMMSS`
- **Original .env**: `.env.sqlite.backup`

---

## 🐛 Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "psql: command not found" | Add PostgreSQL to PATH |
| "Connection refused" | Start PostgreSQL service |
| "Authentication failed" | Check username/password in .env |
| "Database does not exist" | Create database with CREATE DATABASE |
| "Permission denied" | Grant privileges to user |
| "Role does not exist" | Create user with CREATE USER |

### Quick Fixes

```powershell
# Check PostgreSQL service
Get-Service postgresql*

# Start PostgreSQL
Start-Service postgresql-x64-16

# Check port 5432
netstat -ano | findstr :5432

# Test connection
psql -U ngo_user -d ngo_donation_platform

# View logs
# C:\Program Files\PostgreSQL\16\data\log\
```

---

## 📞 Getting Help

### Documentation

1. **POSTGRES_SETUP_INSTRUCTIONS.md** - Start here
2. **POSTGRES_MIGRATION_GUIDE.md** - Detailed technical guide
3. **POSTGRES_USER_SETUP.md** - User/password help
4. **MIGRATION_CHECKLIST.md** - Track your progress

### Scripts

1. **check_migration_status.ps1** - Check current status
2. **validate_postgres_connection.py** - Test connection
3. **migrate_sqlite_to_postgres.py** - Migrate data
4. **validate_migration.py** - Validate migration
5. **migrate_to_postgres.ps1** - Automated migration

### Resources

- PostgreSQL Docs: https://www.postgresql.org/docs/
- SQLAlchemy Docs: https://docs.sqlalchemy.org/
- Alembic Docs: https://alembic.sqlalchemy.org/
- FastAPI Docs: https://fastapi.tiangolo.com/

---

## ✅ Success Checklist

Use this to verify your migration is complete:

### Installation
- [ ] PostgreSQL 16 installed
- [ ] PostgreSQL service running
- [ ] psql command available
- [ ] postgres password set

### Database Setup
- [ ] Database `ngo_donation_platform` created
- [ ] User `ngo_user` created
- [ ] Privileges granted to user
- [ ] Can connect with user

### Configuration
- [ ] .env updated with actual credentials
- [ ] alembic.ini updated with actual credentials
- [ ] Connection validation passed

### Migration
- [ ] Database schema created (alembic upgrade head)
- [ ] Data migrated successfully
- [ ] Migration validation passed
- [ ] All 13 tables migrated
- [ ] Row counts match

### Testing
- [ ] Application starts successfully
- [ ] Can login as donor
- [ ] Can create donation
- [ ] Can view donation history
- [ ] Recurring donations work
- [ ] Scheduled donations work
- [ ] Receipts generate correctly
- [ ] NGO search works
- [ ] All features tested

### Post-Migration
- [ ] Backups created
- [ ] Performance acceptable
- [ ] No errors in logs
- [ ] Team notified
- [ ] Documentation updated

---

## 🎉 Next Steps After Migration

### Immediate (Day 1)

1. **Monitor application**
   - Watch for errors
   - Check performance
   - Monitor database connections

2. **Test thoroughly**
   - Test all features
   - Test with real users
   - Monitor for issues

### Short-term (Week 1)

3. **Setup backups**
   ```powershell
   # Daily backup
   pg_dump -U ngo_user -d ngo_donation_platform -F c -f backup_$(Get-Date -Format 'yyyyMMdd').dump
   ```

4. **Monitor performance**
   - Query performance
   - Connection pool usage
   - Database size growth

### Long-term (Month 1)

5. **Optimize configuration**
   - Tune PostgreSQL settings
   - Adjust connection pool
   - Configure logging

6. **Plan for scaling**
   - Consider read replicas
   - Plan high availability
   - Implement monitoring

---

## 📈 Monitoring Commands

```powershell
# Database size
psql -U ngo_user -d ngo_donation_platform -c "SELECT pg_size_pretty(pg_database_size('ngo_donation_platform'));"

# Active connections
psql -U ngo_user -d ngo_donation_platform -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'ngo_donation_platform';"

# Table sizes
psql -U ngo_user -d ngo_donation_platform -c "SELECT tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size FROM pg_tables WHERE schemaname = 'public' ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"

# Slow queries
psql -U ngo_user -d ngo_donation_platform -c "SELECT query, calls, total_time, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"
```

---

## 🎯 Ready to Start?

### Option 1: Quick Check

```powershell
.\check_migration_status.ps1
```

### Option 2: Start Migration

Open **POSTGRES_SETUP_INSTRUCTIONS.md** and follow Step 1

### Option 3: Automated

```powershell
# After PostgreSQL is installed and configured
.\migrate_to_postgres.ps1
```

---

**Good luck with your migration! 🚀**

