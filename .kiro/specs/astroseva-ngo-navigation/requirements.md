# AstroSeva NGO Navigation Fix

## Problem Statement
When users click the "Find NGOs" button on remedy cards in the AstroSeva page, nothing happens. The navigation to the NGO list page is not working.

## Current Behavior
- User sees remedy recommendations with "Find NGOs" buttons
- Clicking "Find NGOs" button does nothing
- No navigation occurs
- No error messages shown

## Expected Behavior
- User clicks "Find NGOs" button on a remedy card (e.g., Jupiter remedy)
- App navigates to the NGO list page (`/ngos`)
- NGO list page filters NGOs by the selected planet
- Page header shows "NGOs for {Planet} Remedy"
- Only NGOs that support the selected planet's remedy are displayed

## User Stories

### Story 1: Navigate to Planet-Filtered NGO List
**As a** donor viewing my remedy recommendations  
**I want to** click "Find NGOs" on a remedy card  
**So that** I can see NGOs that support that specific planetary remedy

**Acceptance Criteria:**
- Clicking "Find NGOs" navigates to `/ngos` page
- Planet parameter is passed correctly in the URL
- Navigation happens immediately without delay
- No errors are thrown during navigation

### Story 2: Display Filtered NGO List
**As a** donor on the NGO list page  
**I want to** see only NGOs that support my selected planet's remedy  
**So that** I can donate to the right organizations

**Acceptance Criteria:**
- NGO list page receives planet parameter from URL
- Page calls `ApiService.searchNGOsByPlanet(planet)` API
- Only NGOs with matching dasha tags are displayed
- Page header shows "NGOs for {Planet} Remedy"
- Cause filter chips are hidden when filtering by planet

## Technical Requirements

### Navigation Fix
- Fix `handleFindNGOs` function in `AstroSeva.tsx`
- Ensure proper navigation syntax for expo-router
- Pass planet parameter correctly
- Add error handling and logging

### API Integration
- Verify `searchNGOsByPlanet` API method works correctly
- Ensure proper query parameter format (`dasha_planet={planet}`)
- Handle empty results gracefully
- Display loading state during API call

### User Experience
- Show loading indicator while navigating
- Display clear error messages if navigation fails
- Ensure smooth transition between pages
- Maintain app state during navigation

## Testing Checklist
- [ ] Click "Find NGOs" on Jupiter remedy card
- [ ] Verify navigation to `/ngos?planet=Jupiter`
- [ ] Confirm NGO list shows only Jupiter-tagged NGOs
- [ ] Check page header shows "NGOs for Jupiter Remedy"
- [ ] Verify cause filter chips are hidden
- [ ] Test with different planets (Sun, Moon, Mars, etc.)
- [ ] Test error handling when no NGOs found
- [ ] Verify back navigation works correctly

## Dependencies
- expo-router navigation system
- ApiService.searchNGOsByPlanet method
- Backend `/search/ngos?dasha_planet={planet}` endpoint
- NGO dasha tags in database

## Success Metrics
- Navigation success rate: 100%
- API response time: < 2 seconds
- User can find and donate to planet-specific NGOs
- Zero navigation errors in production
