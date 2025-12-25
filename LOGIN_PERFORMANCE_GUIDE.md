# Login Performance Optimization Guide

## Current Status
Login is working but slower than expected. This guide helps identify and fix performance bottlenecks.

## Understanding Login Performance

### Expected Timing Breakdown
A typical login should take **0.5-1.5 seconds** total:

1. **Password Verification (bcrypt)**: 0.2-0.5s
   - This is intentionally slow for security
   - Uses 12 rounds by default (good balance)
   - Cannot be significantly reduced without compromising security

2. **Database Query**: <0.1s
   - Finding NGO by phone number
   - Should be very fast with proper indexing

3. **Token Creation (JWT)**: <0.05s
   - Creating access and refresh tokens
   - Very fast operation

4. **Session Creation (Redis)**: <0.05s
   - Storing session in Redis
   - Should be nearly instant

5. **Audit Log**: <0.1s
   - Writing to database
   - Can be optimized by making it async

## Performance Testing

### Run Performance Test
```bash
python test_login_performance.py
```

This will:
- Run 5 login attempts
- Show timing for each
- Calculate average, min, max
- Provide performance analysis

### Check Server Logs
The server now logs detailed timing information:
```
DEBUG: DB query took 0.045s
DEBUG: Password verification took 0.312s
DEBUG: Token creation took 0.023s
DEBUG: Session creation took 0.018s
DEBUG: Audit log took 0.067s
```

Look for these lines in your server console to identify bottlenecks.

## Common Issues and Solutions

### 1. Slow Password Verification (>1s)

**Cause**: Bcrypt rounds too high or CPU overloaded

**Solutions**:
- ✓ Already optimized to 12 rounds (good balance)
- If still too slow, can reduce to 10 rounds (less secure):
  ```python
  # In src/utils/auth.py
  pwd_context = CryptContext(
      schemes=["bcrypt"],
      deprecated="auto",
      bcrypt__rounds=10,  # Reduce from 12 to 10
      bcrypt__truncate_error=False
  )
  ```

**Note**: Don't go below 10 rounds for production!

### 2. Slow Database Query (>0.2s)

**Cause**: Missing index on phone_number field

**Solution**: Add database index
```sql
CREATE INDEX idx_ngo_phone_number ON ngo(phone_number);
```

Or via Alembic migration:
```python
op.create_index('idx_ngo_phone_number', 'ngo', ['phone_number'])
```

### 3. Slow Redis Operations (>0.1s)

**Cause**: Redis connection issues or network latency

**Solutions**:
- Check Redis is running locally: `redis-cli ping`
- Verify Redis URL in .env: `redis://localhost:6379/0`
- Consider using connection pooling (already enabled)

### 4. Slow Audit Logging (>0.2s)

**Cause**: Synchronous database write

**Solution**: Make audit logging asynchronous
```python
# Instead of immediate commit, queue for background processing
# This is an advanced optimization
```

## Quick Wins

### 1. Enable Debug Logging
Add to your .env file:
```
LOG_LEVEL=DEBUG
```

Restart server to see detailed timing logs.

### 2. Check Database Indexes
```bash
python -c "
from src.database import engine
from sqlalchemy import inspect
inspector = inspect(engine)
print('NGO table indexes:', inspector.get_indexes('ngo'))
"
```

### 3. Monitor Redis Performance
```bash
redis-cli --latency
```

Should show <1ms latency for local Redis.

## Optimization Recommendations

### For Development (Faster Login)
- Reduce bcrypt rounds to 10
- Skip audit logging
- Use in-memory SQLite

### For Production (Balanced)
- Keep bcrypt at 12 rounds ✓ (current)
- Add database indexes
- Use connection pooling ✓ (current)
- Consider async audit logging

### For High Security (Slower but Safer)
- Increase bcrypt rounds to 14
- Add rate limiting
- Add 2FA/MFA

## Current Configuration

### Password Hashing
```python
# src/utils/auth.py
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # Good balance
    bcrypt__truncate_error=False
)
```

### Database Connection
```python
# src/config.py
database_pool_size: int = 20
database_max_overflow: int = 10
```

### Redis Connection
```python
# src/redis_client.py
socket_connect_timeout=5
socket_keepalive=True
decode_responses=True
```

## Measuring Improvement

### Before Optimization
Run the performance test and note the average time.

### After Optimization
1. Apply optimizations
2. Restart server
3. Run performance test again
4. Compare average times

### Target Performance
- **Excellent**: <0.5s average
- **Good**: 0.5-1.0s average
- **Acceptable**: 1.0-2.0s average
- **Needs Work**: >2.0s average

## Advanced Optimizations

### 1. Database Query Optimization
```python
# Use select_in loading for relationships
ngo = db.query(NGO).options(
    selectinload(NGO.campaigns)
).filter(NGO.phone_number == phone_number).first()
```

### 2. Redis Pipeline
```python
# Batch Redis operations
pipe = redis_client.session.pipeline()
pipe.setex(key, ttl, value)
pipe.sadd(user_key, session_id)
pipe.expire(user_key, ttl)
pipe.execute()
```

### 3. Async Audit Logging
```python
# Use background tasks
from fastapi import BackgroundTasks

def log_audit_async(background_tasks: BackgroundTasks, ...):
    background_tasks.add_task(create_audit_log, ...)
```

### 4. Caching
```python
# Cache NGO data after first login
@lru_cache(maxsize=1000)
def get_ngo_by_phone(phone_number: str):
    # Cache for 5 minutes
    pass
```

## Troubleshooting

### Login takes >3 seconds
1. Check server logs for timing breakdown
2. Verify Redis is running and accessible
3. Check database connection
4. Monitor CPU usage during login

### Inconsistent performance
1. First login slower (cold start) - normal
2. Subsequent logins faster (warm cache) - expected
3. Random spikes - check system resources

### Still slow after optimization
1. Profile the code with cProfile
2. Check network latency
3. Consider hardware limitations
4. Review server logs for errors

## Next Steps

1. Run `python test_login_performance.py` to measure current performance
2. Check server logs for detailed timing breakdown
3. Identify the slowest component
4. Apply appropriate optimization from this guide
5. Re-test and measure improvement

## Status
✓ Performance logging added
✓ Bcrypt rounds optimized (12)
✓ Redis connection pooling enabled
✓ Database connection pooling enabled
⚠ Audit logging is synchronous (can be optimized)
⚠ Database indexes may need verification
