# PostgreSQL Migration Checklist

## Pre-Migration

- [ ] **Backup SQLite database**
  ```powershell
  copy ngo_donation.db ngo_donation.db.manual_backup
  ```

- [ ] **Backup .env file**
  ```powershell
  copy .env .env.manual_backup
  ```

- [ ] **Stop application** (if running)
  ```powershell
  # Stop any running instances
  ```

- [ ] **Verify Python environment**
  ```powershell
  python --version  # Should be 3.11+
  pip list | findstr psycopg2  # Should show psycopg2-binary
  ```

---

## PostgreSQL Installation

- [ ] **Install PostgreSQL 16**
  - [ ] Downloaded installer
  - [ ] Installed successfully
  - [ ] Noted postgres password
  - [ ] Service is running

- [ ] **Verify installation**
  ```powershell
  Get-Service postgresql*  # Should show "Running"
  psql --version  # Should show PostgreSQL 16.x
  ```

---

## Database Setup

- [ ] **Create database**
  ```sql
  CREATE DATABASE ngo_donation_platform;
  ```

- [ ] **Create user**
  ```sql
  CREATE USER ngo_user WITH PASSWORD 'your_secure_password';
  ```

- [ ] **Grant privileges**
  ```sql
  GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
  \c ngo_donation_platform
  GRANT ALL ON SCHEMA public TO ngo_user;
  ```

- [ ] **Test connection**
  ```powershell
  psql -U ngo_user -d ngo_donation_platform
  ```

---

## Configuration Update

- [ ] **Update .env file**
  - [ ] Changed DATABASE_URL to PostgreSQL
  - [ ] Format: `postgresql://ngo_user:password@localhost:5432/ngo_donation_platform`
  - [ ] Saved file

- [ ] **Update alembic.ini**
  - [ ] Changed sqlalchemy.url to PostgreSQL
  - [ ] Saved file

- [ ] **Verify configuration**
  ```powershell
  python -c "from src.config import settings; print(settings.database_url)"
  ```

---

## Validation

- [ ] **Run connection validation**
  ```powershell
  python scripts/validate_postgres_connection.py
  ```
  
  Expected results:
  - [ ] ✓ PostgreSQL Installed
  - [ ] ✓ Database URL Format
  - [ ] ✓ PostgreSQL Connection
  - [ ] ✓ Database Access
  - [ ] ✓ Existing Tables Check
  - [ ] ✓ Basic Operations
  - [ ] ✓ Performance Settings

---

## Schema Migration

- [ ] **Run Alembic migrations**
  ```powershell
  alembic upgrade head
  ```

- [ ] **Verify tables created**
  ```sql
  \dt  -- Should show 13 tables
  ```

- [ ] **Check table structure**
  ```sql
  \d donors  -- Should show all columns
  ```

---

## Data Migration

- [ ] **Run data migration script**
  ```powershell
  python scripts/migrate_sqlite_to_postgres.py
  ```

- [ ] **Confirm migration**
  - [ ] Backup created
  - [ ] All tables analyzed
  - [ ] Data migrated
  - [ ] Sequences updated
  - [ ] Row counts verified

- [ ] **Check migration output**
  - [ ] No errors reported
  - [ ] All row counts match
  - [ ] Total rows migrated shown

---

## Validation Testing

- [ ] **Run validation script**
  ```powershell
  python scripts/validate_migration.py
  ```

- [ ] **All tests passed**
  - [ ] ✓ Table Row Counts
  - [ ] ✓ Foreign Key Integrity
  - [ ] ✓ Encrypted Fields
  - [ ] ✓ Timestamp Preservation
  - [ ] ✓ JSON Field Integrity
  - [ ] ✓ Enum Field Validation
  - [ ] ✓ Index Verification
  - [ ] ✓ Basic Query Operations
  - [ ] ✓ Application Startup

---

## Application Testing

- [ ] **Start application**
  ```powershell
  python src/main.py
  ```

- [ ] **Test donor features**
  - [ ] Registration works
  - [ ] Login works
  - [ ] Dashboard loads
  - [ ] Can view donation history
  - [ ] Can create new donation
  - [ ] Receipts accessible

- [ ] **Test recurring donations**
  - [ ] Can view recurring donations
  - [ ] Can edit recurring donation
  - [ ] Can cancel recurring donation
  - [ ] Next payment date correct

- [ ] **Test scheduled donations**
  - [ ] Can view scheduled donations
  - [ ] Can create scheduled donation
  - [ ] Can cancel scheduled donation

- [ ] **Test NGO features**
  - [ ] NGO search works
  - [ ] NGO details load
  - [ ] Ratings display correctly
  - [ ] Campaigns visible

- [ ] **Test API endpoints**
  - [ ] /api/donations responds
  - [ ] /api/recurring responds
  - [ ] /api/scheduled responds
  - [ ] /api/receipts responds

- [ ] **Test admin features**
  - [ ] Can access admin panel
  - [ ] Can view analytics
  - [ ] Can manage NGOs

---

## Performance Check

- [ ] **Check query performance**
  ```sql
  EXPLAIN ANALYZE SELECT * FROM donations LIMIT 100;
  ```

- [ ] **Check connection pool**
  ```sql
  SELECT count(*) FROM pg_stat_activity;
  ```

- [ ] **Check database size**
  ```sql
  SELECT pg_size_pretty(pg_database_size('ngo_donation_platform'));
  ```

- [ ] **Monitor application logs**
  - [ ] No database errors
  - [ ] Queries executing normally
  - [ ] Response times acceptable

---

## Security Verification

- [ ] **Encrypted fields working**
  - [ ] PAN decrypts correctly
  - [ ] Aadhaar decrypts correctly
  - [ ] Email decrypts correctly
  - [ ] Phone decrypts correctly

- [ ] **Authentication working**
  - [ ] Login with correct password works
  - [ ] Login with wrong password fails
  - [ ] JWT tokens generated
  - [ ] Protected routes secured

- [ ] **Database security**
  - [ ] PostgreSQL password is strong
  - [ ] User has minimal required privileges
  - [ ] Connection string not exposed

---

## Backup Setup

- [ ] **Create backup script**
  ```powershell
  # Create automated backup script
  ```

- [ ] **Test backup**
  ```powershell
  pg_dump -U ngo_user ngo_donation_platform > test_backup.sql
  ```

- [ ] **Test restore**
  ```powershell
  # Test on a different database
  createdb test_restore
  psql -U ngo_user test_restore < test_backup.sql
  ```

- [ ] **Schedule automated backups**
  - [ ] Daily backups configured
  - [ ] Backup retention policy set
  - [ ] Backup location secured

---

## Documentation

- [ ] **Update deployment docs**
  - [ ] PostgreSQL connection string documented
  - [ ] Backup procedures documented
  - [ ] Restore procedures documented

- [ ] **Update README**
  - [ ] Database requirements updated
  - [ ] Setup instructions updated

- [ ] **Team notification**
  - [ ] Team informed of migration
  - [ ] New connection details shared (securely)
  - [ ] Backup locations shared

---

## Cleanup

- [ ] **Keep SQLite backup**
  - [ ] Original: ngo_donation.db
  - [ ] Backup: ngo_donation.db.backup.*
  - [ ] Manual backup: ngo_donation.db.manual_backup

- [ ] **Keep .env backup**
  - [ ] .env.sqlite.backup
  - [ ] .env.manual_backup

- [ ] **Archive migration logs**
  - [ ] Save validation output
  - [ ] Save migration output
  - [ ] Save test results

---

## Post-Migration Monitoring

### Day 1
- [ ] Monitor application logs
- [ ] Check PostgreSQL logs
- [ ] Monitor query performance
- [ ] Check error rates
- [ ] Verify backups running

### Week 1
- [ ] Review performance metrics
- [ ] Check database growth
- [ ] Optimize slow queries
- [ ] Tune PostgreSQL settings
- [ ] Verify backup integrity

### Month 1
- [ ] Performance review
- [ ] Capacity planning
- [ ] Security audit
- [ ] Backup testing
- [ ] Documentation review

---

## Rollback Plan (If Needed)

- [ ] **Stop application**
- [ ] **Restore .env**
  ```powershell
  copy .env.sqlite.backup .env
  ```
- [ ] **Verify SQLite database intact**
- [ ] **Restart application**
- [ ] **Test functionality**
- [ ] **Document issues encountered**

---

## Success Criteria

✅ All validation tests pass  
✅ Application starts without errors  
✅ All features work correctly  
✅ No data loss  
✅ Performance acceptable  
✅ Backups configured  
✅ Team trained  
✅ Documentation updated  

---

## Sign-Off

- [ ] **Technical Lead Approval**
  - Name: _______________
  - Date: _______________
  - Signature: _______________

- [ ] **Database Admin Approval**
  - Name: _______________
  - Date: _______________
  - Signature: _______________

- [ ] **Project Manager Approval**
  - Name: _______________
  - Date: _______________
  - Signature: _______________

---

**Migration Date**: _______________  
**Completed By**: _______________  
**Duration**: _______________  
**Issues Encountered**: _______________  
**Resolution**: _______________  

---

## Quick Commands Reference

```powershell
# Validate connection
python scripts/validate_postgres_connection.py

# Run migrations
alembic upgrade head

# Migrate data
python scripts/migrate_sqlite_to_postgres.py

# Validate migration
python scripts/validate_migration.py

# Start application
python src/main.py

# Create backup
pg_dump -U ngo_user ngo_donation_platform > backup.sql

# Check PostgreSQL status
Get-Service postgresql*

# Connect to database
psql -U ngo_user -d ngo_donation_platform
```
