# Docker Donor Registration Fix

## Issue
Donor registration was failing in Docker with error: "Failed to register donor"

## Root Cause

The issue was a **version incompatibility between bcrypt 5.0.0 and passlib 1.7.4**.

### Error Details
```
AttributeError: module 'bcrypt' has no attribute '__about__'
password cannot be longer than 72 bytes, truncate manually if necessary
```

### Why This Happened
1. `requirements.txt` specified `passlib[bcrypt]==1.7.4` without pinning bcrypt version
2. This installed the latest bcrypt (5.0.0) which has breaking API changes
3. Passlib 1.7.4 is not compatible with bcrypt 5.x
4. The `__about__` attribute was removed in bcrypt 5.0.0
5. Password hashing failed even though our code correctly truncates passwords

## Solution

### Fixed `requirements.txt`
Pinned bcrypt to version 4.1.3 which is compatible with passlib 1.7.4:

**Before**:
```
passlib[bcrypt]==1.7.4
```

**After**:
```
bcrypt==4.1.3
passlib[bcrypt]==1.7.4
```

### Why bcrypt 4.1.3?
- Latest stable version in the 4.x series
- Fully compatible with passlib 1.7.4
- Maintains the `__about__` attribute
- Properly handles password truncation

## Files Modified

1. **requirements.txt** - Added explicit bcrypt version pin
2. **Docker image** - Rebuilt with correct dependencies

## Testing Results

### Before Fix
```
POST /donors/register
Status: 500 Internal Server Error
Error: "Failed to register donor"
Backend logs: "password cannot be longer than 72 bytes"
```

### After Fix
```
POST /donors/register
Status: 201 Created
Response: {
  "id": "401a737e-b198-4971-8112-40248917f856",
  "name": "Test Donor Docker",
  "email": "testdocker@example.com",
  "is_active": true,
  "is_verified": false
}
✓ Registration successful!
```

## Verification Steps

1. **Check bcrypt version in container**:
   ```powershell
   docker compose exec backend pip show bcrypt
   # Should show: Version: 4.1.3
   ```

2. **Test registration**:
   ```powershell
   python test_docker_registration.py
   # Should show: ✓ Registration successful!
   ```

3. **Check backend logs**:
   ```powershell
   docker compose logs backend --tail 20
   # Should NOT show bcrypt errors
   ```

## Impact

✅ **Donor registration now works in Docker**
✅ **Password hashing works correctly**
✅ **No more bcrypt version errors**
✅ **Compatible with passlib 1.7.4**

## Important Notes

### For Development
- Always pin dependency versions to avoid breaking changes
- Test in Docker environment after dependency updates
- bcrypt 5.x requires passlib 1.8+ (not yet released)

### For Production
- The fix is already applied in Docker images
- No database migration needed
- Existing hashed passwords remain valid
- Users can register and login normally

### Password Handling
The password truncation code in `src/utils/auth.py` is still important:
```python
def hash_password(password: str) -> str:
    # Truncate password to 72 bytes for bcrypt compatibility
    password_bytes = password.encode('utf-8')[:72]
    password_truncated = password_bytes.decode('utf-8', errors='ignore')
    return pwd_context.hash(password_truncated)
```

This ensures:
- Passwords longer than 72 bytes are handled gracefully
- Consistent behavior across different bcrypt versions
- No errors during registration or login

## Rebuild Instructions

If you need to rebuild the Docker image:

```powershell
# Stop containers
docker compose stop

# Rebuild backend without cache
docker compose build --no-cache backend

# Start containers
docker compose up -d

# Verify backend is healthy
curl http://localhost:8000/health
```

## Summary

| Item | Before | After |
|------|--------|-------|
| bcrypt version | 5.0.0 (incompatible) | 4.1.3 (compatible) |
| Registration status | ❌ Failing | ✅ Working |
| Error logs | bcrypt AttributeError | ✅ No errors |
| Docker status | ⚠️ Backend unhealthy | ✅ All services healthy |

---

**Date**: December 25, 2024  
**Status**: ✅ Fixed  
**Tested**: ✅ Registration working in Docker  
**Next**: Test in UI at http://localhost:8080/register

