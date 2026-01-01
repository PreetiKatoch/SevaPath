# Run SevaPath Fixes - Quick Commands

## ✅ Fixes Applied

1. **Login updated to phone number** - Already applied to code
2. **Navgraha NGO script created** - Ready to run
3. **Signup identified** - Documented for future work

---

## Run These Commands Now

### Step 1: Restart Expo (if running)
The login changes are already in the code. Expo should auto-reload, but if not:

```powershell
# In the SevaPath terminal, press 'r' to reload
# Or restart:
cd SevaPath
npm start
```

### Step 2: Populate Navgraha NGO Data

```powershell
# Run the population script
docker compose exec backend python populate_navgraha_ngos.py
```

Expected output:
```
🔮 Starting Navgraha NGO Tag Population...
✅ Successfully created 80 Navgraha tags
✅ Tagged 40 NGOs
🎉 Navgraha NGO tagging complete!
```

### Step 3: Test Login

1. Open SevaPath app (web or phone)
2. Enter phone number: `+1234567890` (or any registered number)
3. Enter password
4. Click "Sign In"
5. Should navigate to main app

### Step 4: Test Navgraha NGOs

**In Browser:**
```
http://localhost:8000/search/ngos?graha=Mangal
```

**In App:**
1. Go to AstroSeva tab
2. Enter birth details
3. Click "Generate"
4. Click "Find NGOs" for any planet
5. Should see NGO list

---

## If You Need to Create a Test User

Since signup isn't implemented yet, create a test user via API:

```powershell
# Using curl (in PowerShell)
curl -X POST http://localhost:8000/donors/register `
  -H "Content-Type: application/json" `
  -d '{\"phone_number\":\"+1234567890\",\"password\":\"Test1234\",\"email\":\"test@example.com\",\"full_name\":\"Test User\"}'
```

Then verify the user:
```powershell
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.donor import Donor
db = SessionLocal()
donor = db.query(Donor).filter(Donor.phone_number=='+1234567890').first()
if donor:
    donor.is_verified = True
    db.commit()
    print('✅ User verified')
else:
    print('❌ User not found')
db.close()
"
```

Now you can login with:
- Phone: `+1234567890`
- Password: `Test1234`

---

## Quick Test Checklist

- [ ] Expo reloaded with new login code
- [ ] Navgraha script run successfully
- [ ] Test user created and verified
- [ ] Login works with phone number
- [ ] NGOs appear for Mangal (Mars)
- [ ] AstroSeva "Find NGOs" works

---

## Summary

**What's Fixed:**
1. ✅ Login uses phone number (code updated)
2. ✅ Navgraha NGO data (script ready to run)
3. ⚠️  Signup (documented, needs implementation)

**What to Do:**
1. Run Navgraha population script
2. Test login with phone number
3. Verify NGOs appear for planets

**All done! 🎉**
