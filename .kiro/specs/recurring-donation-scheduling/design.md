# Design Document

## Overview

This design document outlines the implementation of flexible donation scheduling for the NGO Donation Platform. The feature enhances both one-time and recurring donations by allowing donors to:
- Schedule one-time donations for future dates
- Choose specific days of the month, week, or year for recurring donations
- Select multiple dates within a period (e.g., 1st and 15th of each month)
- Use either Gregorian or Hindu calendar systems for date selection

The design maintains backward compatibility with existing recurring donations while adding new scheduling capabilities.

## Architecture

### High-Level Components

1. **Scheduling Engine**: Core logic for calculating next payment dates based on scheduling patterns
2. **Calendar Converter**: Handles conversion between Gregorian and Hindu calendars
3. **Donation Scheduler**: Processes scheduled and recurring donations
4. **API Layer**: Endpoints for creating and managing scheduled donations
5. **UI Layer**: Forms and displays for scheduling configuration

### Data Flow

```
Donor Input (UI) 
  → API Validation 
  → Calendar Conversion (if Hindu calendar)
  → Scheduling Pattern Storage
  → Next Date Calculation
  → Database Storage
  
Scheduler Process
  → Query Due Donations
  → Process Payments
  → Calculate Next Date
  → Update Database
```

## Components and Interfaces

### 1. Scheduling Pattern Model

New enum and fields to support flexible scheduling:

```python
class SchedulingType(str, enum.Enum):
    SIMPLE = "simple"  # Existing: just frequency
    DAY_OF_MONTH = "day_of_month"  # Specific day(s) of month
    DAY_OF_WEEK = "day_of_week"  # Specific day(s) of week
    SPECIFIC_DATES = "specific_dates"  # Specific date(s) in year
    ONE_TIME = "one_time"  # Scheduled one-time donation

class CalendarSystem(str, enum.Enum):
    GREGORIAN = "gregorian"
    HINDU = "hindu"
```

### 2. Enhanced Recurring Donation Model

```python
class RecurringDonation(Base, TimestampMixin):
    # Existing fields...
    frequency: RecurringFrequency
    next_payment_date: Date
    
    # New fields
    scheduling_type: SchedulingType = SchedulingType.SIMPLE
    calendar_system: CalendarSystem = CalendarSystem.GREGORIAN
    
    # JSON field for flexible scheduling data
    scheduling_config: JSON = {
        "days_of_month": [1, 15],  # For DAY_OF_MONTH
        "days_of_week": [1, 5],  # For DAY_OF_WEEK (1=Monday, 7=Sunday)
        "specific_dates": [  # For SPECIFIC_DATES
            {"month": 1, "day": 1},  # January 1
            {"month": 12, "day": 25}  # December 25
        ],
        "hindu_dates": [  # If calendar_system is HINDU
            {"month": "Chaitra", "tithi": "Purnima"}
        ]
    }
```

### 3. Scheduled Donation Model

New model for one-time scheduled donations:

```python
class ScheduledDonation(Base, TimestampMixin):
    id: String(36)
    donor_id: String(36)
    ngo_id: String(36)
    campaign_id: Optional[String(36)]
    amount: Float
    currency: String(3)
    payment_method: PaymentMethod
    scheduled_date: Date
    calendar_system: CalendarSystem
    status: Enum["scheduled", "processed", "cancelled"]
    donation_id: Optional[String(36)]  # Set after processing
```

### 4. Calendar Converter Service

```python
class CalendarConverter:
    @staticmethod
    def hindu_to_gregorian(month: str, tithi: str, year: int) -> date:
        """Convert Hindu calendar date to Gregorian"""
        pass
    
    @staticmethod
    def gregorian_to_hindu(date: date) -> dict:
        """Convert Gregorian date to Hindu calendar"""
        pass
    
    @staticmethod
    def get_hindu_months() -> List[str]:
        """Return list of Hindu calendar months"""
        return ["Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", 
                "Shravana", "Bhadrapada", "Ashwin", "Kartik", 
                "Margashirsha", "Pausha", "Magha", "Phalguna"]
```

### 5. Scheduling Engine

```python
class SchedulingEngine:
    @staticmethod
    def calculate_next_date(
        recurring_donation: RecurringDonation,
        from_date: date = None
    ) -> date:
        """Calculate next payment date based on scheduling pattern"""
        pass
    
    @staticmethod
    def calculate_all_next_dates(
        recurring_donation: RecurringDonation,
        from_date: date,
        until_date: date
    ) -> List[date]:
        """Calculate all payment dates in a period (for multiple dates pattern)"""
        pass
    
    @staticmethod
    def handle_invalid_date(
        year: int, month: int, day: int
    ) -> date:
        """Handle edge cases like Feb 31 -> Feb 28/29"""
        pass
```

## Data Models

### Database Schema Changes

**New Table: scheduled_donations**
```sql
CREATE TABLE scheduled_donations (
    id VARCHAR(36) PRIMARY KEY,
    donor_id VARCHAR(36) NOT NULL,
    ngo_id VARCHAR(36) NOT NULL,
    campaign_id VARCHAR(36),
    amount FLOAT NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    payment_method VARCHAR(50) NOT NULL,
    scheduled_date DATE NOT NULL,
    calendar_system VARCHAR(20) DEFAULT 'gregorian',
    status VARCHAR(20) DEFAULT 'scheduled',
    donation_id VARCHAR(36),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    FOREIGN KEY (donor_id) REFERENCES donors(id),
    FOREIGN KEY (ngo_id) REFERENCES ngos(id),
    FOREIGN KEY (donation_id) REFERENCES donations(id)
);
```

**Modified Table: recurring_donations**
```sql
ALTER TABLE recurring_donations 
ADD COLUMN scheduling_type VARCHAR(20) DEFAULT 'simple',
ADD COLUMN calendar_system VARCHAR(20) DEFAULT 'gregorian',
ADD COLUMN scheduling_config JSON;
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Next date calculation consistency
*For any* recurring donation with a scheduling pattern, calculating the next date twice from the same starting date should produce the same result
**Validates: Requirements 1.3, 2.3, 3.3**

### Property 2: Date advancement
*For any* recurring donation, the calculated next payment date should always be after the current payment date
**Validates: Requirements 1.3, 2.3, 3.3**

### Property 3: Invalid date handling
*For any* day-of-month selection that exceeds the month length, the system should use the last valid day of that month
**Validates: Requirements 1.2, 1.4**

### Property 4: Calendar conversion round-trip
*For any* valid Gregorian date, converting to Hindu calendar and back should produce a date within the same month
**Validates: Requirements 10.3, 10.5**

### Property 5: Scheduled donation uniqueness
*For any* scheduled one-time donation, after processing it should not create additional future occurrences
**Validates: Requirements 7.5, 7.6**

### Property 6: Multiple dates ordering
*For any* recurring donation with multiple dates, all calculated next dates should be in chronological order
**Validates: Requirements 8.3, 9.3**

### Property 7: Validation consistency
*For any* invalid scheduling input, the system should reject it before storage
**Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5**

### Property 8: Leap year handling
*For any* February 29 selection in a non-leap year, the system should use February 28
**Validates: Requirements 3.2, 9.5**

## Error Handling

### Validation Errors
- Invalid day of month (< 1 or > 31)
- Invalid day of week (< 1 or > 7)
- Past date for scheduled donation
- Invalid Hindu calendar date
- Empty scheduling configuration

### Processing Errors
- Payment gateway failure for scheduled donation
- Calendar conversion failure
- Invalid date calculation result
- Database constraint violations

### Error Responses
```python
{
    "error": "INVALID_SCHEDULING_PATTERN",
    "message": "Day of month must be between 1 and 31",
    "field": "days_of_month"
}
```

## Testing Strategy

### Unit Tests
- Calendar conversion functions
- Next date calculation for each scheduling type
- Invalid date handling (Feb 31, etc.)
- Validation logic for all scheduling patterns

### Property-Based Tests
- Next date calculation consistency (Property 1)
- Date advancement (Property 2)
- Invalid date handling (Property 3)
- Calendar round-trip (Property 4)
- Multiple dates ordering (Property 6)
- Leap year handling (Property 8)

### Integration Tests
- End-to-end scheduled donation creation and processing
- Recurring donation with custom scheduling
- Calendar system switching
- Payment processing on scheduled dates

### Edge Cases
- February 29 in leap and non-leap years
- Month-end dates (29, 30, 31)
- Hindu calendar date conversions
- Multiple dates spanning year boundaries
- Timezone handling for scheduled dates

## Implementation Notes

### Calendar Library
Use `convertdate` Python library for Hindu calendar conversions:
```python
from convertdate import hindu

# Convert Gregorian to Hindu
hindu_date = hindu.from_gregorian(2024, 1, 15)

# Convert Hindu to Gregorian
gregorian_date = hindu.to_gregorian(year, month, day)
```

### Backward Compatibility
- Existing recurring donations will have `scheduling_type = "simple"`
- Existing logic continues to work unchanged
- New scheduling types are opt-in

### Performance Considerations
- Index on `scheduled_date` for scheduled_donations table
- Index on `next_payment_date` for recurring_donations table
- Batch processing for due donations
- Cache calendar conversions for common dates

### UI/UX Considerations
- Progressive disclosure: show advanced scheduling options only when selected
- Calendar picker adapts to selected calendar system
- Clear visual representation of scheduling pattern
- Preview of next 3-5 payment dates
- Confirmation dialog showing schedule before creation
