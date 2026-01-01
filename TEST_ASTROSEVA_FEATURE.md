# Testing AstroSeva Feature - Quick Guide

## Prerequisites
- Backend running on `http://192.168.1.107:8000`
- SevaPath app running on `http://localhost:8081`
- Test donor account: `+919999999999` / `TestDonor123!`

## Installation
The required date/time picker package has been installed:
```bash
npx expo install @react-native-community/datetimepicker
```

## Restart SevaPath
After installing the new package, restart the Expo dev server:
```bash
cd SevaPath
npm start
```

## Test Scenarios

### Scenario 1: Guest User (Not Logged In)
1. Open app at `http://localhost:8081`
2. Navigate to AstroSeva (from home or bottom tab)
3. **Expected**: See hero banner with "Sign In to Start" button
4. **Expected**: See "Why AstroSeva?" benefits list
5. Click "Sign In to Start"
6. **Expected**: Navigate to sign-in page

### Scenario 2: New User (No Birth Details)
1. Sign in with test account
2. Navigate to AstroSeva
3. **Expected**: See "Birth Details Required" card with warning icon
4. **Expected**: See explanation message
5. **Expected**: See "Add Birth Details" button
6. Click "Add Birth Details"
7. **Expected**: Navigate to profile page
8. **Expected**: Birth details section auto-expands
9. **Expected**: Edit form is visible

### Scenario 3: Adding Birth Details
1. Follow Scenario 2 to get to profile edit form
2. Click on "Birth Date" field
3. **Expected**: Date picker appears
4. Select a date (e.g., January 15, 1990)
5. Click on "Birth Time" field
6. **Expected**: Time picker appears
7. Select a time (e.g., 2:30 PM)
8. Enter birth place (e.g., "Mumbai, India")
9. Click "Save"
10. **Expected**: Loading indicator shows
11. **Expected**: Success alert appears
12. **Expected**: Form closes, shows saved details
13. Navigate back to AstroSeva
14. **Expected**: See dasha periods and recommendations

### Scenario 4: Viewing Dasha and Recommendations
1. Sign in with account that has birth details
2. Navigate to AstroSeva
3. **Expected**: See loading indicator
4. **Expected**: See birth details summary (date, time, place)
5. **Expected**: See "Your Current Dasha Periods" section
6. **Expected**: See Mahadasha card with planet name and dates
7. **Expected**: See Antardasha card with planet name and dates
8. **Expected**: See "Recommended Remedies" section
9. **Expected**: Each remedy shows:
   - Planet name
   - Remedy item
   - Description
   - Amount
   - Cause badge
   - "Find NGOs" button

### Scenario 5: Finding NGOs for Remedy
1. Follow Scenario 4 to see recommendations
2. Click "Find NGOs" on any remedy
3. **Expected**: Navigate to NGO list page
4. **Expected**: NGOs filtered by planet (if available)
5. **Expected**: Can view and donate to NGOs

### Scenario 6: Editing Birth Details
1. Sign in with account that has birth details
2. Navigate to profile
3. Expand "Birth Details for AstroSeva" section
4. **Expected**: See current birth details displayed
5. Click "Edit Birth Details"
6. **Expected**: Form appears with current values pre-filled
7. Modify any field
8. Click "Save"
9. **Expected**: Changes saved successfully
10. **Expected**: Updated details displayed

### Scenario 7: Canceling Edit
1. Follow Scenario 6 steps 1-6
2. Modify any field
3. Click "Cancel"
4. **Expected**: Form closes
5. **Expected**: Original details still displayed (changes discarded)

## API Endpoints to Verify

### 1. Get Birth Details
```bash
curl -X GET http://192.168.1.107:8000/api/donors/me/birth-details \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected 200 Response:**
```json
{
  "date_of_birth": "1990-01-15",
  "time_of_birth": "14:30:00",
  "place_of_birth": "Mumbai, India",
  "birth_latitude": 19.0760,
  "birth_longitude": 72.8777,
  "dasha_last_calculated": "2024-12-27T10:30:00"
}
```

**Expected 404 Response (no birth details):**
```json
{
  "detail": "Birth details not found. Please add your birth details first."
}
```

### 2. Save Birth Details
```bash
curl -X PUT http://192.168.1.107:8000/api/donors/me/birth-details \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "date_of_birth": "1990-01-15",
    "time_of_birth": "14:30:00",
    "place_of_birth": "Mumbai, India"
  }'
```

**Expected 200 Response:**
```json
{
  "date_of_birth": "1990-01-15",
  "time_of_birth": "14:30:00",
  "place_of_birth": "Mumbai, India",
  "birth_latitude": 19.0760,
  "birth_longitude": 72.8777,
  "dasha_last_calculated": "2024-12-27T10:30:00"
}
```

### 3. Get Dasha Periods
```bash
curl -X GET http://192.168.1.107:8000/api/dasha/periods \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected 200 Response:**
```json
{
  "mahadasha": {
    "planet": "Jupiter",
    "start_date": "2020-01-01",
    "end_date": "2036-01-01",
    "is_current": true
  },
  "antardasha": {
    "planet": "Saturn",
    "start_date": "2024-01-01",
    "end_date": "2026-06-01",
    "is_current": true
  },
  "calculated_at": "2024-12-27T10:30:00"
}
```

### 4. Get Recommendations
```bash
curl -X GET http://192.168.1.107:8000/api/dasha/recommendations \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected 200 Response:**
```json
{
  "recommendations": [
    {
      "id": "rec_123",
      "mahadasha_planet": "Jupiter",
      "antardasha_planet": "Saturn",
      "remedy_item": {
        "name": "Yellow Channa Daal",
        "quantity": 1.0,
        "unit": "kg",
        "base_price_inr": 100,
        "equivalent_amount": 100
      },
      "recommended_cause": "Education",
      "description": "Donate yellow items to strengthen Jupiter",
      "priority": 1,
      "matching_ngos": ["ngo_1", "ngo_2"],
      "is_active": true,
      "created_at": "2024-12-27T10:30:00"
    }
  ],
  "total_count": 3,
  "active_count": 3
}
```

## Common Issues and Solutions

### Issue: Date/Time Picker Not Showing
**Solution**: Make sure the package is installed and app is restarted
```bash
cd SevaPath
npx expo install @react-native-community/datetimepicker
npm start
```

### Issue: "Birth details not found" Error
**Solution**: This is expected for new users. Follow the flow to add birth details.

### Issue: Dasha Calculation Fails
**Possible Causes**:
- Birth details incomplete
- Backend vedic astrology service not working
- Invalid birth date/time/place

**Solution**: Check backend logs and verify birth details are saved correctly.

### Issue: No Recommendations Showing
**Possible Causes**:
- Dasha not calculated yet
- No matching remedies in database
- Backend recommendation service error

**Solution**: Check backend logs and verify planetary mappings are populated.

### Issue: NGO Search Returns Empty
**Possible Causes**:
- No NGOs tagged with that planet
- Backend search service error

**Solution**: Verify NGOs have dasha tags in database.

## Success Indicators

✅ Guest view shows properly
✅ Authentication check works
✅ Birth details form appears when needed
✅ Date and time pickers work
✅ Birth details save successfully
✅ Dasha periods display correctly
✅ Recommendations show with all details
✅ NGO search works for remedies
✅ Edit flow works properly
✅ Loading states appear
✅ Error messages are user-friendly

## Next Steps After Testing

1. **If all tests pass**: Feature is ready for production
2. **If issues found**: Document them and fix
3. **Performance testing**: Test with slow network
4. **Edge cases**: Test with invalid data
5. **UI polish**: Fine-tune spacing and colors if needed

## Notes

- Backend automatically geocodes birth place to coordinates
- Dasha is calculated automatically when birth details are saved
- Recommendations regenerate when dasha changes
- All dates are in YYYY-MM-DD format
- All times are in HH:MM:SS format (24-hour)
- Birth place should be in format: "City, Country"

## Status: Ready for Testing ✅

All code changes are complete. Install the package, restart the app, and begin testing!
