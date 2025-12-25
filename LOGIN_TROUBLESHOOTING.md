# Login Troubleshooting Guide

## Common Login Issues and Solutions

### Issue 1: "Account not verified" Error

**Symptom:** Login fails with message: "Account not verified. Please verify your phone number."

**Cause:** The donor account exists but `is_verified` flag is `False`.

**Solution:**
```bash
# Verify specific donor by name
python verify_donor.py cuckoo

# Or verify all unverified donors
python verify_donor.py all

# List all donors and their status
python verify_donor.py list
```

---

### Issue 2: "Invalid phone number or password" Error

**Symptom:** Login fails with 401 Unauthorized error.

**Possible Causes:**
1. Phone number format mismatch
2. Wrong password
3. Donor doesn't exist
4. Account is inactive

**Solution:**
```bash
# Check if donor exists and test login
python debug_login.py test "+919535680808" "your_password"

# List all donors
python debug_login.py list
```

---

### Issue 3: Phone Number Format Issues

**Problem:** Phone numbers must match exactly, including country code.

**Correct Formats:**
- ✓ `+919535680808` (with country code)
- ✓ `+91 9535680808` (with space)
- ✗ `9535680808` (missing country code)
- ✗ `919535680808` (missing +)

**Solution:**
Always use the full international format with `+` prefix.

---

### Issue 4: Account Not Active

**Symptom:** Login fails even with correct credentials.

**Check:**
```python
from src.database import SessionLocal
from src.models.donor import Donor

db = SessionLocal()
donor = db.query(Donor).filter(Donor.name == "cuckoo").first()
print(f"Active: {donor.is_active}")
print(f"Verified: {donor.is_verified}")
db.close()
```

**Solution:**
```python
# Activate account
donor.is_active = True
donor.is_verified = True
db.commit()
```

---

## Quick Fixes

### Fix 1: Verify All Donors
```bash
python verify_donor.py all
```

### Fix 2: Check Donor Status
```bash
python verify_donor.py list
```

### Fix 3: Test Login
```bash
python debug_login.py test "+919535680808" "password123"
```

---

## Understanding the Login Flow

### Step 1: Phone Number Encryption
The system encrypts the phone number before searching:
```python
phone_encrypted = encryption_helper.encrypt(phone_number)
```

### Step 2: Find Donor
```python
donor = db.query(Donor).filter(
    Donor.phone_number_encrypted == phone_encrypted
).first()
```

### Step 3: Verify Password
```python
if not verify_password(password, donor.password_hash):
    return None
```

### Step 4: Check Active Status
```python
if not donor.is_active:
    return None
```

### Step 5: Check Verified Status (in API)
```python
if not donor.is_verified:
    raise HTTPException(403, "Account not verified")
```

---

## Testing Login from UI

### 1. Open Browser
```
http://localhost:8000/login
```

### 2. Enter Credentials
- **Phone:** `+919535680808`
- **Password:** Your password

### 3. Check Browser Console
Press F12 and check for errors in:
- Console tab (JavaScript errors)
- Network tab (API responses)

---

## Testing Login from API

### Using curl:
```bash
curl -X POST http://localhost:8000/auth/donor/login \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919535680808",
    "password": "your_password"
  }'
```

### Using Python:
```python
import requests

response = requests.post(
    'http://localhost:8000/auth/donor/login',
    json={
        'phone_number': '+919535680808',
        'password': 'your_password'
    }
)

print(response.status_code)
print(response.json())
```

---

## Common Error Messages

### 401 Unauthorized
```json
{
  "detail": "Invalid phone number or password"
}
```
**Meaning:** Credentials are wrong or donor doesn't exist.

### 403 Forbidden
```json
{
  "detail": "Account not verified. Please verify your phone number."
}
```
**Meaning:** Account exists but not verified. Run `python verify_donor.py cuckoo`

### 500 Internal Server Error
**Meaning:** Server error. Check logs for details.

---

## Debugging Checklist

- [ ] Is the server running? (`python -m src.main`)
- [ ] Does the donor exist? (`python verify_donor.py list`)
- [ ] Is the donor verified? (`python verify_donor.py cuckoo`)
- [ ] Is the donor active? (Check with list command)
- [ ] Is the phone number format correct? (Include `+` and country code)
- [ ] Is the password correct? (Test with debug script)
- [ ] Are there any errors in server logs?

---

## Server Logs

Check server logs for detailed error messages:
```bash
# If running in terminal, logs appear in console

# Check for authentication errors
grep "Invalid password" server.log
grep "Donor not found" server.log
```

---

## Database Queries

### Check Donor Exists:
```python
from src.database import SessionLocal
from src.models.donor import Donor

db = SessionLocal()
donor = db.query(Donor).filter(Donor.name == "cuckoo").first()

if donor:
    print(f"✓ Donor exists")
    print(f"  Active: {donor.is_active}")
    print(f"  Verified: {donor.is_verified}")
    print(f"  Has Password: {bool(donor.password_hash)}")
else:
    print("✗ Donor not found")

db.close()
```

### Get Phone Number:
```python
from src.models.base import encryption_helper

phone = encryption_helper.decrypt(donor.phone_number_encrypted)
print(f"Phone: {phone}")
```

---

## Prevention

### When Registering New Donors:
1. Always verify accounts immediately after registration
2. Use consistent phone number format
3. Test login right after registration

### For Testing:
```python
# Create and verify donor in one go
from src.services.donor_service import donor_service

donor = donor_service.create_donor(
    db=db,
    pan="ABCDE1234F",
    aadhaar="123456789012",
    name="Test User",
    email="test@example.com",
    phone_number="+919876543210",
    password="testpass123",
    address="Test Address",
    privacy_settings={}
)

# Verify immediately
donor.is_verified = True
db.commit()
```

---

## Summary

**Most Common Issue:** Account not verified

**Quick Fix:**
```bash
python verify_donor.py cuckoo
```

**Then try logging in again at:**
```
http://localhost:8000/login
```

---

## Need More Help?

1. Run diagnostic: `python debug_login.py test <phone> <password>`
2. Check donor list: `python verify_donor.py list`
3. Verify account: `python verify_donor.py <name>`
4. Check server logs for detailed errors
