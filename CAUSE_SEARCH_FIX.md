# Cause Search Fix

## Issue
When searching for NGOs by cause using the dropdown in the search page, certain causes like "Women Empowerment" and "Poverty Alleviation" were not returning any results, even though NGOs with those causes existed in the database.

## Root Cause
There was a mismatch between the dropdown values in the HTML and the database values:

**HTML Dropdown (Before Fix):**
- "Women Empowerment" (with capital letters and space)
- "Poverty Alleviation" (with capital letters and space)
- "Animal Welfare" (with capital letters and space)
- etc.

**Database Values:**
- "women_empowerment" (lowercase with underscore)
- "poverty_alleviation" (lowercase with underscore)
- "animal_welfare" (lowercase with underscore)
- etc.

The search service performs a case-insensitive search, but it still requires the exact string match including spaces vs underscores. Since the dropdown was sending "Women Empowerment" but the database had "women_empowerment", no matches were found.

## Solution
Updated the dropdown values in `src/templates/search.html` to match the database format:

**Changed:**
```html
<option value="Women Empowerment">Women Empowerment</option>
<option value="Poverty Alleviation">Poverty Alleviation</option>
```

**To:**
```html
<option value="women_empowerment">Women Empowerment</option>
<option value="poverty_alleviation">Poverty Alleviation</option>
```

Also added missing causes that were in the database but not in the dropdown:
- `skill_development` - Skill Development
- `rural_development` - Rural Development

## Files Modified
- `src/templates/search.html` - Updated all cause dropdown values to use lowercase with underscores

## Verification
Created and ran `test_cause_search.py` to verify all causes work correctly:

### Test Results
✅ **All causes now return correct results:**

| Cause | NGOs Found |
|-------|------------|
| Women Empowerment | 3 NGOs |
| Poverty Alleviation | 5 NGOs |
| Education | 6 NGOs |
| Healthcare | 5 NGOs |
| Environment | 5 NGOs |
| Skill Development | 2 NGOs |
| Rural Development | 4 NGOs |
| Child Welfare | 2 NGOs |
| Disaster Relief | 1 NGO |
| Animal Welfare | 1 NGO |

### Example NGOs Found:

**Women Empowerment:**
- Girls Education Trust (Delhi)
- Microfinance Empowerment Trust (Patna)
- UDAAN (Bengaluru)

**Poverty Alleviation:**
- Rural Livelihood Development (Ranchi) - 4.6/5.0
- Hope & Livelihood Foundation (Lucknow) - 4.3/5.0
- Microfinance Empowerment Trust (Patna) - 4.1/5.0
- Shelter & Housing Trust (Nagpur) - 4.0/5.0
- Food Security Mission (Indore) - 3.8/5.0

## Testing
To test the fix:

1. **Via UI:**
   - Go to http://localhost:8000/search
   - Select "Women Empowerment" from the Cause dropdown
   - Click "Search"
   - Should see 3 NGOs
   - Repeat for "Poverty Alleviation" - should see 5 NGOs

2. **Via Test Script:**
   ```bash
   python test_cause_search.py
   ```

## Impact
- ✅ All cause-based searches now work correctly
- ✅ No data migration needed
- ✅ No API changes required
- ✅ Backward compatible (only frontend change)

## Related Files
- `src/templates/search.html` - Fixed dropdown values
- `test_cause_search.py` - Test script to verify all causes
- `populate_test_ngos.py` - Test data with various causes
