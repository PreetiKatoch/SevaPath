# PostgreSQL User Setup Guide

## Complete Guide to Setting Up PostgreSQL Username and Password

---

## Method 1: During PostgreSQL Installation (Easiest)

### Step 1: Download PostgreSQL Installer

1. Go to: https://www.postgresql.org/download/windows/
2. Click "Download the installer"
3. Download PostgreSQL 16.x for Windows

### Step 2: Run Installer

1. Run the downloaded `.exe` file as Administrator
2. Click "Next" through the welcome screens

### Step 3: Set Password During Installation

**This is the most important step!**

1. When you reach the "Password" screen:
   - Enter a password for the `postgres` superuser
   - **Write this password down!** You'll need it later
   - Re-enter the password to confirm
   
   ```
   Recommended password format:
   - At least 12 characters
   - Mix of uppercase, lowercase, numbers, symbols
   - Example: MyP0stgr3s!2024
   ```

2. Click "Next"

### Step 4: Complete Installation

1. Port: Leave as `5432` (default)
2. Locale: Select your locale (e.g., "English, United States")
3. Click "Next" and "Finish"

### Step 5: Verify Installation

```powershell
# Check if PostgreSQL service is running
Get-Service postgresql*

# Should show:
# Status   Name               DisplayName
# ------   ----               -----------
# Running  postgresql-x64-16  postgresql-x64-16 - PostgreSQL Server 16
```

---

## Method 2: After Installation (If You Forgot Password)

### Option A: Reset postgres Password (Windows)

```powershell
# 1. Stop PostgreSQL service
Stop-Service postgresql-x64-16

# 2. Edit pg_hba.conf to allow passwordless login temporarily
# Location: C:\Program Files\PostgreSQL\16\data\pg_hba.conf

# Find this line:
# host    all             all             127.0.0.1/32            scram-sha-256

# Change to:
# host    all             all             127.0.0.1/32            trust

# 3. Start PostgreSQL service
Start-Service postgresql-x64-16

# 4. Connect without password
psql -U postgres

# 5. Change password
ALTER USER postgres WITH PASSWORD 'your_new_password';

# 6. Exit psql
\q

# 7. Revert pg_hba.conf back to scram-sha-256

# 8. Restart PostgreSQL
Restart-Service postgresql-x64-16
```

### Option B: Reinstall PostgreSQL

If you can't access PostgreSQL at all:

1. Uninstall PostgreSQL from Control Panel
2. Delete `C:\Program Files\PostgreSQL\` folder
3. Delete `C:\Users\YourUsername\AppData\Local\PostgreSQL\` folder
4. Reinstall using Method 1 above

---

## Method 3: Create Application User (Recommended)

After you have access to PostgreSQL with the `postgres` superuser:

### Step 1: Connect to PostgreSQL

```powershell
# Open PowerShell and connect
psql -U postgres

# Enter the postgres password when prompted
```

### Step 2: Create Database

```sql
-- Create the database
CREATE DATABASE ngo_donation_platform;

-- Verify it was created
\l
```

### Step 3: Create Application User

```sql
-- Create user with password
CREATE USER ngo_user WITH PASSWORD 'YourSecurePassword123!';

-- Verify user was created
\du
```

### Step 4: Grant Privileges

```sql
-- Grant all privileges on the database
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;

-- Connect to the database
\c ngo_donation_platform

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO ngo_user;

-- Grant privileges on all tables (for future tables)
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ngo_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ngo_user;

-- Exit
\q
```

### Step 5: Test New User

```powershell
# Test connection with new user
psql -U ngo_user -d ngo_donation_platform

# If it asks for password, enter: YourSecurePassword123!
# If connection succeeds, you're all set!
```

---

## Method 4: Using pgAdmin (GUI Method)

### Step 1: Open pgAdmin

1. Open pgAdmin 4 (installed with PostgreSQL)
2. Enter your postgres password when prompted

### Step 2: Create User

1. Right-click "Login/Group Roles"
2. Select "Create" → "Login/Group Role"
3. In "General" tab:
   - Name: `ngo_user`
4. In "Definition" tab:
   - Password: `YourSecurePassword123!`
5. In "Privileges" tab:
   - Check "Can login?"
6. Click "Save"

### Step 3: Create Database

1. Right-click "Databases"
2. Select "Create" → "Database"
3. Name: `ngo_donation_platform`
4. Owner: `ngo_user`
5. Click "Save"

### Step 4: Grant Privileges

1. Right-click the database → "Properties"
2. Go to "Security" tab
3. Add `ngo_user` with all privileges
4. Click "Save"

---

## Update Your Application Configuration

### Step 1: Update .env File

```bash
# Open .env file and update DATABASE_URL

# Format:
DATABASE_URL=postgresql://username:password@host:port/database

# Example with postgres superuser:
DATABASE_URL=postgresql://postgres:MyP0stgr3s!2024@localhost:5432/ngo_donation_platform

# Example with application user (recommended):
DATABASE_URL=postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

### Step 2: Update alembic.ini

```ini
# Open alembic.ini and update sqlalchemy.url

# Change from:
sqlalchemy.url = sqlite:///./ngo_donation.db

# To (using application user):
sqlalchemy.url = postgresql://ngo_user:YourSecurePassword123!@localhost:5432/ngo_donation_platform
```

### Step 3: Test Configuration

```powershell
# Test if Python can connect
python -c "from src.config import settings; print(settings.database_url)"

# Should output your PostgreSQL connection string
```

---

## Password Best Practices

### Strong Password Requirements

✅ **Minimum 12 characters**  
✅ **Mix of uppercase and lowercase**  
✅ **Include numbers**  
✅ **Include special characters** (!@#$%^&*)  
✅ **Avoid common words**  
✅ **Don't use personal information**  

### Good Password Examples

```
MyP0stgr3s!2024
Ng0D0n@ti0nPlatf0rm!
S3cur3P@ssw0rd#2024
D@tab@se!Secur1ty99
```

### Bad Password Examples (Don't Use!)

```
password
123456
postgres
admin
ngo123
```

---

## Common Issues and Solutions

### Issue 1: "psql: command not found"

**Solution:** Add PostgreSQL to PATH

```powershell
# Add to PATH (run as Administrator)
$env:Path += ";C:\Program Files\PostgreSQL\16\bin"

# Or permanently:
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Program Files\PostgreSQL\16\bin", "Machine")
```

### Issue 2: "password authentication failed"

**Solutions:**

1. **Check password is correct**
   ```powershell
   # Try connecting again
   psql -U postgres
   # Enter password carefully
   ```

2. **Check pg_hba.conf authentication method**
   ```
   # File: C:\Program Files\PostgreSQL\16\data\pg_hba.conf
   
   # Should have:
   host    all             all             127.0.0.1/32            scram-sha-256
   
   # NOT:
   host    all             all             127.0.0.1/32            md5
   ```

3. **Restart PostgreSQL after changes**
   ```powershell
   Restart-Service postgresql-x64-16
   ```

### Issue 3: "FATAL: database does not exist"

**Solution:** Create the database first

```sql
psql -U postgres
CREATE DATABASE ngo_donation_platform;
\q
```

### Issue 4: "FATAL: role does not exist"

**Solution:** Create the user first

```sql
psql -U postgres
CREATE USER ngo_user WITH PASSWORD 'YourPassword';
\q
```

### Issue 5: "permission denied for schema public"

**Solution:** Grant schema privileges

```sql
psql -U postgres -d ngo_donation_platform
GRANT ALL ON SCHEMA public TO ngo_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ngo_user;
\q
```

---

## Security Recommendations

### 1. Use Application User (Not postgres)

```sql
-- ✅ Good: Use dedicated application user
DATABASE_URL=postgresql://ngo_user:password@localhost:5432/ngo_donation_platform

-- ✗ Bad: Using superuser for application
DATABASE_URL=postgresql://postgres:password@localhost:5432/ngo_donation_platform
```

### 2. Restrict User Privileges

```sql
-- Only grant what's needed
GRANT CONNECT ON DATABASE ngo_donation_platform TO ngo_user;
GRANT USAGE ON SCHEMA public TO ngo_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ngo_user;
```

### 3. Use Environment Variables

```bash
# ✅ Good: Store in .env file (not in code)
DATABASE_URL=postgresql://ngo_user:password@localhost:5432/ngo_donation_platform

# ✗ Bad: Hardcoded in code
engine = create_engine("postgresql://ngo_user:password@localhost:5432/db")
```

### 4. Secure .env File

```powershell
# Make .env file read-only
attrib +r .env

# Add to .gitignore
echo ".env" >> .gitignore
```

### 5. Use Strong Passwords

```powershell
# Generate strong password (PowerShell)
-join ((48..57) + (65..90) + (97..122) + (33,35,36,37,38,42,43,45,61,63,64) | Get-Random -Count 16 | % {[char]$_})
```

---

## Quick Setup Script

Save this as `setup_postgres_user.ps1`:

```powershell
# PostgreSQL User Setup Script

Write-Host "PostgreSQL User Setup" -ForegroundColor Cyan
Write-Host "=" * 50

# Get postgres password
$postgresPassword = Read-Host "Enter postgres superuser password" -AsSecureString
$postgresPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($postgresPassword)
)

# Get new user details
$newUser = Read-Host "Enter new username (default: ngo_user)"
if ([string]::IsNullOrWhiteSpace($newUser)) { $newUser = "ngo_user" }

$newPassword = Read-Host "Enter password for $newUser" -AsSecureString
$newPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($newPassword)
)

$dbName = Read-Host "Enter database name (default: ngo_donation_platform)"
if ([string]::IsNullOrWhiteSpace($dbName)) { $dbName = "ngo_donation_platform" }

# Create SQL commands
$sql = @"
CREATE DATABASE $dbName;
CREATE USER $newUser WITH PASSWORD '$newPasswordPlain';
GRANT ALL PRIVILEGES ON DATABASE $dbName TO $newUser;
\c $dbName
GRANT ALL ON SCHEMA public TO $newUser;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO $newUser;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO $newUser;
"@

# Save to temp file
$sql | Out-File -FilePath "temp_setup.sql" -Encoding UTF8

# Execute
$env:PGPASSWORD = $postgresPasswordPlain
psql -U postgres -f temp_setup.sql

# Cleanup
Remove-Item "temp_setup.sql"
$env:PGPASSWORD = $null

Write-Host "`nSetup complete!" -ForegroundColor Green
Write-Host "`nConnection string:" -ForegroundColor Yellow
Write-Host "postgresql://${newUser}:${newPasswordPlain}@localhost:5432/${dbName}"
Write-Host "`nAdd this to your .env file as DATABASE_URL" -ForegroundColor Yellow
```

---

## Verification Checklist

- [ ] PostgreSQL installed and running
- [ ] postgres superuser password set
- [ ] Application user created (`ngo_user`)
- [ ] Application user password set
- [ ] Database created (`ngo_donation_platform`)
- [ ] Privileges granted to application user
- [ ] Can connect with application user
- [ ] .env file updated with connection string
- [ ] alembic.ini updated with connection string
- [ ] Connection tested successfully

---

## Next Steps

After setting up username and password:

1. **Update configuration files**
   ```powershell
   # Update .env and alembic.ini
   ```

2. **Validate connection**
   ```powershell
   python scripts/validate_postgres_connection.py
   ```

3. **Run migrations**
   ```powershell
   alembic upgrade head
   ```

4. **Migrate data**
   ```powershell
   python scripts/migrate_sqlite_to_postgres.py
   ```

---

## Quick Reference

```powershell
# Connect to PostgreSQL
psql -U postgres

# Connect to specific database
psql -U ngo_user -d ngo_donation_platform

# List databases
\l

# List users
\du

# Change password
ALTER USER username WITH PASSWORD 'newpassword';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE dbname TO username;

# Check current user
SELECT current_user;

# Exit psql
\q
```

---

## Need Help?

If you're still having issues:

1. Check PostgreSQL is running:
   ```powershell
   Get-Service postgresql*
   ```

2. Check PostgreSQL logs:
   ```
   C:\Program Files\PostgreSQL\16\data\log\
   ```

3. Test connection:
   ```powershell
   psql -U postgres -h localhost -p 5432
   ```

4. Verify pg_hba.conf settings:
   ```
   C:\Program Files\PostgreSQL\16\data\pg_hba.conf
   ```
