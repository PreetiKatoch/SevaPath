# Alternatives to Vedicastro Python Library

**Date:** December 23, 2024  
**Current Library:** `vedicastro==0.2.1` (requires C++ compilation)

---

## What Vedicastro Provides

Based on your code, vedicastro is used for:
1. **Vimshottari Dasha calculations** (Mahadasha and Antardasha periods)
2. **Birth chart calculations** (using Swiss Ephemeris via pyswisseph)
3. **120-year dasha cycle generation**

---

## Alternative Solutions

### ✅ Option 1: Use pyswisseph Directly (Recommended)

**Install:**
```powershell
# Same C++ issue, but more widely supported
pip install pyswisseph
```

**Pros:**
- ✅ Industry standard for astronomical calculations
- ✅ More mature and stable than vedicastro
- ✅ Better documentation
- ✅ Used by professional astrology software
- ✅ Direct control over calculations

**Cons:**
- ❌ Still requires C++ compiler on Windows
- ❌ Need to implement Vimshottari Dasha logic yourself
- ❌ More code to write

**Implementation:**
```python
import swisseph as swe
from datetime import datetime, date

def calculate_moon_nakshatra(birth_datetime, latitude, longitude):
    """Calculate Moon's nakshatra at birth"""
    # Convert to Julian Day
    jd = swe.julday(
        birth_datetime.year,
        birth_datetime.month,
        birth_datetime.day,
        birth_datetime.hour + birth_datetime.minute/60.0
    )
    
    # Calculate Moon position
    moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]  # Longitude in degrees
    
    # Calculate nakshatra (27 nakshatras, each 13°20')
    nakshatra_num = int(moon_pos / 13.333333) + 1
    nakshatra_pada = int((moon_pos % 13.333333) / 3.333333) + 1
    
    return nakshatra_num, nakshatra_pada

def calculate_vimshottari_dasha(birth_date, moon_nakshatra):
    """Calculate Vimshottari Dasha periods"""
    # Dasha sequence and durations (in years)
    dasha_sequence = [
        ('Ketu', 7), ('Venus', 20), ('Sun', 6), ('Moon', 10),
        ('Mars', 7), ('Rahu', 18), ('Jupiter', 16), ('Saturn', 19), ('Mercury', 17)
    ]
    
    # Starting dasha based on Moon's nakshatra
    start_index = (moon_nakshatra - 1) % 9
    
    # Calculate periods...
    # (Implementation details)
```

---

### ✅ Option 2: Use flatlib (Pure Python, No Compilation)

**Install:**
```powershell
pip install flatlib
```

**Pros:**
- ✅ Pure Python (no C++ compiler needed!)
- ✅ Works on Windows without issues
- ✅ Supports Vedic astrology
- ✅ Easy to install
- ✅ Good documentation

**Cons:**
- ❌ Less accurate than Swiss Ephemeris
- ❌ Slower calculations
- ❌ May need to implement Vimshottari Dasha logic

**Implementation:**
```python
from flatlib.datetime import Datetime
from flatlib.geopos import GeoPos
from flatlib.chart import Chart
from flatlib import const

def calculate_chart(birth_date, birth_time, latitude, longitude):
    """Calculate birth chart using flatlib"""
    # Create datetime
    dt = Datetime(
        f'{birth_date.year}/{birth_date.month}/{birth_date.day}',
        f'{birth_time.hour}:{birth_time.minute}:00',
        '+00:00'
    )
    
    # Create position
    pos = GeoPos(latitude, longitude)
    
    # Calculate chart
    chart = Chart(dt, pos, IDs=const.LIST_OBJECTS)
    
    # Get Moon position
    moon = chart.get(const.MOON)
    
    return chart, moon
```

---

### ✅ Option 3: Use astropy + Custom Logic (Most Flexible)

**Install:**
```powershell
pip install astropy
```

**Pros:**
- ✅ Pure Python (no compilation!)
- ✅ NASA-quality astronomical calculations
- ✅ Very well maintained
- ✅ Excellent documentation
- ✅ Works on all platforms

**Cons:**
- ❌ Not specifically for astrology
- ❌ Need to implement all Vedic astrology logic
- ❌ More work upfront

**Implementation:**
```python
from astropy.time import Time
from astropy.coordinates import solar_system_ephemeris, get_body
from astropy.coordinates import EarthLocation
import astropy.units as u

def calculate_moon_position(birth_datetime, latitude, longitude):
    """Calculate Moon position using astropy"""
    # Create time object
    t = Time(birth_datetime)
    
    # Create location
    loc = EarthLocation(lat=latitude*u.deg, lon=longitude*u.deg)
    
    # Calculate Moon position
    with solar_system_ephemeris.set('builtin'):
        moon = get_body('moon', t, loc)
    
    return moon.ra.degree, moon.dec.degree
```

---

### ✅ Option 4: Use Kerykeion (Modern, Pure Python)

**Install:**
```powershell
pip install kerykeion
```

**Pros:**
- ✅ Pure Python (no compilation!)
- ✅ Modern, actively maintained
- ✅ Supports both Western and Vedic astrology
- ✅ Easy to use API
- ✅ Good documentation

**Cons:**
- ❌ Relatively new library
- ❌ May need customization for Vimshottari Dasha

**Implementation:**
```python
from kerykeion import AstrologicalSubject

def calculate_chart(name, year, month, day, hour, minute, lat, lon):
    """Calculate chart using Kerykeion"""
    subject = AstrologicalSubject(
        name,
        year, month, day,
        hour, minute,
        lat, lon,
        zodiac_type="Sidereal"  # For Vedic astrology
    )
    
    return subject
```

---

### ✅ Option 5: Use External API (No Installation Needed)

**Services:**
- **Prokerala API**: https://api.prokerala.com/
- **AstroAPI**: https://astroapi.com/
- **VedicRishi API**: https://vedicrishi.in/api

**Pros:**
- ✅ No library installation needed
- ✅ No compilation issues
- ✅ Professional calculations
- ✅ Always up-to-date
- ✅ Works on any platform

**Cons:**
- ❌ Requires internet connection
- ❌ May have usage limits
- ❌ Costs money (usually)
- ❌ Dependency on external service

**Implementation:**
```python
import requests

def calculate_dasha_via_api(birth_date, birth_time, latitude, longitude):
    """Calculate dasha using external API"""
    response = requests.post(
        'https://api.prokerala.com/v2/astrology/vimshottari-dasha',
        headers={'Authorization': 'Bearer YOUR_API_KEY'},
        json={
            'datetime': f'{birth_date}T{birth_time}',
            'coordinates': f'{latitude},{longitude}'
        }
    )
    
    return response.json()
```

---

### ✅ Option 6: Keep Mock Implementation (Development Only)

**Your code already has this!**

**Pros:**
- ✅ Already implemented in your code
- ✅ No installation needed
- ✅ Works for development/testing
- ✅ Deterministic results

**Cons:**
- ❌ Not accurate
- ❌ Not suitable for production
- ❌ Simplified calculations

**Current Implementation:**
Your `VedicAstrologyService` already has `_mock_calculate_dasha_periods()` that works when vedicastro is not available.

---

## Recommended Solution for You

Based on your situation (Python 3.13.2, Windows, C++ compilation issues), here's my recommendation:

### 🥇 Best Option: Kerykeion (Pure Python)

```powershell
.\venv\Scripts\Activate.ps1
pip install kerykeion geopy
```

**Why:**
- ✅ No C++ compiler needed
- ✅ Pure Python, works on Windows
- ✅ Supports Vedic (Sidereal) astrology
- ✅ Modern and actively maintained
- ✅ Easy to integrate

**Implementation Steps:**
1. Install kerykeion
2. Update `VedicAstrologyService` to use kerykeion instead of vedicastro
3. Implement Vimshottari Dasha logic using kerykeion's planetary positions
4. Test with your existing test suite

---

### 🥈 Second Option: flatlib (Pure Python)

```powershell
.\venv\Scripts\Activate.ps1
pip install flatlib geopy
```

**Why:**
- ✅ No C++ compiler needed
- ✅ Specifically designed for astrology
- ✅ Good documentation
- ✅ Stable and mature

---

### 🥉 Third Option: External API (Prokerala)

```powershell
# No installation needed
# Just sign up for API key at https://api.prokerala.com/
```

**Why:**
- ✅ No installation issues
- ✅ Professional calculations
- ✅ No maintenance needed
- ✅ Works immediately

---

## Implementation Guide: Switching to Kerykeion

### Step 1: Install Kerykeion
```powershell
.\venv\Scripts\Activate.ps1
pip install kerykeion geopy
```

### Step 2: Update requirements.txt
```txt
# Vedic Astrology
# vedicastro==0.2.1  # Commented out - requires C++ compiler
kerykeion>=4.0.0  # Pure Python alternative
geopy==2.4.1
```

### Step 3: Update VedicAstrologyService

Replace the vedicastro import:
```python
try:
    from kerykeion import AstrologicalSubject
    KERYKEION_AVAILABLE = True
except ImportError:
    KERYKEION_AVAILABLE = False
```

Update the calculation method:
```python
def calculate_dasha_periods(self, date_of_birth, time_of_birth, latitude, longitude):
    if not KERYKEION_AVAILABLE:
        return self._mock_calculate_dasha_periods(...)
    
    # Create subject
    subject = AstrologicalSubject(
        "User",
        date_of_birth.year,
        date_of_birth.month,
        date_of_birth.day,
        time_of_birth.hour,
        time_of_birth.minute,
        latitude,
        longitude,
        zodiac_type="Sidereal"  # Vedic astrology
    )
    
    # Get Moon's nakshatra
    moon_lon = subject.moon.abs_pos
    nakshatra = int(moon_lon / 13.333333)
    
    # Calculate Vimshottari Dasha
    # (implement dasha logic using nakshatra)
    ...
```

### Step 4: Test
```powershell
.\venv\Scripts\Activate.ps1
python -c "from kerykeion import AstrologicalSubject; print('✓ Kerykeion works')"
pytest tests/test_vedic_astrology_service.py
```

---

## Comparison Table

| Library | C++ Required | Accuracy | Ease of Use | Vedic Support | Status |
|---------|--------------|----------|-------------|---------------|--------|
| **vedicastro** | ✅ Yes | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ Native | ❌ Won't install |
| **pyswisseph** | ✅ Yes | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⚠️ Manual | ❌ Same issue |
| **kerykeion** | ❌ No | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Built-in | ✅ Recommended |
| **flatlib** | ❌ No | ⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ Supported | ✅ Good option |
| **astropy** | ❌ No | ⭐⭐⭐⭐⭐ | ⭐⭐ | ❌ Manual | ⚠️ More work |
| **External API** | ❌ No | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Native | ✅ Easy but costs |
| **Mock (current)** | ❌ No | ⭐ | ⭐⭐⭐⭐⭐ | ⚠️ Simplified | ⚠️ Dev only |

---

## Next Steps

### Option A: Quick Fix (Use Mock for Now)
Your code already works with the mock implementation. Just continue development and add real calculations later.

### Option B: Switch to Kerykeion (Recommended)
1. Install kerykeion: `pip install kerykeion geopy`
2. Update `VedicAstrologyService` to use kerykeion
3. Implement Vimshottari Dasha logic
4. Test thoroughly

### Option C: Use External API
1. Sign up for Prokerala API
2. Get API key
3. Update service to call API
4. Test with real data

---

## Support

Need help implementing an alternative?

1. **For Kerykeion:**
   - Docs: https://kerykeion.readthedocs.io/
   - GitHub: https://github.com/g-battaglia/kerykeion

2. **For flatlib:**
   - Docs: https://flatlib.readthedocs.io/
   - GitHub: https://github.com/flatangle/flatlib

3. **For Prokerala API:**
   - Docs: https://api.prokerala.com/docs/
   - Sign up: https://api.prokerala.com/

---

**Last Updated:** December 23, 2024  
**Recommendation:** Use Kerykeion (pure Python, no compilation needed)
