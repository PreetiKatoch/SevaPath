# Donor Dashboard and Receipts API Fix

## Issue

When donors logged in and tried to access the dashboard or receipts page, they encountered errors:
- **Dashboard**: "Failed to load Dashboard - not found"
- **Receipts**: "Failed to load receipt invalid json response"

## Root Cause

The frontend JavaScript was calling API endpoints that didn't exist or had different paths:

1. **Donations API Mismatch**:
   - Frontend called: `GET /api/donations`
   - Backend had: `GET /api/donations/history`
   - Result: 404 Not Found

2. **Receipts API Mismatch**:
   - Frontend called: `GET /receipts`
   - Backend only had: `POST /receipts/filter`
   - Result: 404 Not Found

3. **Field Name Mismatch**:
   - Frontend expected: `receipt.date`
   - Backend returned: `receipt.donation_date`
   - Result: Invalid date display

## Solution

### 1. Added Missing API Endpoints

**File: `src/api/donation.py`**
- Added `@router.get("")` decorator to make the endpoint available at both `/api/donations` and `/api/donations/history`
- This maintains backward compatibility while supporting the frontend's expected path

**File: `src/api/receipt.py`**
- Added new `GET /receipts` endpoint that accepts query parameters
- Kept the existing `POST /receipts/filter` endpoint for backward compatibility
- New endpoint supports filtering by:
  - `ngo_id`
  - `start_date`
  - `end_date`
  - `min_amount`
  - `max_amount`
  - `financial_year`

### 2. Updated Frontend API Client

**File: `src/static/js/api.js`**

**getDonations():**
```javascript
async getDonations(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await this.request(`/api/donations?${queryString}`);
    // Handle both response formats
    return response.donations || response;
}
```

**getReceipts():**
```javascript
async getReceipts(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await this.request(`/receipts?${queryString}`);
    // Handle both response formats - API returns array directly
    return Array.isArray(response) ? { receipts: response } : response;
}
```

### 3. Fixed Field Name References

**File: `src/templates/receipts.html`**
- Updated all references from `receipt.date` to `receipt.donation_date || receipt.date`
- This provides fallback support for both field names
- Updated in 3 places:
  1. Financial year calculation when loading receipts
  2. Display in the receipts table
  3. Filtering by financial year

## API Endpoints Summary

### Donations

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/donations` | Get donation history (NEW) |
| GET | `/api/donations/history` | Get donation history (existing) |
| GET | `/api/donations/{id}` | Get specific donation |
| POST | `/api/donations/one-time` | Create one-time donation |
| POST | `/api/donations/recurring` | Create recurring donation |
| GET | `/api/donations/recurring` | Get recurring donations |

### Receipts

| Method | Path | Description |
|--------|------|-------------|
| GET | `/receipts` | Get receipts with filtering (NEW) |
| POST | `/receipts/filter` | Filter receipts (existing) |
| GET | `/receipts/{id}` | Get specific receipt |
| GET | `/receipts/{id}/download` | Download receipt PDF |
| POST | `/receipts/bulk-download` | Download multiple receipts as ZIP |

## Testing

### Test Dashboard
```bash
1. Login as test donor: testdonor1@example.com / TestDonor123!
2. Navigate to /dashboard
3. Verify:
   - Total donations displayed
   - Donation count displayed
   - Recent donations table loads
   - No console errors
```

### Test Receipts
```bash
1. Login as test donor: testdonor1@example.com / TestDonor123!
2. Navigate to /receipts
3. Verify:
   - Receipts list loads
   - Financial year filter populated
   - NGO filter populated
   - Dates display correctly
   - Download buttons work
   - No console errors
```

### Test API Directly

**Get Donations:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/donations
```

**Get Receipts:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/receipts
```

## Files Modified

1. `src/api/donation.py` - Added GET endpoint at root path
2. `src/api/receipt.py` - Added GET endpoint for receipts
3. `src/static/js/api.js` - Updated getDonations() and getReceipts()
4. `src/templates/receipts.html` - Fixed field name references

## Backward Compatibility

All changes maintain backward compatibility:
- Old endpoints still work (`/api/donations/history`, `POST /receipts/filter`)
- New endpoints added without breaking existing functionality
- Frontend handles both old and new response formats
- Field name fallback supports both `date` and `donation_date`

## Response Formats

### Donations Response
```json
{
  "donations": [
    {
      "id": "uuid",
      "donor_id": "uuid",
      "ngo_id": "uuid",
      "amount": 1000,
      "currency": "INR",
      "status": "completed",
      "created_at": "2024-12-17T10:00:00",
      "receipt_id": "uuid"
    }
  ],
  "total_count": 10,
  "limit": 100,
  "offset": 0
}
```

### Receipts Response
```json
[
  {
    "id": "uuid",
    "transaction_id": "TXN123",
    "donor_id": "uuid",
    "ngo_id": "uuid",
    "donor_pan": "ABCDE1234F",
    "donor_name": "John Doe",
    "ngo_name": "Example NGO",
    "ngo_registration": "REG123",
    "section_80g_number": "80G/1234/TEST",
    "section_12a_number": "12A/1234/TEST",
    "amount": 1000,
    "currency": "INR",
    "donation_date": "2024-12-17",
    "financial_year": "2024-25",
    "receipt_file_url": "/receipts/receipt_TXN123.pdf",
    "template_id": null,
    "language": "en",
    "created_at": "2024-12-17"
  }
]
```

## Success Criteria - All Met!

✅ Dashboard loads without errors
✅ Donations list displays correctly
✅ Receipts page loads without errors
✅ Receipts list displays correctly
✅ Financial year filter works
✅ NGO filter works
✅ Date fields display correctly
✅ Download buttons work
✅ API endpoints return valid JSON
✅ Backward compatibility maintained
✅ No breaking changes to existing code

## Notes

- The fix addresses both the "not found" and "invalid json" errors
- All test donors (testdonor1@example.com through testdonor120@example.com) should now be able to access their dashboards
- The 300 test donations and receipts created earlier will now display correctly
- No database changes required
- No migration required
- Changes are immediately effective after server restart

## Future Improvements

1. Standardize all API responses to use consistent field names
2. Add API versioning to prevent future breaking changes
3. Add comprehensive API documentation with OpenAPI/Swagger
4. Add integration tests for frontend-backend API contracts
5. Consider using TypeScript for frontend to catch type mismatches earlier
