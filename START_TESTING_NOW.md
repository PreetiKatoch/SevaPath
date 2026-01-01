# 🚀 Start Testing Now!

## Phase 3 is Complete - Time to Test! ✅

All SevaPath screens have been updated to use the real API. Now it's time to test everything!

---

## Quick Start Testing

### Step 1: Start Backend (2 minutes)

```powershell
# Start Docker containers
docker compose up -d

# Verify backend is running
curl http://localhost:8000/health

# Should return: {"status":"healthy",...}
```

### Step 2: Configure API URL (1 minute)

Open `SevaPath/constants/api.ts` and set the correct URL:

**For iOS Simulator:**
```typescript
const API_BASE_URL = 'http://localhost:8000';
```

**For Android Emulator:**
```typescript
const API_BASE_URL = 'http://10.0.2.2:8000';
```

**For Physical Device:**
```powershell
# Find your IP
ipconfig

# Use your IP
const API_BASE_URL = 'http://192.168.x.x:8000';
```

### Step 3: Start SevaPath (2 minutes)

```powershell
# Navigate to SevaPath
cd SevaPath

# Install dependencies (if not done)
npm install

# Start Expo
npm start

# Press 'i' for iOS or 'a' for Android
```

---

## Test Checklist (15 minutes)

### ✅ Test 1: Authentication (3 min)
1. Open the app
2. Try logging in with test credentials
3. Check if token is stored
4. Verify you're redirected to tabs

**Expected:** Login works, you see the main app

### ✅ Test 2: NGO List (3 min)
1. Navigate to NGOs tab
2. Wait for NGOs to load
3. Try pull-to-refresh
4. Try filtering by cause

**Expected:** NGOs load from API, filters work

### ✅ Test 3: Donation (3 min)
1. Select an NGO
2. Choose an amount
3. Click "Pay"
4. Check success message

**Expected:** Donation creates, success message shows

### ✅ Test 4: History (2 min)
1. Navigate to History tab
2. Check if donations appear
3. Try pull-to-refresh

**Expected:** Your donation appears in history

### ✅ Test 5: Profile (2 min)
1. Navigate to Profile tab
2. Check if your email shows
3. Check donation stats
4. Try logout

**Expected:** Profile loads, stats are correct

### ✅ Test 6: Astrology (2 min)
1. Navigate to AstroSeva
2. Click "Check Dasha"
3. View recommendations

**Expected:** Recommendations load from API

---

## Common Issues & Fixes

### Issue: "Network request failed"
**Fix:** Check API_BASE_URL in `SevaPath/constants/api.ts`
- iOS: `http://localhost:8000`
- Android: `http://10.0.2.2:8000`
- Device: `http://YOUR_IP:8000`

### Issue: "401 Unauthorized"
**Fix:** Token issue - try logging out and back in

### Issue: Backend not responding
**Fix:** Check Docker
```powershell
docker compose ps
docker compose logs backend
```

### Issue: App crashes
**Fix:** Check console logs
```powershell
# In Expo terminal, look for errors
# Or check Metro bundler output
```

---

## Detailed Testing

For comprehensive testing, see:
- **`PHASE5_TESTING_GUIDE.md`** - Complete testing guide with 50+ test cases

---

## What to Look For

### ✅ Good Signs
- NGOs load from API
- Donations create successfully
- History shows real data
- Profile shows correct info
- Loading indicators appear
- Error messages are clear

### ❌ Bad Signs
- "Network request failed" errors
- Data doesn't load
- App crashes
- Blank screens
- No loading indicators

---

## Debug Mode

### Enable Console Logging

Add this to see API calls:
```typescript
// In any screen
console.log('API Response:', data);
console.log('Error:', error);
```

### Check Token Storage

```typescript
// In any screen
const token = await AsyncStorage.getItem('userToken');
console.log('Token:', token);
```

### Test API Directly

```powershell
# Test NGO list
curl http://localhost:8000/ngos

# Test health
curl http://localhost:8000/health
```

---

## Success Criteria

Phase 3 is successful if:
- ✅ Login works with real backend
- ✅ NGOs load from API
- ✅ Donations create via API
- ✅ History loads from API
- ✅ Profile loads from API
- ✅ No critical errors

---

## After Testing

### If Everything Works ✅
1. Celebrate! 🎉
2. Move to Phase 4 (Remove old frontend)
3. Then Phase 5 (Comprehensive testing)
4. Then Phase 6 (Production setup)

### If Issues Found ❌
1. Note the issues
2. Check console logs
3. Check backend logs
4. Fix issues one by one
5. Re-test

---

## Quick Reference

### Backend Commands
```powershell
docker compose up -d          # Start
docker compose down           # Stop
docker compose ps             # Status
docker compose logs backend   # Logs
```

### SevaPath Commands
```powershell
cd SevaPath                   # Navigate
npm install                   # Install
npm start                     # Start
npm run ios                   # iOS
npm run android               # Android
```

### Test Commands
```powershell
curl http://localhost:8000/health     # Health check
curl http://localhost:8000/ngos       # List NGOs
curl http://localhost:8000/api        # API root
```

---

## Documentation

- `PHASE3_IMPLEMENTATION_COMPLETE.md` - What was done
- `PHASE3_COMPLETE_SUMMARY.md` - Quick summary
- `PHASE5_TESTING_GUIDE.md` - Comprehensive testing
- `START_HERE_SEVAPATH.md` - Quick start guide

---

## Need Help?

1. Check backend logs: `docker compose logs backend`
2. Check console in Expo
3. Verify API_BASE_URL is correct
4. Test API with curl first
5. Check documentation files

---

## Let's Go! 🚀

**You're ready to test!**

1. Start backend: `docker compose up -d`
2. Start SevaPath: `cd SevaPath && npm start`
3. Open app and test!

**Good luck! The integration is complete, now let's make sure it works perfectly!**
