# Recurring Donation Edit Modal - Specific Dates Implementation

## Summary

Successfully implemented UI elements in the edit modal for recurring donations to support editing specific dates scheduling patterns for both Gregorian and Hindu calendar systems.

## Changes Made

### 1. UI Components Added (src/templates/recurring.html)

#### Gregorian Specific Dates Section
- Added `edit-specific-dates-group` div with:
  - List container for displaying added dates
  - "Add Date" button to add new specific dates
  - Remove buttons for each date

#### Hindu Specific Dates Section
- Added `edit-hindu-specific-dates-group` div with:
  - List container for displaying Hindu calendar dates
  - Gregorian preview for each Hindu date
  - "Add Date" button for Hindu dates
  - Remove buttons for each date

### 2. JavaScript Functions Added

#### Gregorian Specific Dates Management
- `editSpecificDates` array to store dates
- `renderEditSpecificDates()` - Renders the list of Gregorian dates
- `removeEditSpecificDate(index)` - Removes a date from the list
- `addEditSpecificDate()` - Prompts user to add a new date with validation:
  - Month validation (1-12 or month name)
  - Day validation (1-31)
  - Month/day combination validation
  - Duplicate detection
  - Automatic chronological sorting

#### Hindu Specific Dates Management
- `editHinduSpecificDates` array to store Hindu dates
- `renderEditHinduSpecificDates()` - Renders the list of Hindu dates with Gregorian previews
- `removeEditHinduSpecificDate(index)` - Removes a Hindu date
- `addEditHinduSpecificDate()` - Prompts user to add Hindu date with:
  - Hindu month validation (1-12 or month name)
  - Day/tithi validation (1-31)
  - Gregorian preview via API call
  - Duplicate detection
  - Automatic chronological sorting

### 3. Updated Functions

#### `updateEditSchedulingFields()`
- Added logic to show/hide specific dates sections based on:
  - Scheduling type selection
  - Calendar system selection
- Shows Gregorian specific dates when `scheduling_type === 'specific_dates'` and `calendar_system === 'gregorian'`
- Shows Hindu specific dates when `scheduling_type === 'specific_dates'` and `calendar_system === 'hindu'`

#### `editRecurring(id)`
- Added initialization of specific dates arrays
- Added logic to populate existing specific dates from `scheduling_config`:
  - Loads `specific_dates` for Gregorian calendar
  - Loads `hindu_dates` for Hindu calendar
  - Renders the appropriate list

#### `getSchedulingPatternDescription(donation)`
- Added display logic for Hindu calendar specific dates
- Shows Hindu month names and days
- Formats multiple dates appropriately

#### Edit Form Submission Handler
- Added handling for `specific_dates` scheduling type:
  - Validates at least one date is selected
  - Formats dates correctly for API submission
  - Handles both Gregorian and Hindu calendar dates
  - Stores in appropriate config field (`specific_dates` or `hindu_dates`)

## Validation

### Client-Side Validation
- Month must be 1-12 or valid month name
- Day must be 1-31
- Month/day combinations validated against days in month
- Duplicate dates prevented
- At least one date required for submission

### Server-Side Validation
- Existing validation in donation service handles the data
- Next payment date recalculated automatically

## Testing

Created comprehensive integration tests in `tests/test_recurring_edit_specific_dates.py`:

1. ✅ `test_update_to_gregorian_specific_dates` - Update to Gregorian specific dates
2. ✅ `test_update_to_hindu_specific_dates` - Update to Hindu calendar specific dates
3. ✅ `test_update_specific_dates_validation` - Validation handling
4. ✅ `test_switch_from_gregorian_to_hindu_specific_dates` - Calendar system switching
5. ✅ `test_modify_existing_specific_dates` - Modifying existing dates

All tests passing successfully.

## User Experience

### Adding Dates
1. User selects "Specific Date(s) in Year" scheduling pattern
2. User selects calendar system (Gregorian or Hindu)
3. Appropriate date input section appears
4. User clicks "Add Date" button
5. Prompts appear for month and day
6. Date is validated and added to the list
7. Dates are displayed in chronological order

### Editing Existing Dates
1. User clicks "Edit" on a recurring donation with specific dates
2. Modal opens with existing dates displayed
3. User can remove dates using "Remove" buttons
4. User can add new dates using "Add Date" button
5. Changes are saved when form is submitted

### Hindu Calendar Support
- Hindu month names displayed (Chaitra, Vaishakha, etc.)
- Gregorian preview shown for each Hindu date
- API call to calendar converter for preview generation

## Requirements Validated

- ✅ Requirement 5.1: Allow modification of scheduling pattern
- ✅ Requirement 5.2: Recalculate next payment date on change
- ✅ Requirement 9.1: Allow selection of multiple specific dates
- ✅ Requirement 9.4: Display all selected dates
- ✅ Requirement 10.2: Support Hindu calendar date selection
- ✅ Requirement 10.4: Display dates in preferred calendar
- ✅ Requirement 11.3: Validate specific date selections

## Files Modified

1. `src/templates/recurring.html` - Added UI elements and JavaScript functions
2. `tests/test_recurring_edit_specific_dates.py` - Created integration tests

## Notes

- The UI uses browser prompts for date input (simple but functional)
- Future enhancement could add a more sophisticated date picker UI
- Hindu calendar preview requires API call, may have slight delay
- Dates are automatically sorted chronologically for better UX
- The implementation maintains consistency with existing scheduling patterns
