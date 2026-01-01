# Testing Navgraha NGO Data - Step by Step

## Problem

You're trying `localhost:8081/ngos?graha=Mangal` but getting no results.

**Issues:**
1. ❌ Wrong port: `8081` is SevaPath (Expo), not the API
2. ❌ Wrong parameter: Should be `dasha_planet` not `graha`
3. ❓ Data might not be populated yet

---

## Solution: Step-by-Step Testing

### Step 1: Check Backend is Running

```powershell
# Check if backend container is running
docker compose ps

# Should show:
# ngo-backend    running    0.0.0.0:8000->8000/tcp
```

### Step 2: Test Backend API Directly

**Correct URL:**
```
http://localhost:8000/search/ngos?dasha_planet=Mangal
```

**Test in browser or PowerShell:**
```powershell
# Using curl
curl http://localhost:8000/search/ngos?dasha_planet=Mangal

# Or using Invoke-WebRequest
Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?dasha_planet=Mangal" | Select-Object -ExpandProperty Content
```

---

### Step 3: Check if NGOs Exist

```powershell
# Check if any NGOs exist in database
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
db = SessionLocal()
total = db.query(NGO).count()
approved = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).count()
print(f'Total NGOs: {total}')
print(f'Approved NGOs: {approved}')
db.close()
"
```

**Expected output:**
```
Total NGOs: 40
Approved NGOs: 40
```

**If you see 0 NGOs:** You need to populate NGOs first!

---

### Step 4: Populate NGOs (If Needed)

```powershell
# Populate Himachal NGOs
docker compose exec backend python populate_himachal_ngos.py
```

**Expected output:**
```
✅ Successfully created 40 NGOs
```

---

### Step 5: Check if Navgraha Tags Exist

```powershell
# Check if Navgraha tags exist
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo_dasha_tag import NGODashaTag
db = SessionLocal()
total_tags = db.query(NGODashaTag).count()
mangal_tags = db.query(NGODashaTag).filter(NGODashaTag.planet == 'Mangal').count()
print(f'Total Navgraha tags: {total_tags}')
print(f'Mangal tags: {mangal_tags}')
db.close()
"
```

**Expected output:**
```
Total Navgraha tags: 80
Mangal tags: 8
```

**If you see 0 tags:** Run the Navgraha population script!

---

### Step 6: Run Navgraha Population Script

```powershell
# Run the fixed script
docker compose exec backend python populate_navgraha_ngos.py
```

**Expected output:**
```
🔮 Starting Navgraha NGO Tag Population...
============================================================
📊 Found 40 approved NGOs

✓ Himachal Education Trust              | Cause: Education            → Budh, Guru
✓ Health for All Foundation             | Cause: Healthcare           → Surya, Chandra
...

============================================================
✅ Successfully created 80 Navgraha tags
✅ Tagged 40 NGOs

📊 Tags by Planet:
------------------------------------------------------------
   Surya      :  12 NGOs
   Chandra    :  15 NGOs
   Mangal     :   8 NGOs
   ...
```

---

### Step 7: Test API Again

```powershell
# Test Mangal (Mars) NGOs
curl http://localhost:8000/search/ngos?dasha_planet=Mangal

# Test Guru (Jupiter) NGOs
curl http://localhost:8000/search/ngos?dasha_planet=Guru

# Test all NGOs (no filter)
curl http://localhost:8000/search/ngos
```

**Expected response:**
```json
{
  "results": [
    {
      "id": "abc-123",
      "name": "Disaster Relief Foundation",
      "causes": ["Disaster Relief"],
      "city": "Shimla",
      "state": "Himachal Pradesh",
      "rating": {
        "overall": 4.5
      }
    }
  ],
  "total": 8,
  "limit": 20,
  "offset": 0,
  "has_more": false
}
```

---

## Quick Diagnostic Script

Run this to check everything at once:

```powershell
# Save this as check_navgraha_data.ps1
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.models.ngo_dasha_tag import NGODashaTag

db = SessionLocal()

print('=' * 60)
print('NAVGRAHA DATA DIAGNOSTIC')
print('=' * 60)
print()

# Check NGOs
total_ngos = db.query(NGO).count()
approved_ngos = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).count()
print(f'✓ Total NGOs: {total_ngos}')
print(f'✓ Approved NGOs: {approved_ngos}')
print()

# Check Tags
total_tags = db.query(NGODashaTag).count()
print(f'✓ Total Navgraha tags: {total_tags}')
print()

# Check each planet
planets = ['Surya', 'Chandra', 'Mangal', 'Budh', 'Guru', 'Shukra', 'Shani', 'Rahu', 'Ketu']
print('Tags by Planet:')
for planet in planets:
    count = db.query(NGODashaTag).filter(NGODashaTag.planet == planet).count()
    print(f'  {planet:10} : {count:3} NGOs')

print()
print('=' * 60)

if total_ngos == 0:
    print('❌ NO NGOs FOUND!')
    print('   Run: docker compose exec backend python populate_himachal_ngos.py')
elif total_tags == 0:
    print('❌ NO NAVGRAHA TAGS FOUND!')
    print('   Run: docker compose exec backend python populate_navgraha_ngos.py')
else:
    print('✅ DATA LOOKS GOOD!')
    print('   Test: http://localhost:8000/search/ngos?dasha_planet=Mangal')

db.close()
"
```

---

## Common Issues & Solutions

### Issue 1: "Connection refused"

**Problem:** Backend not running

**Solution:**
```powershell
docker compose up -d
```

### Issue 2: Empty response `{"results": [], "total": 0}`

**Problem:** No NGOs or no tags in database

**Solution:**
```powershell
# Step 1: Populate NGOs
docker compose exec backend python populate_himachal_ngos.py

# Step 2: Populate Navgraha tags
docker compose exec backend python populate_navgraha_ngos.py
```

### Issue 3: "404 Not Found"

**Problem:** Wrong URL

**Solutions:**
- ✅ Use: `http://localhost:8000/search/ngos?dasha_planet=Mangal`
- ❌ Not: `http://localhost:8081/ngos?graha=Mangal`
- ❌ Not: `http://localhost:8000/ngos?graha=Mangal`

### Issue 4: SevaPath app shows no NGOs

**Problem:** App might be using wrong API endpoint

**Check:** `SevaPath/constants/api.ts`
```typescript
NGO_SEARCH: `${API_BASE_URL}/search/ngos`,
```

---

## Correct URLs Reference

| Purpose | URL | Parameter |
|---------|-----|-----------|
| Backend API | `http://localhost:8000` | - |
| Search NGOs | `http://localhost:8000/search/ngos` | `?dasha_planet=Mangal` |
| SevaPath App | `http://localhost:8081` | - |
| API Docs | `http://localhost:8000/docs` | - |

---

## Test All Planets

```powershell
# Test each planet
$planets = @('Surya', 'Chandra', 'Mangal', 'Budh', 'Guru', 'Shukra', 'Shani', 'Rahu', 'Ketu')

foreach ($planet in $planets) {
    Write-Host "Testing $planet..." -ForegroundColor Cyan
    $response = Invoke-WebRequest -Uri "http://localhost:8000/search/ngos?dasha_planet=$planet"
    $data = $response.Content | ConvertFrom-Json
    Write-Host "  Found: $($data.total) NGOs" -ForegroundColor Green
}
```

---

## Summary

**To get NGOs for Mangal:**

1. ✅ Use correct URL: `http://localhost:8000/search/ngos?dasha_planet=Mangal`
2. ✅ Ensure backend is running: `docker compose ps`
3. ✅ Populate NGOs: `docker compose exec backend python populate_himachal_ngos.py`
4. ✅ Populate tags: `docker compose exec backend python populate_navgraha_ngos.py`
5. ✅ Test: Open browser to `http://localhost:8000/search/ngos?dasha_planet=Mangal`

**Quick test:**
```powershell
curl http://localhost:8000/search/ngos?dasha_planet=Mangal
```

You should see JSON with NGO data!
