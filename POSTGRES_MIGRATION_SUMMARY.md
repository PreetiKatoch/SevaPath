# PostgreSQL Migration - Quick Reference

## 🎯 Migration Process Overview

Your NGO Donation Platform is currently using **SQLite** and needs to migrate to **PostgreSQL** for production use.

---

## 📋 Prerequisites Checklist

- [ ] Windows system with administrator access
- [ ] Python virtual environment activated
- [ ] PostgreSQL 16 installed
- [ ] Backup of current SQLite database
- [ ] Updated .env file with PostgreSQL connection string

---

## 🚀 Quick Start (Automated)

### Option 1: Run Everything Automatically

```powershell
# Run the automated migration script
.\migrate_to_postgres.ps1
```

This script will:
1. ✅ Validate PostgreSQL connection
2. ✅ Run database migrations (create schema)
3. ✅ Migrate all data from SQLite
4. ✅ Validate the migration

---

## 📝 Manual Step-by-Step Process

### Step 1: Install PostgreSQL

**Using Official Installer:**
1. Download from: https://www.postgresql.org/download/windows/
2. Install PostgreSQL 16.x
3. Remember your postgres password!

**Using Chocolatey:**
```powershell
choco install postgresql16 -y
```

**Using Docker:**
```powershell
docker run --name ngo-postgres `
  -e POSTGRES_PASSWORD=your_password `
  -e POSTGRES_DB=ngo_donation_platform `
  -p 5432:5432 `
  -d postgres:16
```

### Step 2: Create Database

```powershell
# Connect to PostgreSQL
psql -U postgres
```

```sql
-- Create database and user
CREATE DATABASE ngo_donation_platform;
CREATE USER ngo_user WITH PASSWORD 'secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;

-- Connect and grant schema privileges
\c ngo_donation_platform
GRANT ALL ON SCHEMA public TO ngo_user;
\q
```

### Step 3: Update Configuration

**Update .env file:**
```bash
# Backup current .env
copy .env .env.sqlite.backup

# Update DATABASE_URL
DATABASE_URL=postgresql://ngo_user:secure_password_here@localhost:5432/ngo_donation_platform
```

**Update alembic.ini:**
```ini
# Change from:
sqlalchemy.url = sqlite:///./ngo_donation.db

# To:
sqlalchemy.url = postgresql://ngo_user:secure_password_here@localhost:5432/ngo_donation_platform
```

### Step 4: Validate Connection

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
```

### Step 5: Run Migrations

```powershell
# Create database schema
alembic upgrade head
```

This creates all 13 tables with proper structure.

### Step 6: Migrate Data

```powershell
python scripts/migrate_sqlite_to_postgres.py
```

**What it does:**
- ✅ Backs up SQLite database
- ✅ Analyzes source data
- ✅ Migrates all tables in correct order
- ✅ Preserves encrypted fields
- ✅ Maintains relationships
- ✅ Updates sequences
- ✅ Verifies row counts

### Step 7: Validate Migration

```powershell
python scripts/validate_migration.py
```

**Tests performed:**
1. ✅ Table row counts
2. ✅ Foreign key integrity
3. ✅ Encrypted field verification
4. ✅ Timestamp preservation
5. ✅ JSON field integrity
6. ✅ Enum field validation
7. ✅ Index verification
8. ✅ Basic query operations
9. ✅ Application startup

---

## 📊 What Gets Migrated

### All 13 Tables

1. **donors** - All donor accounts with encrypted PII
2. **ngos** - All NGO organizations
3. **donations** - All donation transactions
4. **recurring_donations** - All recurring donation configs
5. **scheduled_donations** - All scheduled donations
6. **campaigns** - All fundraising campaigns
7. **receipts** - All tax receipts
8. **fraud_alerts** - All fraud detection events
9. **rating_history** - All NGO rating history
10. **audit_logs** - All audit trail records
11. **api_keys** - All API integration keys
12. **webhooks** - All webhook configurations
13. **webhook_deliveries** - All webhook delivery logs

### Data Preserved

✅ **Encrypted Fields** - PAN, Aadhaar, email, phone remain encrypted  
✅ **Passwords** - All password hashes preserved  
✅ **Timestamps** - All created_at/updated_at preserved  
✅ **Relationships** - All foreign keys maintained  
✅ **JSON Data** - All JSON fields intact  
✅ **Enums** - All enum values preserved  

---

## 🔍 Validation Checks

### Connection Validation
- PostgreSQL installed and running
- Database accessible
- User has proper privileges
- Can create/read/write tables

### Data Validation
- Row counts match between SQLite and PostgreSQL
- No orphaned foreign key references
- Encrypted fields still encrypted and decryptable
- Timestamps preserved correctly
- JSON fields intact
- Enum values valid
- Indexes created
- Basic queries working
- Application can start

---

## 🔄 Rollback Plan

If something goes wrong:

```powershell
# 1. Restore original .env
copy .env.sqlite.backup .env

# 2. Your SQLite database is untouched
# Original: ngo_donation.db
# Backup: ngo_donation.db.backup.YYYYMMDD_HHMMSS
```

---

## ⚡ Performance Benefits

| Metric | SQLite | PostgreSQL |
|--------|--------|------------|
| Concurrent Users | Limited | Excellent |
| Write Performance | Moderate | High |
| Read Performance | Good | Excellent |
| Locking | Table-level | Row-level |
| Max Database Size | ~140 TB | Unlimited |
| Production Ready | No | Yes |
| Replication | No | Yes |
| Full-text Search | Limited | Advanced |

---

## 🛠️ Troubleshooting

### "Connection Refused"
```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# Start if stopped
Start-Service postgresql-x64-16
```

### "Authentication Failed"
- Verify username/password in .env
- Check pg_hba.conf authentication method
- Ensure user has proper privileges

### "Permission Denied"
```sql
-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
GRANT ALL ON SCHEMA public TO ngo_user;
GRANT ALL ON ALL TABLES IN SCHEMA public TO ngo_user;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO ngo_user;
```

### "Port Already in Use"
```powershell
# Check what's using port 5432
netstat -ano | findstr :5432
```

---

## 📦 Files Created

### Migration Scripts
- `scripts/validate_postgres_connection.py` - Connection validation
- `scripts/migrate_sqlite_to_postgres.py` - Data migration
- `scripts/validate_migration.py` - Migration validation
- `migrate_to_postgres.ps1` - Automated migration script

### Documentation
- `POSTGRES_MIGRATION_GUIDE.md` - Detailed guide
- `POSTGRES_MIGRATION_SUMMARY.md` - This file

### Backups
- `.env.sqlite.backup` - Original .env file
- `ngo_donation.db.backup.YYYYMMDD_HHMMSS` - SQLite backup

---

## ✅ Post-Migration Checklist

- [ ] All validation tests passed
- [ ] Application starts successfully
- [ ] Can login as donor
- [ ] Can create donation
- [ ] Can view donation history
- [ ] Recurring donations working
- [ ] Scheduled donations working
- [ ] Receipts generating correctly
- [ ] NGO search working
- [ ] Admin functions working
- [ ] API endpoints responding
- [ ] Webhooks functioning

---

## 🔐 Security Notes

1. **Encrypted Data**: All PII remains encrypted during migration
2. **Passwords**: Password hashes are migrated as-is (secure)
3. **Connection String**: Keep PostgreSQL credentials secure
4. **Backups**: Encrypt PostgreSQL backups
5. **Access Control**: Use strong PostgreSQL passwords

---

## 📈 Monitoring

### Check Database Size
```sql
SELECT pg_size_pretty(pg_database_size('ngo_donation_platform'));
```

### Check Active Connections
```sql
SELECT count(*) FROM pg_stat_activity 
WHERE datname = 'ngo_donation_platform';
```

### Check Table Sizes
```sql
SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

---

## 🎓 Next Steps

1. **Test Thoroughly** - Test all application features
2. **Monitor Performance** - Watch PostgreSQL metrics
3. **Setup Backups** - Implement automated PostgreSQL backups
4. **Optimize Queries** - Use EXPLAIN ANALYZE for slow queries
5. **Configure Pooling** - Tune connection pool settings
6. **Enable Logging** - Configure PostgreSQL logging
7. **Plan Scaling** - Consider replication for high availability

---

## 📞 Support Resources

- **PostgreSQL Docs**: https://www.postgresql.org/docs/
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **Alembic Docs**: https://alembic.sqlalchemy.org/
- **FastAPI Docs**: https://fastapi.tiangolo.com/

---

## 🎉 Success Criteria

Migration is successful when:

✅ All validation tests pass  
✅ Application starts without errors  
✅ All features work correctly  
✅ Data integrity verified  
✅ Performance is acceptable  
✅ Backups are in place  

---

**Ready to migrate? Run: `.\migrate_to_postgres.ps1`**
