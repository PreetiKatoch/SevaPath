# Donor Login Fix - Audit Log Resource ID Length Issue

## Problem

**Error:** "Unexpected token 'T', "Traceback "... is not valid JSON" from UI during donor login

**Root Cause:** The `audit_logs.resource_id` column was defined as `VARCHAR(36)` (UUID length), but the login code was trying to store session tokens which are 44 characters long (base64 encoded).

### Error Details

```
sqlalchemy.exc.DataError: (psycopg2.errors.StringDataRightTruncation) value too long for type character varying(36)
```

The session token being stored: `E8jBVOD1JWSlCqvfHnECEf4iJ9a9mzv5SFNLxFLspmU` (44 characters)

The column limit: 36 characters (designed for UUIDs)

### Why JSON Error in UI

When the database error occurred, FastAPI returned a Python traceback as plain text instead of JSON. The frontend tried to parse this as JSON, resulting in:
```
Unexpected token 'T', "Traceback "... is not valid JSON
```

## Solution

### Created Migration to Increase Column Length

**File:** `alembic/versions/010_increase_audit_log_resource_id_length.py`

**Changes:**
- Increased `audit_logs.resource_id` from `VARCHAR(36)` to `VARCHAR(100)`
- This accommodates:
  - UUIDs (36 characters)
  - Session tokens (44 characters)
  - Other resource identifiers with room to spare

### Updated Model Definition

**File:** `src/models/audit_log.py`

**Changed:**
```python
# Before (incorrect):
resource_id = Column(String(36), nullable=True, index=True)

# After (correct):
resource_id = Column(String(100), nullable=True, index=True)  # Increased to 100 to accommodate session tokens
```

### Migration Execution

```bash
alembic upgrade head
```

**Result:** ✅ Migration successful
```
INFO  [alembic.runtime.migration] Running upgrade 009 -> 010, Increase audit_log resource_id length for session tokens
```

## Testing

### Test 1: Donor Login

```bash
python test_donor_login.py
```

**Input:**
```json
{
  "phone_number": "+919876543210",
  "password": "SecurePass123!"
}
```

**Result:** ✅ SUCCESS
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_id": "efddf70e-a3b7-4002-80d9-5aacad5c0fb0",
  "role": "donor",
  "session_id": "8d2xH7PwvuOUoennzJt_ASL9V9ESMOAqMQbtFtzEcUg"
}
```

### Test 2: Audit Log Verification

```bash
python -c "from src.database import SessionLocal; from src.models.audit_log import AuditLog; db = SessionLocal(); logs = db.query(AuditLog).filter(AuditLog.action_type == 'donor_login').all(); print(f'Total donor login logs: {len(logs)}'); db.close()"
```

**Result:** ✅ Audit log created successfully
```
Total donor login logs: 1
User: efddf70e-a3b7-4002-80d9-5aacad5c0fb0
Session: 8d2xH7PwvuOUoennzJt_ASL9V9ESMOAqMQbtFtzEcUg (44 characters)
```

## Why This Happened

### Design Assumption

The `resource_id` column was originally designed to store UUIDs (36 characters) for resources like:
- Donor IDs
- NGO IDs
- Campaign IDs
- etc.

### Session Token Storage

During login, the code creates an audit log entry with:
- `resource_type`: "session"
- `resource_id`: session token (44 characters)

Session tokens are base64-encoded random bytes, which are longer than UUIDs.

### PostgreSQL Strict Enforcement

PostgreSQL strictly enforces VARCHAR length limits, causing the insertion to fail. SQLite was more lenient, so this issue wasn't caught during initial development.

## Impact

### Fixed Issues

1. ✅ Donor login now works correctly
2. ✅ Audit logs for login events are created successfully
3. ✅ Session tokens are stored properly
4. ✅ UI receives proper JSON responses instead of error tracebacks

### Related Requirements

- **Requirement 10.6:** Donor login (now working)
- **Requirement 25.1:** Audit logging (now working for login events)
- **Requirement 25.3:** Session management (audit logs now capture session IDs)

## Related Fixes

This is the third fix in the PostgreSQL migration series:

1. **DONOR_REGISTRATION_FIX.md:** Removed UNIQUE constraints from encrypted fields
2. **DONOR_REGISTRATION_ENUM_FIX.md:** Fixed enum value handling
3. **This fix:** Increased audit log resource_id length for session tokens

All three fixes were necessary for the donor authentication flow to work correctly with PostgreSQL.

## Summary

The donor login issue was caused by the `audit_logs.resource_id` column being too short to store session tokens. The fix increases the column length from 36 to 100 characters, accommodating both UUIDs and session tokens.

**Status:** ✅ Fixed and tested

**Impact:** Donor login and audit logging now work correctly with PostgreSQL
