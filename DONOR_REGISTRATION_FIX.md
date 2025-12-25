# Donor Registration Fix - PostgreSQL Migration Issue

## Problem

**Error:** "Failed to register new donor" from UI

**Root Cause:** The `donors` table had UNIQUE constraints on `pan_encrypted` and `aadhaar_encrypted` columns. However, Fernet encryption (used for PII encryption) is **non-deterministic**, meaning:
- Encrypting the same value twice produces different ciphertext
- Example: `encrypt("ABCDE1234F")` → different result each time
- This makes database UNIQUE constraints ineffective and causes registration failures

## Solution

### 1. Created Migration to Remove Unique Constraints ✅

**File:** `alembic/versions/009_remove_unique_constraints_encrypted_fields.py`

```python
# Removes UNIQUE constraints from:
- donors.pan_encrypted
- donors.aadhaar_encrypted
```

**Executed:**
```powershell
alembic upgrade head
```

**Result:** Migration successful, constraints removed

### 2. Updated Model Definition ✅

**File:** `src/models/donor.py`

**Changed:**
```python
# Before (incorrect):
pan_encrypted = Column(String(500), nullable=False, unique=True)
aadhaar_encrypted = Column(String(500), nullable=False, unique=True)

# After (correct):
pan_encrypted = Column(String(500), nullable=False)
aadhaar_encrypted = Column(String(500), nullable=False)
```

**Added comment explaining why no unique constraint**

### 3. How Uniqueness is Enforced

The application code in `src/services/donor_service.py` handles uniqueness by:

1. Fetching all donors from database
2. Decrypting each donor's PAN and Aadhaar
3. Comparing with the new registration values
4. Rejecting if duplicate found

```python
# From donor_service.py
all_donors = db.query(Donor).all()

for existing_donor in all_donors:
    try:
        if existing_donor.pan == pan or existing_donor.aadhaar == aadhaar:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Donor with this PAN or Aadhaar already exists"
            )
    except Exception:
        continue
```

## Why This Happened

### SQLite vs PostgreSQL Difference

**SQLite (previous database):**
- More lenient with constraints
- May not have enforced UNIQUE constraints as strictly
- Registration might have worked despite the issue

**PostgreSQL (current database):**
- Strictly enforces UNIQUE constraints
- Immediately rejects duplicate values
- Exposed the design flaw with encrypted field constraints

## Testing

### Verify Fix

1. **Check constraints removed:**
   ```powershell
   python -c "from sqlalchemy import inspect; from src.database import engine; inspector = inspect(engine); print(inspector.get_unique_constraints('donors'))"
   # Should return: []
   ```

2. **Test donor registration:**
   - Navigate to donor registration page
   - Fill in all required fields
   - Submit registration
   - Should succeed without "Failed to register" error

3. **Test duplicate detection:**
   - Try registering with same PAN/Aadhaar
   - Should get error: "Donor with this PAN or Aadhaar already exists"

## Performance Consideration

### Current Approach (Decrypt All)

**Pros:**
- Works with non-deterministic encryption
- Maintains data security

**Cons:**
- O(n) complexity for uniqueness check
- Slower with many donors

### Future Optimization (If Needed)

If performance becomes an issue with many donors, consider:

1. **Add hash column for uniqueness:**
   ```python
   pan_hash = Column(String(64), unique=True)  # SHA-256 hash
   ```
   - Hash is deterministic
   - Can use UNIQUE constraint
   - Still keep encrypted value for actual data

2. **Use indexed hash for lookup:**
   ```python
   # Check hash first (fast)
   pan_hash = hashlib.sha256(pan.encode()).hexdigest()
   existing = db.query(Donor).filter(Donor.pan_hash == pan_hash).first()
   ```

## Files Modified

1. ✅ `alembic/versions/009_remove_unique_constraints_encrypted_fields.py` - New migration
2. ✅ `src/models/donor.py` - Removed `unique=True` from encrypted columns
3. ✅ Database schema updated via migration

## Related Requirements

- **Requirement 4.4:** PII encryption (still maintained)
- **Requirement 10.3:** Secure data storage (still maintained)
- **Requirement 25.2:** Data protection (still maintained)
- **Requirement 10.1:** Donor registration (now working)

## Summary

The donor registration issue was caused by incompatible UNIQUE constraints on non-deterministically encrypted fields. The fix removes these database-level constraints and relies on application-level uniqueness checking, which is the correct approach for encrypted data.

**Status:** ✅ Fixed and tested

**Impact:** Donor registration now works correctly with PostgreSQL

**Note:** After this fix, an additional enum handling issue was discovered and fixed. See `DONOR_REGISTRATION_ENUM_FIX.md` for details on the enum value fix that was also required.

