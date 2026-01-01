# SevaPath NGO List - Debugging Guide

## Important Understanding

**`http://localhost:8081/ngos` will NOT work!**

Here's why:
- `localhost:8081` is the **Expo dev server** (serves JavaScript bundles)
- It does NOT serve individual routes like `/ngos`
- You need to open the **app** in a browser/simulator and navigate to the NGOs screen

---

## How to Properly Test SevaPath

### Step 1: Open the App

**In Browser:**
```
http://localhost:8081
```

This opens the Expo dev tools, which then loads your React Native app.

### Step 2: Navigate to NGOs Screen

Once the app loads:
1. Look for the NGOs tab/button in the navigation
2. Click on it
3. The app will call the backend API internally
4. NGOs should load

---

## Debugging Steps

### Check 1: Is Backend API Working?

```powershell
# This SHOULD work (backend API)
Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?limit=5" | Select-Object -ExpandProperty Content
```

**Expected:** JSON with 5 NGOs

### Check 2: Is SevaPath Running?

```powershell
# Check if Expo dev server is running
# Look for output like: "Metro waiting on exp://localhost:8081"
```

### Check 3: Open Browser Console

1. Open http://localhost:8081 in browser
2. Press F12 to open DevTools
3. Go to **Console** tab
4. Navigate to NGOs screen in the app
5. Look for errors:
   - "Failed to load NGOs"
   - "Network request failed"
   - "Cannot connect to backend"

### Check 4: Check Network Tab

1. In DevTools, go to **Network** tab
2. Navigate to NGOs screen
3. Look for request to `http://localhost:8000/search/ngos`
4. Check if request is made and what response it gets

---

## Common Issues

### Issue 1: "Network request failed"

**Cause:** App can't reach backend

**Check:**
```powershell
# Is backend running?
docker compose ps

# Test backend directly
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

**Solution:** Start backend
```powershell
docker compose up -d
```

### Issue 2: Empty NGO List (No Errors)

**Cause:** Backend returns empty results

**Check:**
```powershell
# Check if NGOs exist in database
docker compose exec backend python -c "from src.database import SessionLocal; from src.models.ngo import NGO; db = SessionLocal(); print(f'NGOs: {db.query(NGO).count()}'); db.close()"
```

**Solution:** Populate NGOs
```powershell
docker compose exec backend python populate_himachal_ngos.py
```

### Issue 3: CORS Error

**Cause:** Backend not allowing requests from localhost:8081

**Check console for:**
```
Access to fetch at 'http://localhost:8000/search/ngos' from origin 'http://localhost:8081' has been blocked by CORS policy
```

**Solution:** Check backend CORS settings (should already allow localhost)

### Issue 4: Wrong API URL

**Check:** `SevaPath/constants/api.ts`

Should have:
```typescript
const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000'  // ← Port 8000, not 8081
  : 'https://your-production-api.com';
```

---

## Step-by-Step Debugging

### 1. Verify Backend is Working

```powershell
# Test backend API directly
Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?limit=5" | Select-Object -ExpandProperty Content
```

**If this fails:** Backend is not running or has issues
**If this works:** Backend is fine, issue is in SevaPath

### 2. Check SevaPath Console

1. Open http://localhost:8081
2. Open DevTools (F12)
3. Go to Console tab
4. Navigate to NGOs screen
5. Look for errors

**Common errors:**
- `Failed to load NGOs` - API call failed
- `Network request failed` - Can't reach backend
- `Unexpected token` - JSON parsing error

### 3. Check Network Requests

1. In DevTools, go to Network tab
2. Navigate to NGOs screen
3. Look for request to `/search/ngos`

**If no request is made:**
- Code might not be calling the API
- Check if `loadNGOs()` function is being called

**If request fails:**
- Check the error message
- Check the response status code

### 4. Add Console Logs

Temporarily add logs to see what's happening:

Edit `SevaPath/app/ngos.tsx`:
```typescript
const loadNGOs = async () => {
  try {
    console.log('🔍 Loading NGOs...');
    setLoading(true);
    setError(null);
    
    const params: any = { limit: 50 };
    
    if (selectedCause !== 'all') {
      params.cause = selectedCause;
    }
    
    console.log('📤 Calling API with params:', params);
    const response = await ApiService.getNGOs(params);
    console.log('📥 API Response:', response);
    
    // Handle search API response format (has results array)
    const ngoList = response.results || response;
    console.log('📋 NGO List:', ngoList);
    
    // ... rest of code
  } catch (error: any) {
    console.error('❌ Failed to load NGOs:', error);
    // ... rest of error handling
  }
};
```

Then check console for these logs.

---

## What Should Happen

### Correct Flow

```
1. User opens http://localhost:8081
   ↓
2. Expo loads React Native app
   ↓
3. User navigates to NGOs screen
   ↓
4. App calls loadNGOs()
   ↓
5. loadNGOs() calls ApiService.getNGOs()
   ↓
6. ApiService makes fetch request to http://localhost:8000/search/ngos
   ↓
7. Backend returns JSON with NGO list
   ↓
8. App displays NGOs
```

### Where It Might Break

- **Step 6:** If backend is not running
- **Step 6:** If API URL is wrong
- **Step 7:** If database is empty
- **Step 8:** If response format is unexpected

---

## Quick Test Script

Save this as `test_sevapath_ngo.ps1`:

```powershell
Write-Host "=== SevaPath NGO List Debugging ===" -ForegroundColor Cyan
Write-Host ""

# Test 1: Backend API
Write-Host "Test 1: Backend API" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?limit=5"
    $data = $response.Content | ConvertFrom-Json
    Write-Host "✅ Backend API working - Found $($data.total) NGOs" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend API failed: $_" -ForegroundColor Red
}

Write-Host ""

# Test 2: Database
Write-Host "Test 2: Database" -ForegroundColor Yellow
docker compose exec backend python -c "from src.database import SessionLocal; from src.models.ngo import NGO; db = SessionLocal(); count = db.query(NGO).count(); print(f'NGOs in database: {count}'); db.close()"

Write-Host ""

# Test 3: Docker Status
Write-Host "Test 3: Docker Status" -ForegroundColor Yellow
docker compose ps

Write-Host ""
Write-Host "=== Next Steps ===" -ForegroundColor Cyan
Write-Host "1. Open http://localhost:8081 in browser"
Write-Host "2. Open DevTools (F12)"
Write-Host "3. Navigate to NGOs screen"
Write-Host "4. Check Console for errors"
```

Run it:
```powershell
.\test_sevapath_ngo.ps1
```

---

## Summary

**DON'T test:** `http://localhost:8081/ngos` (won't work)

**DO test:**
1. Backend API: `http://localhost:8000/search/ngos`
2. SevaPath app: `http://localhost:8081` then navigate to NGOs

**Check:**
- Backend is running
- Database has NGOs
- Browser console for errors
- Network tab for API calls

**The app needs to make the API call internally - you can't test routes directly on the Expo dev server.**
