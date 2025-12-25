# Populate Himachal Pradesh NGOs with Dasha Tags

## Overview

This script creates 20 NGOs in Himachal Pradesh, each tagged with specific planetary dashas based on their cause. This enables the Vedic Astrology donation recommendation feature.

## What This Script Does

1. **Creates 20 NGOs** in various cities across Himachal Pradesh
2. **Tags each NGO** with relevant planets (Navagraha) based on their cause
3. **Enables Dasha-based recommendations** for donors

## Planet-Cause Mapping

The script uses Vedic Astrology principles to map planets to causes:

| Planet | Associated Causes |
|--------|-------------------|
| **Sun** | Education, Leadership Development |
| **Moon** | Healthcare, Mental Health, Women Empowerment |
| **Mars** | Disaster Relief, Emergency Services |
| **Mercury** | Education, Communication, Technology |
| **Jupiter** | Religious, Spiritual Development, Education |
| **Venus** | Arts & Culture, Women Empowerment, Environment |
| **Saturn** | Rural Development, Labor Welfare, Infrastructure |
| **Rahu** | Technology, Innovation, Modern Healthcare |
| **Ketu** | Spiritual Development, Animal Welfare, Meditation |

## NGOs Created

The script creates diverse NGOs including:
- Educational institutions
- Healthcare centers
- Spiritual retreats
- Wildlife conservation
- Women empowerment organizations
- Technology initiatives
- Arts & culture foundations
- Rural development trusts

## How to Run

### Option 1: Copy and Run in Docker (Recommended)

```powershell
# Step 1: Copy the script to Docker container
docker cp populate_himachal_dasha_ngos.py ngo-backend:/app/

# Step 2: Run the script inside Docker
docker compose exec backend python populate_himachal_dasha_ngos.py
```

### Option 2: Update .dockerignore and Rebuild

The script is already allowed in `.dockerignore` (populate_*.py pattern is commented out).

```powershell
# Rebuild the backend
docker compose build backend
docker compose up -d backend

# Run the script
docker compose exec backend python populate_himachal_dasha_ngos.py
```

## Expected Output

```
================================================================================
Creating 20 NGOs in Himachal Pradesh with Dasha Remedy Tags
================================================================================

[OK] 1. Himalayan Wisdom Academy
     Cause: Education
     Location: Shimla, Himachal Pradesh
     Registration: NGO2024041
     PAN: AAHD00001C
     Rating: 4.0/5.0
     Dasha Tags: Sun, Mercury, Jupiter

[OK] 2. Mountain Mother Healthcare
     Cause: Healthcare
     Location: Dharamshala, Himachal Pradesh
     Registration: NGO2024042
     PAN: AAHD00002C
     Rating: 4.3/5.0
     Dasha Tags: Moon, Rahu

... (18 more NGOs)

================================================================================
Successfully created 20 NGOs with 42 Dasha tags
================================================================================

Summary by Cause:
  Animal Welfare: 3 NGOs
  Arts & Culture: 2 NGOs
  Disaster Relief: 1 NGOs
  Education: 2 NGOs
  Environment: 1 NGOs
  Healthcare: 2 NGOs
  Religious: 1 NGOs
  Rural Development: 2 NGOs
  Spiritual Development: 3 NGOs
  Technology: 2 NGOs
  Women Empowerment: 2 NGOs

Summary by Planet (Dasha Tags):
  Jupiter: 6 NGOs
  Ketu: 6 NGOs
  Mercury: 4 NGOs
  Moon: 6 NGOs
  Rahu: 4 NGOs
  Saturn: 2 NGOs
  Sun: 2 NGOs
  Venus: 6 NGOs
  Mars: 1 NGOs

Summary by City:
  Bilaspur: 2 NGOs
  Chamba: 3 NGOs
  Dharamshala: 2 NGOs
  Hamirpur: 2 NGOs
  Kullu: 2 NGOs
  Mandi: 2 NGOs
  Manali: 2 NGOs
  Shimla: 2 NGOs
  Solan: 2 NGOs
  Una: 2 NGOs

All NGOs are APPROVED and ready to receive donations
Default password for all NGOs: password123

Total NGOs in database: 20
Total Dasha tags in database: 42
```

## How Dasha Matching Works

### For Donors

1. **Donor adds birth details** (date, time, place)
2. **System calculates Mahadasha and Antardasha**
3. **Donor gets personalized recommendations** based on their current dasha
4. **NGOs with matching planet tags appear** in recommendations

### Example Flow

```
Donor Birth Details:
  Date: 1990-05-15
  Time: 10:30 AM
  Place: Mumbai

Calculated Dasha:
  Mahadasha: Moon
  Antardasha: Venus

Recommended NGOs:
  ✓ Mountain Mother Healthcare (Moon tag)
  ✓ Hill Women Artisans Collective (Moon, Venus tags)
  ✓ Himalayan Forest Conservation (Venus tag)
  ✓ Girl Child Education Himachal (Moon, Venus tags)
```

## Verification

### Check NGOs Created

```powershell
# List all NGOs in Himachal Pradesh
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo import NGO

db = SessionLocal()
ngos = db.query(NGO).filter(NGO.state == 'Himachal Pradesh').all()
print(f'Total NGOs in Himachal Pradesh: {len(ngos)}')
for ngo in ngos:
    print(f'  - {ngo.name} ({ngo.city})')
db.close()
"
```

### Check Dasha Tags

```powershell
# List all dasha tags
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo_dasha_tag import NGODashaTag
from sqlalchemy import func

db = SessionLocal()
tags = db.query(NGODashaTag.planet, func.count(NGODashaTag.id)).group_by(NGODashaTag.planet).all()
print('Dasha Tags by Planet:')
for planet, count in tags:
    print(f'  {planet}: {count} NGOs')
db.close()
"
```

## Testing the Feature

### Step 1: Register a Donor

```powershell
python test_docker_registration.py
```

### Step 2: Verify the Donor

```powershell
docker cp force_verify_donor.py ngo-backend:/app/
docker compose exec backend python force_verify_donor.py --phone +919999999999
```

### Step 3: Add Birth Details

Visit: http://localhost:8000/birth-details

Enter:
- Date of Birth: 1990-05-15
- Time of Birth: 10:30
- Place of Birth: Mumbai

### Step 4: View Recommendations

Visit: http://localhost:8000/recommendations

You should see NGOs matching your Mahadasha and Antardasha!

## Troubleshooting

### Error: "Script not found"

**Solution**: Copy the script to the container first
```powershell
docker cp populate_himachal_dasha_ngos.py ngo-backend:/app/
```

### Error: "NGO already exists"

**Solution**: The script skips existing NGOs. This is normal if you've run it before.

### Error: "Cannot connect to database"

**Solution**: Make sure Docker containers are running
```powershell
docker compose ps
docker compose up -d
```

### Want to Start Fresh?

To delete all NGOs and start over:
```powershell
docker compose exec backend python -c "
from src.database import SessionLocal
from src.models.ngo import NGO
from src.models.ngo_dasha_tag import NGODashaTag

db = SessionLocal()
db.query(NGODashaTag).delete()
db.query(NGO).delete()
db.commit()
print('All NGOs and tags deleted')
db.close()
"
```

Then run the populate script again.

## Summary

| Item | Value |
|------|-------|
| NGOs Created | 20 |
| Location | Himachal Pradesh (10 cities) |
| Dasha Tags | ~42 (multiple planets per NGO) |
| Causes Covered | 11 different causes |
| Status | All APPROVED |
| Default Password | password123 |

## Next Steps

1. ✅ Run the script to create NGOs
2. ✅ Register a test donor
3. ✅ Add donor's birth details
4. ✅ View personalized recommendations
5. ✅ Make a donation to a recommended NGO

---

**The Vedic Astrology donation recommendation feature is now ready to test!**
