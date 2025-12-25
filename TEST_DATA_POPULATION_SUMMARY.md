# Test Data Population Summary

## Status: ✅ COMPLETED

Successfully populated the database with 20 test NGOs across 4 categories with varying risk ratings.

## Test NGOs Created

### Education (5 NGOs)
1. **Bright Future Education Trust** - Rating: 4.5/5.0 🟢 LOW RISK
   - Phone: +919900000001
   - Location: Bangalore, Karnataka
   - Causes: education, child_welfare

2. **Knowledge Foundation** - Rating: 4.2/5.0 🟡 MEDIUM RISK
   - Phone: +919900000002
   - Location: Mumbai, Maharashtra
   - Causes: education

3. **Digital Literacy Mission** - Rating: 3.8/5.0 🔴 HIGH RISK
   - Phone: +919900000003
   - Location: Pune, Maharashtra
   - Causes: education, skill_development

4. **Rural Education Initiative** - Rating: 4.0/5.0 🟡 MEDIUM RISK
   - Phone: +919900000004
   - Location: Jaipur, Rajasthan
   - Causes: education, rural_development

5. **Girls Education Trust** - Rating: 4.7/5.0 🟢 LOW RISK
   - Phone: +919900000005
   - Location: Delhi, Delhi
   - Causes: education, women_empowerment

### Healthcare (5 NGOs)
6. **Health For All Foundation** - Rating: 4.6/5.0 🟢 LOW RISK
   - Phone: +919900000006
   - Location: Chennai, Tamil Nadu
   - Causes: healthcare

7. **Mobile Medical Mission** - Rating: 4.3/5.0 🟡 MEDIUM RISK
   - Phone: +919900000007
   - Location: Hyderabad, Telangana
   - Causes: healthcare, rural_development

8. **Mental Health Support Network** - Rating: 4.1/5.0 🟡 MEDIUM RISK
   - Phone: +919900000008
   - Location: Bangalore, Karnataka
   - Causes: healthcare

9. **Nutrition & Wellness Trust** - Rating: 3.9/5.0 🔴 HIGH RISK
   - Phone: +919900000009
   - Location: Kolkata, West Bengal
   - Causes: healthcare, child_welfare

10. **Emergency Medical Response** - Rating: 4.8/5.0 🟢 LOW RISK
    - Phone: +919900000010
    - Location: Mumbai, Maharashtra
    - Causes: healthcare, disaster_relief

### Environment (5 NGOs)
11. **Green Earth Initiative** - Rating: 4.4/5.0 🟡 MEDIUM RISK
    - Phone: +919900000011
    - Location: Dehradun, Uttarakhand
    - Causes: environment

12. **Clean Water Foundation** - Rating: 4.2/5.0 🟡 MEDIUM RISK
    - Phone: +919900000012
    - Location: Ahmedabad, Gujarat
    - Causes: environment, rural_development

13. **Wildlife Protection Society** - Rating: 4.0/5.0 🟡 MEDIUM RISK
    - Phone: +919900000013
    - Location: Bhopal, Madhya Pradesh
    - Causes: environment, animal_welfare

14. **Renewable Energy Mission** - Rating: 3.7/5.0 🔴 HIGH RISK
    - Phone: +919900000014
    - Location: Gandhinagar, Gujarat
    - Causes: environment

15. **Ocean Conservation Trust** - Rating: 4.5/5.0 🟢 LOW RISK
    - Phone: +919900000015
    - Location: Visakhapatnam, Andhra Pradesh
    - Causes: environment

### Poverty Alleviation (5 NGOs)
16. **Hope & Livelihood Foundation** - Rating: 4.3/5.0 🟡 MEDIUM RISK
    - Phone: +919900000016
    - Location: Lucknow, Uttar Pradesh
    - Causes: poverty_alleviation, skill_development

17. **Microfinance Empowerment Trust** - Rating: 4.1/5.0 🟡 MEDIUM RISK
    - Phone: +919900000017
    - Location: Patna, Bihar
    - Causes: poverty_alleviation, women_empowerment

18. **Food Security Mission** - Rating: 3.8/5.0 🔴 HIGH RISK
    - Phone: +919900000018
    - Location: Indore, Madhya Pradesh
    - Causes: poverty_alleviation

19. **Shelter & Housing Trust** - Rating: 4.0/5.0 🟡 MEDIUM RISK
    - Phone: +919900000019
    - Location: Nagpur, Maharashtra
    - Causes: poverty_alleviation

20. **Rural Livelihood Development** - Rating: 4.6/5.0 🟢 LOW RISK
    - Phone: +919900000020
    - Location: Ranchi, Jharkhand
    - Causes: poverty_alleviation, rural_development

## Risk Distribution

- 🟢 **Low Risk (4.5+)**: 6 NGOs
- 🟡 **Medium Risk (4.0-4.4)**: 10 NGOs
- 🔴 **High Risk (<4.0)**: 4 NGOs

## Test Data Tagging

All test NGOs are tagged with registration numbers starting with `TEST-` for easy identification and cleanup:
- Education: `TEST-EDU-001` to `TEST-EDU-005`
- Healthcare: `TEST-HLT-001` to `TEST-HLT-005`
- Environment: `TEST-ENV-001` to `TEST-ENV-005`
- Poverty Alleviation: `TEST-POV-001` to `TEST-POV-005`

## Login Credentials

All test NGOs use the same default password:
- **Password**: `TestNGO123!`
- **Phone**: Use any phone number from the list above

## NGO Status

All 20 test NGOs are pre-approved with:
- Status: `APPROVED`
- Verified: Yes (today's date)
- Verified By: `TEST_SYSTEM`

This means they are immediately searchable and can receive donations.

## Cleanup

To remove all test NGOs from the database:

```bash
python cleanup_test_data.py
```

This will:
1. Find all NGOs with registration numbers starting with `TEST-`
2. Ask for confirmation
3. Delete all test NGOs permanently

## Verification

To verify the test NGOs are in the database:

```bash
# List all NGOs
python manage_ngo_status.py --list

# View details of a specific test NGO
python manage_ngo_status.py --details "Bright Future"
```

## Testing Search Functionality

You can now test the search functionality with various filters:

1. **By Category**:
   - Search for "education" → Should return 5 NGOs
   - Search for "healthcare" → Should return 5 NGOs
   - Search for "environment" → Should return 5 NGOs
   - Search for "poverty_alleviation" → Should return 5 NGOs

2. **By Location**:
   - Search in "Karnataka" → Should return 3 NGOs
   - Search in "Maharashtra" → Should return 5 NGOs
   - Search in "Gujarat" → Should return 2 NGOs

3. **By Rating**:
   - Filter by minimum rating 4.5 → Should return 6 NGOs
   - Filter by minimum rating 4.0 → Should return 16 NGOs

4. **By Name**:
   - Search for "Education" → Should return 5 NGOs
   - Search for "Health" → Should return 5 NGOs
   - Search for "Foundation" → Should return 3 NGOs

## Files Created/Modified

- `populate_test_ngos.py` - Script to populate test data
- `cleanup_test_data.py` - Script to remove test data
- `TEST_DATA_POPULATION_SUMMARY.md` - This summary document

## Notes

- All test NGOs have valid bank account information
- All test NGOs have proper rating breakdowns (compliance, efficiency, transparency, legal history)
- Test data is spread across multiple Indian states for geographic diversity
- Each category has a mix of risk levels for comprehensive testing
