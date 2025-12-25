# Donation Flow Fix

## Problem

When trying to make a donation from the donate page, users were getting "Failed to process donation: Not Found" error.

## Root Causes

### 1. Wrong API Endpoint
**Issue**: The `createDonation()` method in `api.js` was calling `/api/donations` but the actual endpoint is `/api/donations/one-time`.

**Fix**: Updated the endpoint to `/api/donations/one-time`.

### 2. Missing Required Fields
**Issue**: The donation API requires `donor_id` and `payment_method` fields, but the frontend wasn't sending them.

**Fix**: 
- Fetch current user info to get `donor_id`
- Add default `payment_method: 'upi'`
- Changed `metadata.anonymous` to `is_anonymous` (top-level field)

### 3. Donor Context Preservation
**Question**: "Do I lose the Donor context when navigating to NGO page?"

**Answer**: No, the donor context is preserved through:
- Authentication token stored in `localStorage` as `auth_token`
- User info stored in `localStorage` as `user_info`
- These persist across page navigation
- The token is sent with every API request via the `Authorization` header

## What Was Fixed

### Files Modified:

1. **src/static/js/api.js**
   - Changed `/api/donations` → `/api/donations/one-time`

2. **src/templates/donate.html**
   - Fetch current user to get `donor_id`
   - Add required `payment_method` field
   - Fix `is_anonymous` field (was nested in metadata)
   - Add `donor_id` to recurring donations too
   - Added user display element to header

## API Requirements

### One-Time Donation Endpoint: `POST /api/donations/one-time`

**Required Fields:**
```json
{
  "donor_id": "string",        // Donor ID (from authenticated user)
  "ngo_id": "string",          // NGO ID
  "amount": 100.0,             // Amount (must be positive)
  "currency": "INR",           // Currency code
  "payment_method": "upi",     // Payment method (upi, card, netbanking, wallet)
  "is_anonymous": false        // Optional: anonymous donation
}
```

**Optional Fields:**
```json
{
  "campaign_id": "string"      // Optional: specific campaign
}
```

**Response:**
```json
{
  "donation_id": "string",
  "payment_url": "string",
  "session_id": "string",
  "status": "pending"
}
```

### Recurring Donation Endpoint: `POST /api/donations/recurring`

**Required Fields:**
```json
{
  "donor_id": "string",
  "ngo_id": "string",
  "amount": 100.0,
  "currency": "INR",
  "frequency": "monthly",      // monthly, quarterly, yearly
  "payment_method": "upi"
}
```

## How Donor Context Works

### Authentication Flow:
1. **Login**: User logs in → Token saved to `localStorage.auth_token`
2. **User Info**: After login → User info saved to `localStorage.user_info`
3. **Navigation**: User navigates to any page → Token and user info persist
4. **API Calls**: Every API call includes `Authorization: Bearer <token>` header
5. **User Display**: Header shows user name in green (from `user_info`)

### Context Preservation:
```javascript
// Token is stored
localStorage.setItem('auth_token', token);

// User info is stored
localStorage.setItem('user_info', JSON.stringify({
  name: "John Doe",
  role: "DONOR"
}));

// Token is sent with every request
headers: {
  'Authorization': `Bearer ${this.token}`
}
```

### Across Pages:
- ✅ Search page → Donate page: Context preserved
- ✅ Donate page → Dashboard: Context preserved
- ✅ Any page → Any page: Context preserved
- ❌ Only lost on: Logout or browser data clear

## Testing the Fix

### Test Donation Flow:

1. **Login as donor**:
   ```
   http://localhost:8000/login.html
   ```

2. **Search for NGO**:
   ```
   http://localhost:8000/search.html
   ```

3. **Click "Donate" on an NGO**:
   - Should navigate to `/donate?ngo=<ngo_id>`
   - Should show NGO details
   - Should show your name in green in header (donor context preserved!)

4. **Fill donation form**:
   - Enter amount
   - Optionally add message
   - Check "anonymous" if desired

5. **Click "Proceed to Payment"**:
   - Should create donation successfully
   - Should show "Redirecting to payment gateway..."
   - Should redirect to dashboard after completion

### Expected Behavior:

✅ No "Not Found" error
✅ Donation created successfully
✅ User name visible in header throughout
✅ Can navigate back and forth without losing context

### If Still Getting Errors:

1. **Check browser console** (F12 → Console):
   - Look for API errors
   - Check request/response in Network tab

2. **Verify authentication**:
   ```javascript
   // In browser console
   localStorage.getItem('auth_token')  // Should return token
   localStorage.getItem('user_info')   // Should return user info
   ```

3. **Check NGO is approved**:
   ```bash
   python manage_ngo_status.py --list
   # NGO should be in APPROVED status
   ```

4. **Verify donor is logged in**:
   ```bash
   python debug_donor_login.py <phone_number>
   # Should show donor is verified and active
   ```

## API Error Handling

The donation API can return these errors:

| Error | Status | Reason | Solution |
|-------|--------|--------|----------|
| "Donor not found" | 404 | Invalid donor_id | Ensure user is logged in |
| "NGO not found" | 404 | Invalid ngo_id | Check NGO exists |
| "NGO is not approved" | 400 | NGO not approved | Approve NGO using manage_ngo_status.py |
| "Donation amount must be positive" | 400 | Amount <= 0 | Enter valid amount |
| "Cannot create donation for another donor" | 403 | donor_id mismatch | Don't modify donor_id |

## Summary

✅ **Fixed**: API endpoint mismatch
✅ **Fixed**: Missing required fields (donor_id, payment_method)
✅ **Fixed**: Field structure (is_anonymous)
✅ **Confirmed**: Donor context is preserved across navigation
✅ **Added**: User display in donate page header

The donation flow should now work correctly from search → donate → payment!
