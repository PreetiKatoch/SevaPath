# NGO Login - Issue Resolution

## Problem Summary
NGO login was failing with Redis-related errors:
1. `AttributeError: 'RedisClient' object has no attribute 'sadd'`
2. `AttributeError: 'RedisClient' object has no attribute 'expire'`
3. Missing `exists` method for session refresh

## Root Cause
The `RedisClient` wrapper class was missing several Redis methods that are used by the session manager during login:
- Set operations: `sadd`, `srem`, `smembers`, `sismember`
- Key expiration: `expire`, `ttl`
- Key existence check: `exists`

## Solution Applied
Added all missing Redis methods to `src/redis_client.py`:

```python
def sadd(self, key: str, *values) -> int:
    """Add members to a set"""
    
def srem(self, key: str, *values) -> int:
    """Remove members from a set"""
    
def smembers(self, key: str) -> set:
    """Get all members of a set"""
    
def sismember(self, key: str, value: str) -> bool:
    """Check if value is a member of set"""
    
def expire(self, key: str, seconds: int) -> bool:
    """Set expiration time on a key"""
    
def ttl(self, key: str) -> int:
    """Get time to live for a key"""
    
def exists(self, key: str) -> bool:
    """Check if key exists"""
```

## How Session Management Works

### During Login:
1. User submits phone number and password
2. `auth_service.authenticate_ngo()` verifies credentials
3. `auth_service.create_tokens_and_session()` creates JWT tokens
4. `session_manager.create_session()` stores session in Redis:
   - Creates session key: `session:{session_id}`
   - Stores session data with expiration
   - Adds session to user's session set: `user_sessions:{user_id}` (uses `sadd`)
   - Sets expiration on user sessions set (uses `expire`)

### Session Storage Structure:
```
session:{session_id} -> {
    "user_id": "...",
    "user_role": "ngo",
    "refresh_token": "...",
    "metadata": {}
}

user_sessions:{user_id} -> Set of session_ids
```

## Testing the Fix

### Option 1: Use the Test Script
```bash
python test_ngo_login.py
```

This will:
1. Prompt for phone number and password
2. Test login endpoint
3. Test authentication with returned token
4. Test profile fetch
5. Display all results

### Option 2: Test via Web UI
1. Navigate to: `http://localhost:8000/ngo-portal/login`
2. Enter your registered phone number (with country code, e.g., +919876543210)
3. Enter your password
4. Click "Login"
5. Should redirect to dashboard on success

### Option 3: Test via API
```bash
curl -X POST http://localhost:8000/auth/ngo/login \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "+919876543210", "password": "your_password"}'
```

## Expected Response
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_id": "uuid-here",
  "role": "ngo",
  "session_id": "session-id-here"
}
```

## Complete NGO Registration & Login Flow

### 1. Register NGO
- URL: `http://localhost:8000/ngo-portal/register`
- Fill in all required fields
- Password must be at least 8 characters
- Phone number must include country code (e.g., +919876543210)
- Status will be `PENDING` until verified by compliance officer

### 2. Login
- URL: `http://localhost:8000/ngo-portal/login`
- Use registered phone number and password
- Tokens stored in localStorage
- Redirects to dashboard

### 3. Dashboard Access
- URL: `http://localhost:8000/ngo-portal/dashboard`
- Protected route - requires authentication
- Shows NGO profile, recent donations, campaigns

## Files Modified
- `src/redis_client.py` - Added missing Redis methods
- `test_ngo_login.py` - Created test script

## Files Involved (No Changes)
- `src/api/auth.py` - NGO login endpoint
- `src/services/auth_service.py` - Authentication logic
- `src/utils/session.py` - Session management
- `src/templates/ngo/login.html` - Login UI
- `src/static/js/ngo-api.js` - API client

## Next Steps
1. Test the login flow using one of the methods above
2. If successful, proceed to test dashboard features
3. Test campaign creation and management
4. Test analytics and document upload

## Troubleshooting

### If login still fails:
1. Check server logs for detailed error messages
2. Verify Redis is running: `redis-cli ping` (should return PONG)
3. Check NGO exists in database with correct phone number
4. Verify password was hashed correctly during registration
5. Check Redis connection in settings

### Common Issues:
- **"Invalid phone number or password"**: Check credentials match registration
- **"Account not verified"**: NGO status must not be SUSPENDED
- **Connection errors**: Ensure server is running on port 8000
- **Redis errors**: Ensure Redis is running and accessible

## Status
✅ All Redis methods implemented
✅ No diagnostic errors
✅ Login flow should work end-to-end
✅ Test script created for verification
