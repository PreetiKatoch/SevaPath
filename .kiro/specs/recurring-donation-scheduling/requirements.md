# Requirements Document

## Introduction

This document specifies the requirements for enhancing the donation scheduling feature to allow donors to specify custom scheduling patterns for their donations. This includes both recurring donations (that repeat) and one-time scheduled donations (that occur once on a specific future date). Currently, recurring donations only support basic frequency options (monthly, quarterly, yearly) with automatic date calculation. This enhancement will allow donors to:
- Schedule one-time donations for specific future dates
- Choose specific days of the month for recurring donations
- Choose specific days of the week for recurring donations
- Choose multiple specific dates within a year or month for recurring donations

## Glossary

- **Recurring Donation**: A donation configuration that automatically processes payments at regular intervals
- **Scheduled Donation**: A one-time donation configured to be processed on a specific future date
- **Scheduling Pattern**: The rule that determines when a donation should be processed
- **Day of Month**: A specific day number (1-31) within a month
- **Day of Week**: A specific day of the week (Monday-Sunday)
- **Frequency**: The interval between donations (weekly, monthly, quarterly, yearly, or one-time)
- **Next Payment Date**: The calculated date when the next donation will be processed
- **Multiple Date Pattern**: A scheduling pattern with multiple specific dates (e.g., 1st and 15th of every month)
- **Gregorian Calendar**: The Western calendar system (January-December)
- **Hindu Calendar**: The traditional Indian calendar system with months like Chaitra, Vaishakha, etc.
- **Calendar Preference**: The donor's choice of calendar system for date selection and display
- **System**: The NGO Donation Platform

## Requirements

### Requirement 1

**User Story:** As a donor, I want to choose a specific day of the month for my recurring donations, so that I can align donations with my salary date or budget cycle.

#### Acceptance Criteria

1. WHEN setting up a monthly recurring donation, THE System SHALL provide an option to select a specific day of the month (1-31)
2. WHEN a donor selects day 29, 30, or 31, THE System SHALL process the donation on the last day of months that have fewer days
3. WHEN calculating the next payment date, THE System SHALL use the selected day of month
4. WHEN the selected day is invalid for the current month, THE System SHALL use the last valid day of that month
5. WHERE a donor does not specify a day of month, THE System SHALL use the current date as the default

### Requirement 2

**User Story:** As a donor, I want to choose a specific day of the week for my weekly recurring donations, so that I can donate on a consistent weekday.

#### Acceptance Criteria

1. WHEN setting up a weekly recurring donation, THE System SHALL provide an option to select a specific day of the week
2. WHEN a donor selects a day of the week, THE System SHALL calculate the next occurrence of that weekday
3. WHEN processing weekly donations, THE System SHALL maintain the selected day of the week across all payments
4. WHERE a donor does not specify a day of week, THE System SHALL use the current weekday as the default

### Requirement 3

**User Story:** As a donor, I want to choose a specific date for my yearly recurring donations, so that I can donate on meaningful dates like birthdays or anniversaries.

#### Acceptance Criteria

1. WHEN setting up a yearly recurring donation, THE System SHALL provide an option to select a specific month and day
2. WHEN a donor selects February 29, THE System SHALL process the donation on February 28 in non-leap years
3. WHEN calculating the next payment date for yearly donations, THE System SHALL use the selected month and day
4. WHERE a donor does not specify a date, THE System SHALL use the current date as the default

### Requirement 4

**User Story:** As a donor, I want to see my selected scheduling pattern displayed clearly, so that I can verify when my donations will be processed.

#### Acceptance Criteria

1. WHEN viewing a recurring donation, THE System SHALL display the scheduling pattern in human-readable format
2. WHEN the scheduling pattern is day of month, THE System SHALL display "Every [day] of the month"
3. WHEN the scheduling pattern is day of week, THE System SHALL display "Every [weekday]"
4. WHEN the scheduling pattern is specific date, THE System SHALL display "Every [month] [day]"
5. WHEN viewing the next payment date, THE System SHALL show the calculated date based on the scheduling pattern

### Requirement 5

**User Story:** As a donor, I want to update the scheduling pattern of my existing recurring donation, so that I can adjust to changes in my financial situation.

#### Acceptance Criteria

1. WHEN updating a recurring donation, THE System SHALL allow modification of the scheduling pattern
2. WHEN the scheduling pattern is changed, THE System SHALL recalculate the next payment date
3. WHEN the next payment date is recalculated, THE System SHALL use the new scheduling pattern
4. WHEN the update is successful, THE System SHALL display a confirmation message with the new schedule
5. WHEN editing a recurring donation with specific dates, THE System SHALL display the existing dates and allow modification
6. WHEN editing specific dates, THE System SHALL provide options to add new dates or remove existing dates

### Requirement 6

**User Story:** As a system administrator, I want the payment processor to correctly handle all scheduling patterns, so that donations are processed on the correct dates.

#### Acceptance Criteria

1. WHEN the payment processor runs, THE System SHALL check all active recurring donations
2. WHEN a recurring donation is due based on its scheduling pattern, THE System SHALL process the payment
3. WHEN a payment is processed, THE System SHALL calculate the next payment date using the scheduling pattern
4. WHEN calculating the next payment date, THE System SHALL handle edge cases like month-end dates and leap years
5. WHEN a scheduling pattern cannot be satisfied, THE System SHALL use the closest valid date

### Requirement 7

**User Story:** As a donor, I want to schedule a one-time donation for a specific future date instead of paying immediately, so that I can plan donations for special occasions or align with my budget.

#### Acceptance Criteria

1. WHEN creating a one-time donation, THE System SHALL provide two options: "Pay Now" or "Schedule for Later"
2. WHEN "Schedule for Later" is selected, THE System SHALL display a date picker for selecting the future date
3. WHEN a donor selects a future date, THE System SHALL validate the date is not in the past
4. WHEN a scheduled donation is created, THE System SHALL store it with status "scheduled" and not process payment immediately
5. WHEN the scheduled date arrives, THE System SHALL process the donation automatically
6. WHEN a scheduled donation is processed, THE System SHALL not create future occurrences
7. WHEN viewing scheduled donations, THE System SHALL display them separately from recurring donations

### Requirement 8

**User Story:** As a donor, I want to set up recurring donations on multiple specific days within a month, so that I can split my donations across payday dates.

#### Acceptance Criteria

1. WHEN setting up a monthly recurring donation, THE System SHALL allow selection of multiple days of the month
2. WHEN multiple days are selected, THE System SHALL process donations on each selected day
3. WHEN calculating next payment dates, THE System SHALL determine all upcoming dates within the period
4. WHEN displaying the schedule, THE System SHALL show all selected days
5. WHERE selected days exceed the month length, THE System SHALL use the last day of that month

### Requirement 9

**User Story:** As a donor, I want to set up recurring donations on multiple specific dates within a year, so that I can donate on multiple meaningful occasions.

#### Acceptance Criteria

1. WHEN setting up a yearly recurring donation, THE System SHALL allow selection of multiple specific dates
2. WHEN multiple dates are selected, THE System SHALL process donations on each selected date annually
3. WHEN calculating next payment dates, THE System SHALL determine all upcoming dates within the year
4. WHEN displaying the schedule, THE System SHALL show all selected dates
5. WHERE a selected date is February 29, THE System SHALL use February 28 in non-leap years

### Requirement 10

**User Story:** As a donor, I want to choose between Gregorian and Hindu calendar systems for scheduling my donations, so that I can align donations with religious or cultural dates.

#### Acceptance Criteria

1. WHEN setting up a donation schedule, THE System SHALL provide an option to select calendar preference (Gregorian or Hindu)
2. WHEN Hindu calendar is selected, THE System SHALL display Hindu calendar months and dates for selection
3. WHEN a Hindu calendar date is selected, THE System SHALL convert it to Gregorian calendar for internal processing
4. WHEN displaying scheduled dates to the donor, THE System SHALL show dates in the donor's preferred calendar
5. WHEN processing donations, THE System SHALL use Gregorian calendar internally regardless of display preference
6. WHEN a Hindu calendar date does not have a direct Gregorian equivalent, THE System SHALL use the closest valid date

### Requirement 11

**User Story:** As a donor, I want validation on my scheduling choices, so that I don't create invalid donation schedules.

#### Acceptance Criteria

1. WHEN selecting a day of month, THE System SHALL validate the input is between 1 and 31
2. WHEN selecting a day of week, THE System SHALL validate the input is a valid weekday
3. WHEN selecting a specific date, THE System SHALL validate the month and day combination is valid
4. WHEN selecting a future date for scheduled donation, THE System SHALL validate it is not in the past
5. WHEN selecting a Hindu calendar date, THE System SHALL validate it is a valid date in the Hindu calendar
6. WHEN validation fails, THE System SHALL display a clear error message
7. WHEN validation succeeds, THE System SHALL allow the donation to be created
