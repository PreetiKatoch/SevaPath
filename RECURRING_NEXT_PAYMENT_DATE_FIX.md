# Recurring Donation Next Payment Date Fix - Complete

## Issue Summary

The recurring donation page was displaying the current date (Dec 21, 2025) in the "Next Payment" field instead of calculating the actual next payment date based on the scheduling pattern. For example, a yearly recurring donation scheduled for April 4th and October 20th was showing December 21st instead of April 4th, 2026.

## Root Cause

In `src/services/donation_service.py`, the `setup_recurring_donation` function was setting `next_payment_date` to simply the `start_date` (or today's date) without using the scheduling engine to calculate the actual next payment date based on the scheduling pattern configuration.

```python
# OLD CODE (INCORRECT):
next_payment_date = start_date  # Always today's date!
```

## Solution Implemented

### 1. Fixed `setup_recurring_donation` Function

Updated the function to use the scheduling engine to calculate the correct next payment date:

```python
# NEW CODE (CORRECT):
# Create recurring donation with temporary next_payment_date
recurring_donation = RecurringDonation(
    # ... other fields ...
    next_payment_date=start_date,  # Temporary
)

# Calculate actual next payment date based on scheduling pattern
from src.services.scheduling_engine import scheduling_engine
next_payment_date = scheduling_engine.calculate_next_date(
    recurring_donation,
    from_date=start_date
)
recurring_donation.next_payment_date = next_payment_date
```

### 2. Fixed `update_recurring_donation` Function

Updated the function to recalculate the next payment date whenever scheduling parameters change:

```python
# Track if we need to recalculate next payment date
needs_recalculation = False

if frequency is not None:
    recurring.frequency = frequency
    needs_recalculation = True

if scheduling_type is not None:
    recurring.scheduling_type = scheduling_type
    needs_recalculation = True

if calendar_system is not None:
    recurring.calendar_system = calendar_system
    needs_recalculation = True

if scheduling_config is not None:
    recurring.scheduling_config = scheduling_config
    needs_recalculation = True

# Recalculate next payment date if any scheduling parameter changed
if needs_recalculation:
    from src.services.scheduling_engine import scheduling_engine
    base_date = recurring.last_payment_date if recurring.last_payment_date else datetime.utcnow().date()
    recurring.next_payment_date = scheduling_engine.calculate_next_date(
        recurring,
        from_date=base_date
    )
```

### 3. Comprehensive Test Suite

Created `tests/test_recurring_next_payment_date.py` with 17 comprehensive tests covering:

#### Gregorian Calendar Tests (9 tests):
- ✅ Simple monthly frequency
- ✅ Day of month (single day)
- ✅ Day of month (multiple days - picks earliest)
- ✅ Specific dates in year (Apr 4 & Oct 20 → Apr 4, 2026)
- ✅ Day of week (single day)
- ✅ Day of week (multiple days - picks earliest)
- ✅ Quarterly frequency with day of month
- ✅ Edge case: February 29 in leap years
- ✅ Edge case: Day 31 in months with 30 days

#### Hindu Calendar Tests (3 tests):
- ✅ Hindu day of month (tithi recurs every Hindu month)
- ✅ Hindu specific dates in year
- ✅ Multiple Hindu dates (picks earliest)

#### Update Tests (2 tests):
- ✅ Updating scheduling pattern recalculates next date
- ✅ Updating frequency recalculates next date

#### Direct Scheduling Engine Tests (3 tests):
- ✅ Specific dates Apr 4 & Oct 20 from Dec 21 → Apr 4, 2026
- ✅ Day of month 5th & 20th from Dec 21 → Jan 5, 2026
- ✅ Day of week Monday & Friday from Sunday → Monday

## Test Results

```
17 passed, 160 warnings in 7.78s
```

All tests passing! ✅

## Examples of Correct Behavior

### Example 1: Specific Dates in Year
- **Pattern**: Yearly on April 4th and October 20th
- **Today**: December 21, 2025
- **Next Payment**: April 4, 2026 ✅ (earliest upcoming date)

### Example 2: Day of Month (Multiple Days)
- **Pattern**: Monthly on 5th and 20th
- **Today**: December 21, 2025
- **Next Payment**: January 5, 2026 ✅ (earliest upcoming date)

### Example 3: Day of Week
- **Pattern**: Every Monday and Friday
- **Today**: Sunday, December 21, 2025
- **Next Payment**: Monday, December 22, 2025 ✅ (next day)

### Example 4: Hindu Calendar
- **Pattern**: Day 15 of every Hindu month
- **Today**: December 21, 2025
- **Next Payment**: Calculated based on Hindu calendar conversion ✅

## Files Modified

1. **src/services/donation_service.py**
   - Fixed `setup_recurring_donation` to calculate next payment date
   - Fixed `update_recurring_donation` to recalculate when scheduling changes

2. **tests/test_recurring_next_payment_date.py** (NEW)
   - Comprehensive test suite with 17 tests
   - Tests all scheduling patterns (Gregorian & Hindu)
   - Tests edge cases and updates

## Impact

- ✅ Recurring donations now show correct next payment dates
- ✅ Works for all scheduling patterns:
  - Simple frequency (monthly/quarterly/yearly)
  - Day of month (single or multiple days)
  - Day of week (single or multiple days)
  - Specific dates in year
  - Hindu calendar (day of month & specific dates)
- ✅ Updates recalculate next payment date correctly
- ✅ Handles edge cases (Feb 29, month-end dates, etc.)

## Verification

To verify the fix is working:

1. Create a recurring donation with specific dates (e.g., Apr 4 & Oct 20)
2. Check the recurring donations page
3. The "Next Payment" field should show April 4, 2026 (not today's date)

## Related Files

- `src/services/scheduling_engine.py` - Scheduling calculation logic (already working correctly)
- `src/templates/recurring.html` - UI displaying next payment date
- `src/models/donation.py` - RecurringDonation model
- `src/schemas/donation.py` - Validation schemas

## Status

✅ **COMPLETE** - All tests passing, issue resolved for both Gregorian and Hindu calendars.
