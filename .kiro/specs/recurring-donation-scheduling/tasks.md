# Implementation Plan

- [x] 1. Database schema and models




  - Add new enums and fields to donation models
  - Create scheduled_donations table
  - Update recurring_donations table with new fields
  - _Requirements: 1.1, 2.1, 3.1, 7.1, 10.1_

- [x] 1.1 Create database migration for new schema


  - Create Alembic migration file
  - Add scheduled_donations table
  - Add columns to recurring_donations (scheduling_type, calendar_system, scheduling_config)
  - Add indexes for performance
  - _Requirements: All_

- [x] 1.2 Update donation models with new enums


  - Add SchedulingType enum (simple, day_of_month, day_of_week, specific_dates, one_time)
  - Add CalendarSystem enum (gregorian, hindu)
  - Update RecurringDonation model with new fields
  - Create ScheduledDonation model
  - _Requirements: 1.1, 2.1, 3.1, 7.1, 10.1_

- [x] 2. Calendar conversion service





  - Implement Hindu-Gregorian calendar conversion
  - Handle edge cases and invalid dates
  - _Requirements: 10.2, 10.3, 10.5, 10.6_

- [x] 2.1 Install and configure calendar library


  - Add convertdate library to requirements.txt
  - Create CalendarConverter service class
  - Add utility functions for calendar operations
  - _Requirements: 10.1_

- [x] 2.2 Implement calendar conversion methods


  - Implement hindu_to_gregorian() conversion
  - Implement gregorian_to_hindu() conversion
  - Implement get_hindu_months() helper
  - Handle conversion edge cases
  - _Requirements: 10.2, 10.3, 10.6_

- [x] 3. Scheduling engine core logic





  - Implement next date calculation for all scheduling types
  - Handle edge cases (month-end, leap years)
  - _Requirements: 1.3, 1.4, 2.3, 3.3, 6.3, 6.4_

- [x] 3.1 Create SchedulingEngine service class


  - Implement calculate_next_date() for simple frequency
  - Implement calculate_next_date() for day_of_month pattern
  - Implement calculate_next_date() for day_of_week pattern
  - Implement calculate_next_date() for specific_dates pattern
  - _Requirements: 1.3, 2.3, 3.3_

- [x] 3.2 Implement edge case handling


  - Handle invalid dates (Feb 31 -> Feb 28/29)
  - Handle leap year February 29
  - Handle month-end dates (29, 30, 31)
  - Implement handle_invalid_date() utility
  - _Requirements: 1.2, 1.4, 3.2, 6.4_

- [x] 3.3 Implement multiple dates support


  - Implement calculate_all_next_dates() for multiple dates in month
  - Implement calculate_all_next_dates() for multiple dates in year
  - Sort and return dates in chronological order
  - _Requirements: 8.2, 8.3, 9.2, 9.3_

- [x] 4. API endpoints for scheduled donations





  - Create endpoints for one-time scheduled donations
  - Update recurring donation endpoints with scheduling options
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [x] 4.1 Create scheduled donation schemas


  - Create ScheduledDonationRequest schema
  - Create ScheduledDonationResponse schema
  - Add validation for future dates
  - Add calendar_system field
  - _Requirements: 7.1, 7.2, 7.3, 10.1_

- [x] 4.2 Implement scheduled donation API endpoints


  - POST /api/donations/scheduled - create scheduled donation
  - GET /api/donations/scheduled - list scheduled donations
  - GET /api/donations/scheduled/{id} - get specific scheduled donation
  - DELETE /api/donations/scheduled/{id} - cancel scheduled donation
  - _Requirements: 7.1, 7.3, 7.4, 7.7_

- [x] 4.3 Update recurring donation schemas

  - Add scheduling_type field to RecurringDonationRequest
  - Add calendar_system field
  - Add scheduling_config field with validation
  - Update RecurringDonationResponse with new fields
  - _Requirements: 1.1, 2.1, 3.1, 8.1, 9.1, 10.1_

- [x] 4.4 Update recurring donation API endpoints

  - Update POST /api/donations/recurring with new scheduling options
  - Update PUT /api/donations/recurring/{id} to allow schedule changes
  - Add validation for scheduling patterns
  - _Requirements: 1.1, 5.1, 5.2, 11.1-11.7_

- [x] 5. Donation processing service updates





  - Update payment processor to handle scheduled donations
  - Update recurring donation processor with new scheduling logic
  - _Requirements: 6.1, 6.2, 6.3, 7.5_

- [x] 5.1 Update scheduled donation processor


  - Query scheduled donations due today
  - Process payment for each due donation
  - Update status to "processed"
  - Create donation record
  - Handle payment failures
  - _Requirements: 7.4, 7.5, 7.6_

- [x] 5.2 Update recurring donation processor


  - Use SchedulingEngine to calculate next dates
  - Handle multiple dates per period
  - Update next_payment_date after processing
  - Support all scheduling types
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 6. UI updates for donation forms





  - Add scheduling options to one-time donation form
  - Add advanced scheduling to recurring donation form
  - Add calendar system selector
  - _Requirements: 1.1, 2.1, 3.1, 7.1, 10.1_

- [x] 6.1 Update one-time donation form


  - Add "Pay Now" vs "Schedule for Later" radio buttons
  - Add date picker for scheduled donations
  - Add calendar system selector
  - Show preview of selected date
  - _Requirements: 7.1, 7.2, 10.1_

- [x] 6.2 Update recurring donation form


  - Add scheduling type selector (simple, day of month, day of week, specific dates)
  - Add day of month multi-select (1-31)
  - Add day of week multi-select (Mon-Sun)
  - Add specific dates picker for yearly donations
  - Add calendar system selector
  - Show/hide relevant fields based on selection
  - _Requirements: 1.1, 2.1, 3.1, 8.1, 9.1, 10.1_

- [x] 6.3 Add scheduling pattern display


  - Show human-readable scheduling pattern
  - Display next 3-5 payment dates as preview
  - Show dates in selected calendar system
  - Update display when pattern changes
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 10.4_

- [x] 6.4 Add Hindu calendar date picker

  - Create Hindu calendar month selector
  - Create tithi/day selector
  - Show Gregorian equivalent as preview
  - Validate Hindu calendar dates
  - _Requirements: 10.2, 10.4, 11.5_

- [x] 7. UI updates for viewing scheduled donations





  - Add scheduled donations list page
  - Update recurring donations display with scheduling info
  - _Requirements: 4.1-4.5, 7.7_


- [x] 7.1 Create scheduled donations page

  - List all scheduled donations for donor
  - Show scheduled date, amount, NGO
  - Add cancel button for each donation
  - Filter by status (scheduled, processed, cancelled)
  - _Requirements: 7.7_

- [x] 7.2 Update recurring donations display


  - Show scheduling pattern in human-readable format
  - Display next payment date(s)
  - Show calendar system being used
  - Add edit button to modify schedule
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 5.4_

- [x] 8. Validation and error handling




  - Implement comprehensive validation for all scheduling patterns
  - Add user-friendly error messages
  - _Requirements: 11.1-11.7_

- [x] 8.1 Implement scheduling validation


  - Validate day of month (1-31)
  - Validate day of week (1-7)
  - Validate specific dates (valid month/day combinations)
  - Validate future dates for scheduled donations
  - Validate Hindu calendar dates
  - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

- [x] 8.2 Add error handling and messages


  - Create user-friendly error messages for each validation
  - Handle calendar conversion errors
  - Handle payment processing errors
  - Display errors in UI
  - _Requirements: 11.6_


- [x] 9. Testing and documentation



  - Write unit tests for scheduling engine
  - Write integration tests for end-to-end flows
  - Update API documentation
  - _Requirements: All_


- [x] 9.1 Write unit tests for calendar conversion

  - Test Hindu to Gregorian conversion
  - Test Gregorian to Hindu conversion
  - Test edge cases and invalid dates
  - _Requirements: 10.2, 10.3, 10.6_

- [x] 9.2 Write unit tests for scheduling engine


  - Test next date calculation for each scheduling type
  - Test invalid date handling
  - Test leap year handling
  - Test multiple dates calculation
  - _Requirements: 1.3, 1.4, 2.3, 3.2, 3.3, 8.3, 9.3_

- [x] 9.3 Write integration tests


  - Test creating scheduled one-time donation
  - Test creating recurring donation with custom schedule
  - Test processing scheduled donations
  - Test calendar system switching
  - _Requirements: All_

- [x] 10. Checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Fix edit modal for specific dates scheduling










  - Add UI elements to edit modal for specific_dates scheduling type
  - Support both Gregorian and Hindu calendar specific dates
  - _Requirements: 5.1, 5.2, 9.1, 9.4_

- [x] 11.1 Add Gregorian specific dates UI to edit modal




  - Add date picker interface for multiple specific dates (month + day)
  - Display existing specific dates with remove buttons
  - Add "Add Date" button to add new specific dates
  - Validate month (1-12) and day (1-31) combinations
  - _Requirements: 5.1, 9.1, 9.4_

- [x] 11.2 Add Hindu specific dates UI to edit modal



  - Add Hindu calendar date picker for specific dates
  - Display existing Hindu dates with remove buttons
  - Add "Add Date" button for new Hindu dates
  - Show Gregorian equivalent as preview
  - _Requirements: 5.1, 10.2, 10.4_

- [x] 11.3 Populate edit modal with existing specific dates




  - Load existing specific_dates from scheduling_config
  - Display dates in appropriate format (Gregorian or Hindu)
  - Handle both single and multiple dates
  - _Requirements: 5.1, 9.4_

- [x] 11.4 Update edit form submission for specific dates




  - Collect all specific dates from UI
  - Format dates correctly for API submission
  - Validate at least one date is selected
  - Handle both Gregorian and Hindu calendar dates
  - _Requirements: 5.1, 5.2, 11.3_
