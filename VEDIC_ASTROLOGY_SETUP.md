# Vedic Astrology Feature Setup Guide

## Overview

This guide covers the setup requirements for the Vedic Astrology donation feature, which uses the `vedicastro` library for calculating Hindu Grah Dasha (planetary periods).

## Dependencies

The feature requires two main Python libraries:
1. **geopy** - For geocoding place names to coordinates (✅ Installed)
2. **vedicastro** - For Vedic astrology calculations (⚠️ Requires build tools)

## Installation Steps

### 1. Install geopy (Already Completed)

```bash
pip install geopy
```

### 2. Install vedicastro

The `vedicastro` library depends on `pyswisseph`, which requires compilation from source on Windows.

#### Option A: Install Microsoft Visual C++ Build Tools (Recommended)

1. Download and install [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. During installation, select "Desktop development with C++"
3. After installation, run:
   ```bash
   pip install vedicastro
   ```

#### Option B: Use Pre-compiled Wheel (If Available)

Check if a pre-compiled wheel is available for your Python version:
```bash
pip install pyswisseph --find-links https://github.com/astrorigin/pyswisseph/releases
pip install vedicastro
```

#### Option C: Use WSL or Linux Environment

If you're on Windows and don't want to install build tools:
1. Use Windows Subsystem for Linux (WSL)
2. Or deploy to a Linux server where compilation is easier

### 3. Verify Installation

After successful installation, verify:

```python
import vedicastro
import geopy
print("Vedic Astrology libraries installed successfully!")
```

## Configuration

The following environment variables have been added to `.env`:

```env
# Vedic Astrology Feature
ENABLE_VEDIC_ASTROLOGY=True
DASHA_CACHE_DURATION_DAYS=30
REMEDY_PRICE_UPDATE_HOURS=24
GEOCODING_SERVICE=nominatim
GEOCODING_USER_AGENT=ngo-donation-platform
```

### Configuration Options

- **ENABLE_VEDIC_ASTROLOGY**: Enable/disable the feature (default: True)
- **DASHA_CACHE_DURATION_DAYS**: How long to cache dasha calculations (default: 30 days)
- **REMEDY_PRICE_UPDATE_HOURS**: How often to update remedy item prices (default: 24 hours)
- **GEOCODING_SERVICE**: Geocoding service to use (default: nominatim)
- **GEOCODING_USER_AGENT**: User agent for geocoding requests

## Current Status

✅ **Completed:**
- geopy installed successfully
- Configuration variables added to .env and .env.example
- requirements.txt updated with dependencies

⚠️ **Pending:**
- vedicastro installation (requires Visual C++ build tools on Windows)

## Next Steps

1. Install Microsoft Visual C++ Build Tools
2. Run `pip install vedicastro` to complete the installation
3. Verify installation with the test script above
4. Proceed with implementing the database migrations (Task 2)

## Troubleshooting

### Error: "Microsoft Visual C++ 14.0 or greater is required"

**Solution:** Install the build tools as described in Option A above.

### Error: "pkg-config not found"

**Solution:** This is expected on Windows. The library will use internal libswe, which is fine.

### Geocoding Rate Limits

The Nominatim geocoding service has rate limits. For production:
- Consider using a paid geocoding service (Google Maps, Mapbox)
- Implement caching for geocoded locations
- Add rate limiting to geocoding requests

## Alternative Libraries

If `vedicastro` installation continues to be problematic, consider these alternatives:
- **flatlib** - Another Python Vedic astrology library
- **astropy** - For astronomical calculations (would need custom dasha logic)
- **External API** - Use a third-party Vedic astrology API service

## References

- [vedicastro Documentation](https://pypi.org/project/vedicastro/)
- [pyswisseph Documentation](https://pypi.org/project/pyswisseph/)
- [geopy Documentation](https://geopy.readthedocs.io/)
- [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
