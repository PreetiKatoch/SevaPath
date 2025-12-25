# Donor Verification - Testing Scripts

## Quick Reference

### Verify a Single Donor (Fastest)
```bash
# By phone number
python quick_verify_donor.py +919876543210

# By email
python quick_verify_donor.py test@example.com
```

### Full Featured Tool
```bash
# Interactive menu
python force_verify_donor.py

# List all unverified donors
python force_verify_donor.py --list

# Verify by phone
python force_verify_donor.py --phone +919876543210

# Verify by email
python force_verify_donor.py --email test@example.com

# Verify ALL unverified donors at once
python force_verify_donor.py --all
```

---

## Testing Workflow

### 1. Register a Donor
Go to: `http://localhost:8000/register`

Fill in the form:
- Name: Test User
- Email: test@example.com
- Phone: +919876543210
- Password: password123
- PAN: ABCDE1234F
- Aadhaar: 123456789012
- Address: Test Address

Click "Register"

### 2. Verify Without OTP
```bash
python quick_verify_donor.py +919876543210
```

Output:
```
✓ VERIFIED: Test User
  Email: test@example.com
  Phone: +919876543210
  ✓ Ready to login!
```

### 3. Login
Go to: `http://localhost:8000/login`

Use:
- Phone: +919876543210
- Password: password123

---

## Script Details

### quick_verify_donor.py
**Purpose**: One-command verification for quick testing

**Usage**:
```bash
python quick_verify_donor.py <phone_or_email>
```

**Features**:
- ✓ Fastest way to verify
- ✓ Works with phone or email
- ✓ Auto-detects input type
- ✓ Shows verification status

**Examples**:
```bash
# Verify by phone
python quick_verify_donor.py +919876543210

# Verify by email
python quick_verify_donor.py test@example.com

# Works with any format
python quick_verify_donor.py 9876543210
```

---

### force_verify_donor.py
**Purpose**: Full-featured verification tool with multiple options

**Interactive Mode**:
```bash
python force_verify_donor.py
```

Shows menu:
```
1. List unverified donors
2. Verify donor by phone number
3. Verify donor by email
4. Verify all unverified donors
5. Exit
```

**Command Line Mode**:
```bash
# List all unverified donors
python force_verify_donor.py --list

# Verify specific donor by phone
python force_verify_donor.py --phone +919876543210

# Verify specific donor by email
python force_verify_donor.py --email test@example.com

# Verify ALL unverified donors (bulk)
python force_verify_donor.py --all
```

**Features**:
- ✓ List unverified donors
- ✓ Verify by phone or email
- ✓ Bulk verification
- ✓ Interactive or command-line
- ✓ Detailed output

---

## Common Use Cases

### Case 1: Quick Test Registration
```bash
# 1. Register via UI
# 2. Verify immediately
python quick_verify_donor.py +919876543210
# 3. Login and test
```

### Case 2: Multiple Test Accounts
```bash
# Register 3 donors via UI, then:
python force_verify_donor.py --all
```

### Case 3: Check Who Needs Verification
```bash
python force_verify_donor.py --list
```

Output:
```
Unverified Donors (2):
================================================================================
ID: abc-123
Name: Test User 1
Email: test1@example.com
Phone: +919876543210
Created: 2024-01-15 10:30:00
--------------------------------------------------------------------------------
ID: def-456
Name: Test User 2
Email: test2@example.com
Phone: +919876543211
Created: 2024-01-15 10:35:00
--------------------------------------------------------------------------------
```

### Case 4: Verify Specific Donor
```bash
# If you know the phone
python quick_verify_donor.py +919876543210

# If you know the email
python quick_verify_donor.py test@example.com
```

---

## What Gets Changed

When you verify a donor, these fields are updated:
- `is_verified` → `True`
- `is_active` → `True`

This allows the donor to:
- ✓ Login successfully
- ✓ Make donations
- ✓ Access dashboard
- ✓ View receipts

---

## Production vs Development

### Development (Current)
- ✓ Use these scripts to bypass OTP
- ✓ Fast testing
- ✓ No SMS service needed

### Production
- ❌ Don't use these scripts
- ✓ Use real OTP verification
- ✓ Integrate SMS service
- ✓ Proper security

---

## Troubleshooting

### "Donor not found"
- Check phone number format (must include country code: +91...)
- Check email spelling
- Verify donor was registered (check database or use --list)

### "Already verified"
- Donor is already verified
- Can login immediately
- No action needed

### Database errors
- Make sure server is not running
- Check database file exists: `ngo_donation.db`
- Verify database connection in `.env`

---

## Quick Commands Cheat Sheet

```bash
# FASTEST - Verify one donor
python quick_verify_donor.py +919876543210

# List who needs verification
python force_verify_donor.py --list

# Verify everyone at once
python force_verify_donor.py --all

# Interactive menu
python force_verify_donor.py
```

---

## Example Testing Session

```bash
# 1. Register donor via UI
# Name: John Doe
# Phone: +919876543210
# Email: john@example.com

# 2. Verify immediately
$ python quick_verify_donor.py +919876543210
✓ VERIFIED: John Doe
  Email: john@example.com
  Phone: +919876543210
  ✓ Ready to login!

# 3. Login via UI
# Phone: +919876543210
# Password: (whatever you set)

# 4. Success! 🎉
```

---

## Notes

⚠️ **Important**: These scripts are for **DEVELOPMENT/TESTING ONLY**

- Don't use in production
- Bypasses security (OTP verification)
- For quick testing workflows
- Makes development faster

✓ **Safe to use** when:
- Testing locally
- Developing features
- Running automated tests
- Quick demos

❌ **Don't use** when:
- In production
- With real user data
- Security testing
- Compliance audits

---

## Summary

**For quick testing**: Use `quick_verify_donor.py`
```bash
python quick_verify_donor.py +919876543210
```

**For bulk operations**: Use `force_verify_donor.py`
```bash
python force_verify_donor.py --all
```

**For exploration**: Use interactive mode
```bash
python force_verify_donor.py
```

Happy testing! 🚀
