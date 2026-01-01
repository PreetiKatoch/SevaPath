# Run Navgraha NGO Population Script - Quick Guide

## ✅ Script Fixed and Ready

The `populate_navgraha_ngos.py` script has been fixed and is ready to run.

**Bugs Fixed:**
- ✅ Changed `NGO.approval_status` → `NGO.status == NGOStatus.APPROVED`
- ✅ Changed `graha` → `planet` (matches model)
- ✅ Changed `ngo.cause` → `ngo.causes[0]` (JSON array)
- ✅ Added `NGOStatus` import

---

## Run the Script Now

```powershell
# Make sure Docker is running
docker compose up -d

# Run the population script
docker compose exec backend python populate_navgraha_ngos.py
```

---

## Expected Output

```
============================================================
  NAVGRAHA NGO TAG POPULATION SCRIPT
============================================================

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
   Budh       :  14 NGOs
   Guru       :  18 NGOs
   Shukra     :  10 NGOs
   Shani      :   7 NGOs
   Rahu       :   3 NGOs
   Ketu       :   3 NGOs

🎉 Navgraha NGO tagging complete!
```

---

## Test After Running

### Test 1: Browser
```
http://localhost:8000/search/ngos?dasha_planet=Mangal
```

### Test 2: SevaPath App
1. Open AstroSeva tab
2. Generate dasha periods
3. Click "Find NGOs" for any planet
4. Should see NGO list

---

## If No NGOs Found

If you get "No approved NGOs found", populate NGOs first:

```powershell
# Option 1: Populate Himachal NGOs
docker compose exec backend python populate_himachal_ngos.py

# Option 2: Populate test NGOs
docker compose exec backend python populate_test_ngos.py
```

Then run the Navgraha script again.

---

## Full Documentation

See `POPULATE_NAVGRAHA_NGOS_GUIDE.md` for:
- Detailed explanation of planet mappings
- Troubleshooting guide
- Database schema
- Testing instructions

---

**Ready to run! 🚀**
