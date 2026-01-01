# Restart SevaPath to Apply Changes

## The Issue

The code changes I made to `SevaPath/services/api.service.ts` and `SevaPath/app/ngos.tsx` won't take effect until you **restart the SevaPath development server**.

---

## Quick Fix

### Step 1: Stop SevaPath

In the terminal where SevaPath is running, press:
```
Ctrl + C
```

### Step 2: Start SevaPath Again

```powershell
cd SevaPath
npm start
```

### Step 3: Wait for Server to Start

You should see:
```
Metro waiting on exp://localhost:8081
```

### Step 4: Open in Browser

```
http://localhost:8081
```

### Step 5: Navigate to NGOs Screen

Click on the NGOs tab/link in the app.

---

## Expected Result

✅ NGO list should now load with 20 NGOs
✅ Filter by cause should work
✅ Can view NGO details
✅ Can donate to NGOs

---

## If Still Empty After Restart

### Check 1: Verify Backend is Running

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?limit=5" | Select-Object -ExpandProperty Content
```

**Should return:** JSON with 5 NGOs

### Check 2: Check Browser Console

1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for errors like:
   - "Network request failed"
   - "Failed to load NGOs"
   - CORS errors

### Check 3: Verify API URL

Check that `SevaPath/constants/api.ts` has:
```typescript
const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000'  // ← Should be port 8000
  : 'https://your-production-api.com';
```

---

## Common Issues

### Issue: "Cannot connect to backend"

**Solution:** Make sure backend is running
```powershell
docker compose ps
```

### Issue: "CORS error"

**Solution:** Backend should allow localhost:8081. Check backend logs:
```powershell
docker compose logs backend
```

### Issue: Still seeing old code

**Solution:** Clear Metro bundler cache
```powershell
cd SevaPath
npm start -- --reset-cache
```

---

## Summary

**You MUST restart SevaPath for changes to take effect!**

1. Stop SevaPath (Ctrl+C)
2. Start SevaPath (`npm start`)
3. Open http://localhost:8081
4. Navigate to NGOs screen
5. Should see 20 NGOs

---

## Quick Commands

```powershell
# Stop current SevaPath (Ctrl+C in terminal)

# Restart SevaPath
cd SevaPath
npm start

# Or restart with cache clear
cd SevaPath
npm start -- --reset-cache
```

---

**After restarting, the NGO list should load successfully!** 🎉
