# Validation and Error Handling Implementation

## Overview

This document summarizes the implementation of comprehensive validation and error handling for the donation scheduling system, completing Task 8 from the recurring donation scheduling specification.

## Requirements Addressed

- **Requirement 11.1**: Validate day of month (1-31)
- **Requirement 11.2**: Validate day of week (1-7)
- **Requirement 11.3**: Validate specific dates (valid month/day combinations)
- **Requirement 11.4**: Validate future dates for scheduled donations
- **Requirement 11.5**: Validate Hindu calendar dates
- **Requirement 11.6**: Display clear error messages when validation fails

## Implementation Summary

### 1. Validation Utilities (`src/utils/validation.py`)

Created a comprehensive validation module with the `SchedulingValidator` class that provides:

#### Day of Month Validation (Requirement 11.1)
- Validates individual days (1-31)
- Validates lists of days
- Returns user-friendly error messages

#### Day of Week Validation (Requirement 11.2)
- Validates weekdays (1=Monday, 7=Sunday)
- Validates lists of weekdays
- Clear error messages indicating valid range

#### Specific Date Validation (Requirement 11.3)
- Validates month/day combinations
- Rejects impossible dates (Feb 30, Apr 31, etc.)
- Allows Feb 29 (valid in leap years)
- Provides specific error messages for each month

#### Future Date Validation (Requirement 11.4)
- Ensures scheduled dates are in the future
- Rejects past dates and today's date
- Clear error message with current date

#### Hindu Calendar Date Validation (Requirement 11.5)
- Validates Hindu calendar year, month, and day
- Checks if date can be converted to Gregorian
- Validates lists of Hindu dates
- Provides specific error messages for invalid dates

### 2. Enhanced Schema Validation (`src/schemas/donation.py`)

Enhanced Pydantic schemas with comprehensive validation:

- **ScheduledDonationRequest**: Validates future dates
- **RecurringDonationRequest**: Validates scheduling configuration based on scheduling type
- **RecurringDonationUpdateRequest**: Validates updates to scheduling patterns

Key improvements:
- Validates day of month ranges (1-31)
- Validates day of week ranges (1-7)
- Validates specific date combinations
- Validates Hindu calendar dates when calendar_system is HINDU
- Provides field-specific error messages

### 3. Error Messages Module (`src/utils/error_messages.py`)

Created centralized error message management with the `ErrorMessages` class:

#### User-Friendly Error Messages (Requirement 11.6)
- Validation errors with clear instructions
- Scheduling configuration errors
- Hindu calendar errors
- Calendar conversion errors
- Payment processing errors
- Donation errors
- NGO/Campaign errors
- Amount errors

#### Error Creation Helpers
- `create_validation_error()`: Creates 400 errors with field information
- `create_not_found_error()`: Creates 404 errors
- `create_payment_error()`: Creates 402 payment errors
- `create_calendar_error()`: Creates calendar conversion errors

#### Message Formatting
- Template-based messages with parameter substitution
- Consistent error structure across the application
- Field-specific error information

### 4. Enhanced Calendar Converter (`src/services/calendar_converter.py`)

Improved error handling in calendar conversion:

- Validates input types (must be integers)
- Validates month range (1-12)
- Validates day range (1-31)
- Provides user-friendly error messages with month names
- Clear messages when dates don't exist in Hindu calendar

### 5. Client-Side Error Handling (`src/static/js/error-handler.js`)

Created JavaScript error handling utilities:

#### ErrorHandler Class
- `displayError()`: Shows error messages in UI
- `displaySuccess()`: Shows success messages
- `clearErrors()`: Clears error messages
- `formatErrorMessage()`: Formats various error formats
- `handleApiError()`: Handles API response errors
- `displayFieldErrors()`: Shows field-specific errors on forms
- `getUserFriendlyMessage()`: Maps error codes to friendly messages
- `wrapWithErrorHandling()`: Wraps async functions with error handling

### 6. Comprehensive Test Suite (`tests/test_validation.py`)

Created 32 tests covering all validation scenarios:

#### Test Classes
- `TestDayOfMonthValidation`: 7 tests for day of month validation
- `TestDayOfWeekValidation`: 5 tests for day of week validation
- `TestSpecificDateValidation`: 7 tests for specific date validation
- `TestFutureDateValidation`: 3 tests for future date validation
- `TestHinduDateValidation`: 4 tests for Hindu calendar validation
- `TestCalendarConverter`: 4 tests for calendar conversion errors
- `TestErrorMessages`: 2 tests for error message quality

All tests pass successfully, validating:
- Boundary values (min/max valid values)
- Invalid values (too low, too high)
- Type validation (integers vs strings)
- Empty lists
- Invalid date combinations
- User-friendly error messages

## Key Features

### 1. Comprehensive Validation
- All scheduling inputs are validated before storage
- Validation occurs at multiple layers (schema, service, API)
- Prevents invalid data from entering the system

### 2. User-Friendly Error Messages
- Clear, actionable error messages
- No technical jargon
- Specific guidance on what went wrong
- Field-specific error information

### 3. Consistent Error Structure
- Standardized error format across API
- Error codes for programmatic handling
- Field information for form validation
- Detailed messages for debugging

### 4. Client-Side Integration
- JavaScript utilities for displaying errors
- Automatic error formatting
- Form field error highlighting
- Success message display

### 5. Calendar System Support
- Validates both Gregorian and Hindu calendar dates
- Handles calendar conversion errors gracefully
- Provides specific error messages for each calendar system

## Error Message Examples

### Validation Errors
```
"Please enter a day between 1 and 31"
"Please select a valid day of the week (Monday through Sunday)"
"April only has 30 days"
"February only has 29 days (in leap years)"
"Please select a date in the future"
```

### Hindu Calendar Errors
```
"Invalid Hindu calendar date: Chaitra 32, 1945. This date does not exist in the Hindu calendar."
"Hindu month must be between 1 and 12"
```

### Scheduling Configuration Errors
```
"Please select at least one day of the month for your recurring donation"
"Please select at least one day of the week for your recurring donation"
"The scheduling configuration is invalid. Please check your selections"
```

## API Error Response Format

```json
{
  "error": "VALIDATION_ERROR",
  "message": "Please enter a day between 1 and 31",
  "field": "days_of_month"
}
```

## Testing Results

All 32 validation tests pass successfully:
- ✅ Day of month validation (7 tests)
- ✅ Day of week validation (5 tests)
- ✅ Specific date validation (7 tests)
- ✅ Future date validation (3 tests)
- ✅ Hindu calendar validation (4 tests)
- ✅ Calendar converter error handling (4 tests)
- ✅ Error message quality (2 tests)

## Files Created/Modified

### Created Files
1. `src/utils/validation.py` - Validation utilities
2. `src/utils/error_messages.py` - Error message management
3. `src/static/js/error-handler.js` - Client-side error handling
4. `tests/test_validation.py` - Comprehensive test suite

### Modified Files
1. `src/schemas/donation.py` - Enhanced validation in Pydantic schemas
2. `src/services/calendar_converter.py` - Improved error handling
3. `src/api/donation.py` - Added error message imports

## Usage Examples

### Server-Side Validation
```python
from src.utils.validation import SchedulingValidator

# Validate day of month
is_valid, error = SchedulingValidator.validate_day_of_month(15)
if not is_valid:
    raise ValueError(error)

# Validate specific date
is_valid, error = SchedulingValidator.validate_specific_date(2, 30)
if not is_valid:
    # error = "February only has 29 days (in leap years)"
    raise ValueError(error)
```

### Client-Side Error Display
```javascript
// Display error in UI
try {
    const response = await fetch('/api/donations/scheduled', {
        method: 'POST',
        body: JSON.stringify(data)
    });
    
    if (!response.ok) {
        await ErrorHandler.handleApiError(response);
    }
} catch (error) {
    ErrorHandler.displayError(error, 'error-container');
}
```

## Conclusion

The validation and error handling implementation provides:
- ✅ Comprehensive input validation for all scheduling patterns
- ✅ User-friendly error messages that guide users to correct their input
- ✅ Consistent error handling across the application
- ✅ Client-side and server-side error display
- ✅ Full test coverage with 32 passing tests
- ✅ Support for both Gregorian and Hindu calendar systems

All requirements (11.1-11.6) have been successfully implemented and tested.
