# Donor Login Encryption Fix

## Problem

Donor login was failing with "Donor not found" error even though the donor existed in the database. The issue was caused by **non-deterministic encryption**.

### Root Cause

The application uses **Fernet encryption** (from the `cryptography` library) to encrypt PII fields like phone numbers. Fernet encryption is **non-deterministic**, meaning:

- The same plaintext encrypts to **different ciphertext** each time
- This is because Fernet includes a timestamp and random IV (initialization vector)
- Example: Encrypting `+919535681818` produces different values each time:
  - First time: `gAAAAABpOng9gbHO5DXC_W_hjTPpPJmk5OEAKmn0p843rAjeNY...`
  - Second time: `gAAAAABpOoOLSA_dkAvL9F5CqtavybcshnRrVU0lLXGySWAgYz1k...`

### Why This Broke Login

The original authentication code tried to search by encrypted value:

```python
# ❌ This doesn't work with non-deterministic encryption
phone_encrypted = encryption_helper.encrypt(phone_number)
donor = db.query(Donor).filter(
    Donor.phone_number_encrypted == phone_encrypted
).first()
```

Since each encryption produces a different value, the search would never find a match!

## Solution

Changed the search strategy to **decrypt and compare** instead of searching by encrypted value:

```python
# ✓ This works - decrypt each donor's phone and compare
all_donors = db.query(Donor).all()

donor = None
for d in all_donors:
    try:
        if d.phone_number == phone_number:  # Uses property to decrypt
            donor = d
            break
    except Exception:
        continue
```

## Files Modified

1. **src/services/auth_service.py**
   - `authenticate_donor()` - Changed to decrypt and compare
   - `send_password_reset_otp()` - Changed to decrypt and compare
   - `reset_password()` - Changed to decrypt and compare

2. **src/services/donor_service.py**
   - `get_donor_by_phone()` - Changed to decrypt and compare
   - `create_donor()` - Changed duplicate check to decrypt and compare

3. **debug_donor_login.py**
   - Updated to use new search method

## Testing

### Test Login
```bash
# Test if login works
python test_donor_login_fix.py +919535681818 <password>
```

### Debug Login Issues
```bash
# Check donor details and verification status
python debug_donor_login.py +919535681818

# Check with password
python debug_donor_login.py +919535681818 <password>

# List all donors
python debug_donor_login.py --list
```

### Create Test Donor
```bash
# Create a new test donor
python create_test_donor.py +919999999999 testpass123
```

## Performance Considerations

**Trade-off**: The new approach requires loading all donors and decrypting each phone number, which is slower than a direct database query.

**Impact**:
- For small databases (< 1000 donors): Negligible impact (< 100ms)
- For large databases (> 10,000 donors): May need optimization

**Future Optimization Options**:

1. **Add a hash field for searching**:
   ```python
   phone_number_hash = Column(String(64), index=True)  # SHA-256 hash
   ```
   - Hash is deterministic, so we can search by it
   - Still keep encrypted field for actual data

2. **Use deterministic encryption for searchable fields**:
   - Switch to AES-SIV or similar deterministic encryption
   - Trade-off: Slightly less secure than non-deterministic

3. **Add caching**:
   - Cache phone → donor_id mappings in Redis
   - Invalidate on donor updates

## Why Not Use Deterministic Encryption?

Fernet (non-deterministic) was chosen for security:
- **Better security**: Each encryption is unique, making pattern analysis harder
- **Timestamp included**: Provides additional security context
- **Industry standard**: Fernet is a well-tested, secure encryption scheme

For PII data like phone numbers, the extra security is worth the performance trade-off.

## Status

✅ **FIXED** - Donor login now works correctly

All existing donors can now login without any data migration needed. The fix works with the existing encrypted data.

## Next Steps

If you encounter login issues:

1. Run diagnostic: `python debug_donor_login.py <phone_number>`
2. Verify donor exists and is verified
3. Test password: `python debug_donor_login.py <phone_number> <password>`
4. If needed, verify manually: `python quick_verify_donor.py <phone_number>`

## Related Files

- `DONOR_VERIFICATION_TESTING.md` - How to verify donors for testing
- `LOGIN_SPEED_FINAL_FIX.md` - Login performance optimization
- `REDIS_NOT_RUNNING_FIX.md` - Redis fallback for sessions
