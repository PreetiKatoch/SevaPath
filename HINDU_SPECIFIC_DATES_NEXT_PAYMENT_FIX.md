# Hindu Calendar Specific Dates - Next Payment Date Fix

## Issue

When creating or editing a yearly recurring donation with Hindu calendar specific dates, the next payment date was showing today's date instead of the correct future date.

## Root Cause

The `_calculate_specific_dates` method in the scheduling engine only looked for `specific_dates` in the scheduling config, but Hindu calendar dates are stored in `hindu_dates`. This caused the method to fall back to a simple yearly calculation, which didn't properly handle Hindu calendar conversions.

## Solution

Updated the scheduling engine to properly handle Hindu calendar specific dates:

### 1. Modified `_calculate_specific_dates` Method

Added logic to check for `hindu_dates` first before falling back to Gregorian `specific_dates`:

```python
def _calculate_specific_dates(scheduling_config: dict, from_date: date) -> date:
    # Check for Hindu calendar dates first
    hindu_dates = scheduling_config.get("hindu_dates", [])
    if hindu_dates:
        return SchedulingEngine._calculate_hindu_specific_dates(
            hindu_dates, from_date
        )
    
    # Otherwise use Gregorian specific dates
    specific_dates = scheduling_config.get("specific_dates", [])
    # ... rest of Gregorian logic
```

### 2. Added `_calculate_hindu_specific_dates` Method

New method to handle Hindu calendar specific dates:
- Converts Hindu dates to Gregorian for comparison
- Handles single and multiple Hindu dates
- Returns the earliest future occurrence

### 3. Added `_find_next_hindu_specific_date` Method

Core logic for finding the next occurrence of a Hindu calendar date:
- Converts current date to Hindu calendar to get current Hindu year
- Tries current Hindu year first
- Falls back to next Hindu year if needed
- Uses `CalendarConverter` for all conversions
- Handles conversion errors gracefully

### 4. Updated `calculate_all_next_dates` Method

Added support for Hindu dates in the method that calculates multiple payment dates:
- Checks for `hindu_dates` in config
- Converts Hindu dates to Gregorian for each Hindu year in range
- Handles conversion errors gracefully

## Files Modified

1. `src/services/scheduling_engine.py` - Added Hindu calendar support
2. `tests/test_hindu_specific_dates_next_payment.py` - Created comprehensive tests

## Test Results

All tests passing:
- ✅ `test_hindu_specific_date_next_payment` - Single Hindu date calculates correct future date
- ✅ `test_hindu_multiple_specific_dates_next_payment` - Multiple Hindu dates return earliest
- ✅ `test_hindu_specific_date_vs_gregorian` - Both calendar systems work correctly

Example output:
```
From date: 2025-12-21
Next payment date: 2026-04-05  (Chaitra 15 in Hindu calendar)
```

## Validation

The fix ensures:
1. Hindu calendar specific dates calculate proper future dates
2. Next payment date is never today's date
3. Multiple Hindu dates return the earliest occurrence
4. Conversion errors are handled gracefully with fallbacks
5. Both Gregorian and Hindu calendar systems work correctly

## Requirements Validated

- ✅ Requirement 10.2: Hindu calendar date selection supported
- ✅ Requirement 10.3: Hindu to Gregorian conversion working
- ✅ Requirement 10.5: Internal processing uses Gregorian calendar
- ✅ Requirement 3.3: Specific dates calculate next occurrence correctly
- ✅ Requirement 9.2: Multiple dates handled correctly

## Notes

- The fix uses the `CalendarConverter` service for all Hindu-Gregorian conversions
- Error handling ensures the system falls back gracefully if conversion fails
- The Hindu year approximation (Saka era ~78 years behind Gregorian) is used as a fallback
- All existing Gregorian specific dates functionality remains unchanged
