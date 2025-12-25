# Test Donation Flow - Quick Guide

## Prerequisites

1. ✅ Server running: `python -m uvicorn src.main:app --reload`
2. ✅ Donor account created and verified
3. ✅ At least one NGO approved

## Quick Setup

```bash
# 1. Verify donor
python quick_verify_donor.py +919535681818

# 2. Approve all NGOs
python manage_ngo_status.py --approve-all

# 3. Start server (if not running)
python -m uvicorn src.main:app --reload
```

## Test Steps

### Step 1: Login
1. Go to: `http://localhost:8000/login.html`
2. Login with your credentials
3. ✅ Should see your name in green in header

### Step 2: Search for NGO
1. Go to: `http://localhost:8000/search.html`
2. Click "Search" (or use filters)
3. ✅ Should see list of approved NGOs
4. ✅ Your name still visible in header

### Step 3: Select NGO
1. Click "Donate" button on any NGO
2. ✅ Should navigate to `/donate?ngo=<ngo_id>`
3. ✅ Should show NGO details
4. ✅ Your name still visible in header (context preserved!)

### Step 4: Make Donation
1. Select donation type (One-time or Recurring)
2. Enter amount (e.g., 1000)
3. Optionally add message
4. Optionally check "anonymous"
5. Click "Proceed to Payment"

### Expected Result:
✅ No "Not Found" error
✅ Shows "Redirecting to payment gateway..."
✅ Shows "Payment completed!"
✅ Redirects to dashboard

## What to Check

### ✅ Success Indicators:
- No errors in browser console
- Donation created successfully
- User name visible throughout
- Can navigate back and forth
- Context preserved across pages

### ❌ If You See Errors:

**"Not Found" Error:**
- Check browser console for details
- Verify NGO is approved: `python manage_ngo_status.py --list`
- Check you're logged in: Look for your name in header

**"Donor not found" Error:**
- Verify you're logged in
- Check token exists: `localStorage.getItem('auth_token')` in console
- Try logging out and back in

**"NGO is not approved" Error:**
- Approve NGO: `python manage_ngo_status.py --approve "NGO Name"`
- Or approve all: `python manage_ngo_status.py --approve-all`

**"Invalid phone number or password" Error:**
- Verify donor: `python debug_donor_login.py +919535681818`
- Quick verify: `python quick_verify_donor.py +919535681818`

## Browser Console Checks

Open browser console (F12) and check:

```javascript
// Should return token
localStorage.getItem('auth_token')

// Should return user info
localStorage.getItem('user_info')

// Should show user object
JSON.parse(localStorage.getItem('user_info'))
```

## Network Tab Checks

1. Open browser DevTools (F12)
2. Go to Network tab
3. Make a donation
4. Look for request to `/api/donations/one-time`
5. Check:
   - ✅ Status: 200 OK
   - ✅ Request includes `Authorization` header
   - ✅ Request body has `donor_id`, `ngo_id`, `amount`, `payment_method`
   - ✅ Response has `donation_id`

## Common Issues

### Issue: "Failed to process donation: Not Found"
**Solution**: This was the bug we just fixed! Clear browser cache and try again.

### Issue: User name not showing in header
**Solution**: 
- Logout and login again
- Check `localStorage.user_info` exists
- Verify `updateUserDisplay()` is called

### Issue: Context lost after navigation
**Solution**: 
- This shouldn't happen anymore
- Check if token is being cleared
- Verify `localStorage` is working

### Issue: NGO not appearing in search
**Solution**:
```bash
python manage_ngo_status.py --approve "NGO Name"
```

## Success Criteria

✅ Can login and see name in header
✅ Can search for NGOs
✅ Can navigate to donate page
✅ Name still visible on donate page
✅ Can fill donation form
✅ Can submit donation without errors
✅ Donation created successfully
✅ Can see donation in dashboard

## Full Flow Test

```bash
# Terminal 1: Start server
python -m uvicorn src.main:app --reload

# Terminal 2: Setup
python quick_verify_donor.py +919535681818
python manage_ngo_status.py --approve-all

# Browser:
# 1. http://localhost:8000/login.html
# 2. Login with +919535681818
# 3. http://localhost:8000/search.html
# 4. Click "Donate" on any NGO
# 5. Enter amount: 1000
# 6. Click "Proceed to Payment"
# 7. Should work! ✅
```

## Report Issues

If you still encounter issues, provide:
1. Browser console errors
2. Network tab request/response
3. Steps to reproduce
4. Expected vs actual behavior

The donation flow should now work perfectly! 🎉
