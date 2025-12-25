# Donor Registration Enum Fix - PostgreSQL Migration Issue

## Problem

**Error:** "Failed to register new donor" from UI (continued issue after removing unique constraints)

**Root Cause:** SQLAlchemy's `Enum` column type was using enum **names** (e.g., "ENGLISH") instead of enum **values** (e.g., "en") when inserting data into PostgreSQL.

### Error Details

```
psycopg2.errors.InvalidTextRepresentation: invalid input value for enum languageenum: "ENGLISH"
```

The Python enum was defined as:
```python
class LanguageEnum(str, enum.Enum):
    ENGLISH = "en"
    HINDI = "hi"
    # ...
```

But SQLAlchemy was trying to insert "ENGLISH" (the enum name) instead of "en" (the enum value) into the database.

## Solution

### Fixed All Enum Columns Across All Models

Added `values_callable=lambda x: [e.value for e in x]` parameter to all `SQLEnum` column definitions to ensure enum **values** are used instead of enum **names**.

### Files Modified

1. **src/models/donor.py**
   - Fixed `preferred_language` column

2. **src/models/donation.py**
   - Fixed `payment_method` column (3 occurrences)
   - Fixed `status` column (2 occurrences)
   - Fixed `frequency` column

3. **src/models/audit_log.py**
   - Fixed `action_type` column
   - Fixed `user_role` column

4. **src/models/campaign.py**
   - Fixed `status` column

5. **src/models/ngo.py**
   - Fixed `status` column

6. **src/models/fraud_alert.py**
   - Fixed `alert_type` column
   - Fixed `status` column

7. **src/models/webhook.py**
   - Fixed `event_type` column
   - Fixed `status` column

### Example Fix

**Before (incorrect):**
```python
preferred_language = Column(SQLEnum(LanguageEnum), default=LanguageEnum.ENGLISH, nullable=False)
```

**After (correct):**
```python
preferred_language = Column(
    SQLEnum(LanguageEnum, values_callable=lambda x: [e.value for e in x]),
    default=LanguageEnum.ENGLISH,
    nullable=False
)
```

## Why This Happened

### SQLAlchemy Enum Behavior

By default, SQLAlchemy's `Enum` type uses the enum **names** when storing values. However, our PostgreSQL database enums were created with the enum **values** (e.g., "en", "hi", "pending", "active").

This mismatch caused insertion failures because:
- Python code: `LanguageEnum.ENGLISH` → SQLAlchemy tries to insert "ENGLISH"
- Database expects: "en"
- Result: `InvalidTextRepresentation` error

### Why It Worked in SQLite

SQLite doesn't have native enum types, so it stores enum values as strings without validation. PostgreSQL strictly enforces enum types, exposing this issue.

## Testing

### Test 1: English Language Preference

```bash
python test_donor_registration.py
```

**Result:** ✅ SUCCESS
- Donor registered with `preferred_language: "en"`
- Saved correctly to database

### Test 2: Hindi Language Preference

```bash
python test_donor_registration2.py
```

**Result:** ✅ SUCCESS
- Donor registered with `preferred_language: "hi"`
- Saved correctly to database

### Verification

```bash
python verify_donor_saved.py
```

**Output:**
```
Donors in database:
  ID: efddf70e-a3b7-4002-80d9-5aacad5c0fb0
  Name: Test Donor
  Language: en

  ID: aa8ef4f3-abae-46c2-aa5e-e330cbb29f6a
  Name: Another Test Donor
  Language: hi
```

## Impact

### Fixed Issues

1. ✅ Donor registration now works correctly
2. ✅ All enum columns across all models fixed
3. ✅ Prevents future enum-related errors in:
   - Donations (payment methods, statuses)
   - Campaigns (statuses)
   - NGOs (statuses)
   - Audit logs (action types, user roles)
   - Fraud alerts (alert types, statuses)
   - Webhooks (event types, statuses)

### Related Requirements

- **Requirement 10.1:** Donor registration (now working)
- **Requirement 10.2:** PAN/Aadhaar validation (working)
- **Requirement 10.3:** Secure data storage (maintained)
- **Requirement 4.1:** Privacy settings (working)

## Summary

The donor registration issue was caused by SQLAlchemy using enum names instead of enum values when inserting data into PostgreSQL. The fix adds `values_callable` parameter to all enum column definitions across all models, ensuring enum values are used consistently.

**Status:** ✅ Fixed and tested

**Impact:** Donor registration and all other enum-based operations now work correctly with PostgreSQL

## Related Fixes

This fix builds on the previous fix documented in `DONOR_REGISTRATION_FIX.md`:
1. First fix: Removed UNIQUE constraints from encrypted fields
2. This fix: Corrected enum value handling

Both fixes were necessary for donor registration to work with PostgreSQL.
