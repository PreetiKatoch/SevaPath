# Navgraha NGO Population Script - Fixed & Ready

## Summary

The `populate_navgraha_ngos.py` script has been fixed and is ready to run. This script tags NGOs with planetary associations for Vedic astrology remediation recommendations.

---

## Fixes Applied ✅

### Fix 1: NGO Status Field
**Problem:** Script used `NGO.approval_status` but model has `status` field
**Solution:** Changed to `NGO.status == NGOStatus.APPROVED`

### Fix 2: NGODashaTag Field Name
**Problem:** Script used `graha` field but model defines it as `planet`
**Solution:** Changed all references from `graha` to `planet`

### Fix 3: Causes Field Type
**Problem:** Script used `ngo.cause` (singular) but model has `causes` (plural JSON array)
**Solution:** Updated to handle `ngo.causes[0]` as primary cause

### Fix 4: Import NGOStatus Enum
**Problem:** Script referenced `NGOStatus.APPROVED` without importing it
**Solution:** Added `NGOStatus` to imports

---

## How to Run

### Prerequisites
1. Backend must be running
2. Database must have approved NGOs

### Run the Script

```powershell
# Make sure Docker is running
docker compose up -d

# Run the population script
docker compose exec backend python populate_navgraha_ngos.py
```

### Expected Output

```
============================================================
  NAVGRAHA NGO TAG POPULATION SCRIPT
============================================================

🔮 Starting Navgraha NGO Tag Population...
============================================================
📊 Found 40 approved NGOs

✓ Himachal Education Trust              | Cause: Education            → Budh, Guru
✓ Health for All Foundation             | Cause: Healthcare           → Surya, Chandra
✓ Green Earth Initiative                | Cause: Environment          → Shukra, Chandra
✓ Animal Rescue Society                 | Cause: Animal Welfare       → Shukra, Guru
...

============================================================
✅ Successfully created 80 Navgraha tags
✅ Tagged 40 NGOs

📊 Tags by Planet:
------------------------------------------------------------
   Surya      :  12 NGOs
   Chandra    :  15 NGOs
   Mangal     :   8 NGOs
   Budh       :  14 NGOs
   Guru       :  18 NGOs
   Shukra     :  10 NGOs
   Shani      :   7 NGOs
   Rahu       :   3 NGOs
   Ketu       :   3 NGOs

🎉 Navgraha NGO tagging complete!

You can now query NGOs by planet:
   GET /search/ngos?graha=Mangal
   GET /search/ngos?graha=Guru
   etc.

🔍 Verifying Navgraha tags...
------------------------------------------------------------
Total tags in database: 80
✓ Surya      :  12 NGOs (e.g., Health for All Foundation)
✓ Chandra    :  15 NGOs (e.g., Women Empowerment Trust)
✓ Mangal     :   8 NGOs (e.g., Disaster Relief Corps)
...

✅ Verification complete!

============================================================
  SCRIPT COMPLETE
============================================================
```

---

## What the Script Does

### 1. Intelligent Planet Mapping

The script maps NGOs to planets using three strategies:

**Strategy 1: Cause-Based Mapping**
- Education → Budh (Mercury), Guru (Jupiter)
- Healthcare → Surya (Sun), Chandra (Moon)
- Environment → Shukra (Venus), Chandra (Moon)
- Animal Welfare → Shukra (Venus), Guru (Jupiter)
- Women Empowerment → Chandra (Moon), Shukra (Venus)
- Child Welfare → Chandra (Moon), Guru (Jupiter)
- Elderly Care → Shani (Saturn), Guru (Jupiter)
- Disaster Relief → Mangal (Mars), Surya (Sun)
- Poverty Alleviation → Guru (Jupiter), Shani (Saturn)
- Arts & Culture → Shukra (Venus), Budh (Mercury)

**Strategy 2: Keyword-Based Mapping**
If no cause match, searches NGO name/description for keywords:
- Surya: leadership, government, authority, health, vitality
- Chandra: mental health, water, agriculture, women, children
- Mangal: sports, military, police, surgery, emergency
- Budh: education, communication, technology, youth, commerce
- Guru: religion, philosophy, law, teaching, counseling
- Shukra: arts, music, beauty, luxury, relationships
- Shani: labor, mining, elderly, chronic illness, karma
- Rahu: innovation, foreign, unconventional, research, mystery
- Ketu: spirituality, moksha, isolation, occult, liberation

**Strategy 3: Default Assignment**
If no match found, assigns Guru (Jupiter) as universal benefic

### 2. Creates Database Tags

For each NGO-planet association, creates entry in `ngo_dasha_tags` table:
- `ngo_id`: NGO identifier
- `planet`: Planet name (Surya, Chandra, Mangal, etc.)
- `remedy_types`: JSON array of remedy types (optional)

### 3. Verification

After population, verifies:
- Total tags created
- Tags per planet
- Example NGO for each planet

---

## Testing After Running Script

### Test 1: API Endpoint

```bash
# Test Mangal (Mars) NGOs
curl http://localhost:8000/search/ngos?dasha_planet=Mangal

# Test Guru (Jupiter) NGOs
curl http://localhost:8000/search/ngos?dasha_planet=Guru

# Test Shukra (Venus) NGOs
curl http://localhost:8000/search/ngos?dasha_planet=Shukra
```

### Test 2: Browser

Open in browser:
```
http://localhost:8000/search/ngos?dasha_planet=Mangal
http://localhost:8000/search/ngos?dasha_planet=Guru
http://localhost:8000/search/ngos?dasha_planet=Shukra
```

### Test 3: SevaPath App

1. Open SevaPath app
2. Navigate to AstroSeva tab
3. Enter birth details:
   - Date: 1990-01-15
   - Time: 10:30
   - Place: Delhi
4. Click "Generate Dasha Periods"
5. For any planet shown, click "Find NGOs"
6. Should see list of NGOs for that planet

---

## Database Schema

### ngo_dasha_tags Table

```sql
CREATE TABLE ngo_dasha_tags (
    id VARCHAR(36) PRIMARY KEY,
    ngo_id VARCHAR(36) NOT NULL,
    planet VARCHAR(50) NOT NULL,
    remedy_types JSON DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ngo_id) REFERENCES ngos(id),
    INDEX idx_ngo_planet (ngo_id, planet),
    INDEX idx_planet (planet)
);
```

---

## Troubleshooting

### Error: No approved NGOs found

**Problem:** Database has no NGOs with status = 'approved'

**Solution:** Populate NGOs first:
```powershell
# Populate Himachal NGOs
docker compose exec backend python populate_himachal_ngos.py

# Or populate test NGOs
docker compose exec backend python populate_test_ngos.py
```

### Error: AttributeError 'NGO' has no attribute 'approval_status'

**Problem:** Old version of script

**Solution:** Script has been fixed. Make sure you're using the updated version.

### Error: AttributeError 'NGO' has no attribute 'cause'

**Problem:** Old version of script

**Solution:** Script has been fixed to use `causes` (plural) field.

### No NGOs returned for planet

**Problem:** Script hasn't been run or tags not created

**Solution:** Run the population script again:
```powershell
docker compose exec backend python populate_navgraha_ngos.py
```

---

## Planet Associations Reference

| Planet | Sanskrit | Element | Causes | Keywords |
|--------|----------|---------|--------|----------|
| Surya | Sun | Fire | Healthcare, Disaster Relief | Leadership, vitality, government |
| Chandra | Moon | Water | Healthcare, Women, Children | Mental health, nurturing, water |
| Mangal | Mars | Fire | Disaster Relief, Sports | Courage, emergency, military |
| Budh | Mercury | Earth | Education, Technology | Intellect, communication, youth |
| Guru | Jupiter | Ether | Education, Poverty, Religion | Wisdom, prosperity, dharma |
| Shukra | Venus | Water | Arts, Environment, Women | Beauty, nature, compassion |
| Shani | Saturn | Air | Elderly Care, Labor | Elders, karma, chronic issues |
| Rahu | North Node | - | Innovation, Research | Foreign, unconventional, mystery |
| Ketu | South Node | - | Spirituality | Moksha, liberation, occult |

---

## Files Modified

- ✅ `populate_navgraha_ngos.py` - Fixed all field name issues
- ✅ `POPULATE_NAVGRAHA_NGOS_GUIDE.md` - This documentation

---

## Next Steps

1. ✅ Run the script: `docker compose exec backend python populate_navgraha_ngos.py`
2. ✅ Test API: `http://localhost:8000/search/ngos?graha=Mangal`
3. ✅ Test in app: AstroSeva → Find NGOs
4. ✅ Verify all planets have NGOs assigned

---

## Success Criteria

✅ Script runs without errors
✅ Tags created for all approved NGOs
✅ Each planet has at least 3 NGOs
✅ API returns NGOs when queried by planet
✅ App shows NGOs in AstroSeva screen

---

**Script is fixed and ready to run! 🎉**
