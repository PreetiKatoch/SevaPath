# Quick Test Guide for UI Fixes

## Prerequisites
1. Server is running: `python -m uvicorn src.main:app --reload`
2. You have a verified donor account (use `quick_verify_donor.py` if needed)

## Test 1: User Name Display (Green with Role)

### Steps:
1. Open browser: `http://localhost:8000/login.html`
2. Login with your credentials:
   - Phone: `+919535681818`
   - Password: Your password
3. After successful login, look at the header navigation

### Expected Result:
✅ You should see your name in **GREEN** with role in parentheses:
```
Your Name (Donor)
```

### If It Doesn't Work:
- Open browser console (F12)
- Check for errors
- Clear localStorage: `localStorage.clear()` in console
- Try logging in again

## Test 2: NGO Search

### Steps:
1. Go to: `http://localhost:8000/search.html`
2. Click "Search" button without any filters

### Expected Result:
✅ You should see a list of NGOs with:
- NGO name
- Location (city, state)
- Description
- Cause tags (colored badges)
- Rating badge (⭐ X.X - Excellent/Good/Fair/Poor)
- "Donate" and "View Details" buttons

### Test Filters:
1. **Text Search**: Type "education" in search box → Click Search
   - Should show NGOs with "education" in name/description
   
2. **Cause Filter**: Select "Education" from dropdown → Click Search
   - Should show only NGOs with Education cause
   
3. **Location Filter**: Select a state → Click Search
   - Should show only NGOs in that state

4. **Clear Filters**: Click "Clear Filters" button
   - Should reset all filters and show all NGOs

### If No Results Show:
Check if you have approved NGOs in database:
```bash
python -c "from src.database import SessionLocal; from src.models.ngo import NGO, NGOStatus; db = SessionLocal(); ngos = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).all(); print(f'Approved NGOs: {len(ngos)}'); [print(f'  - {ngo.name}') for ngo in ngos[:5]]; db.close()"
```

If no approved NGOs, you need to:
1. Register an NGO via `/ngo-portal/register.html`
2. Approve it manually in database or via admin panel

## Test 3: User Display Persistence

### Steps:
1. Login successfully
2. Navigate to different pages:
   - `/search.html`
   - `/dashboard.html`
   - `/`
3. Check header on each page

### Expected Result:
✅ Your name should appear in green on ALL pages

## Test 4: Logout

### Steps:
1. While logged in, click "Logout" in header
2. Check header after logout

### Expected Result:
✅ User name should disappear
✅ "Login" and "Register" links should appear
✅ "Dashboard" link should be hidden

## Common Issues

### Issue: "No NGOs found"
**Solution**: 
- Check if NGOs exist and are approved
- Check browser console for API errors
- Verify search endpoint: `http://localhost:8000/search/ngos`

### Issue: User name not showing
**Solution**:
- Check if `/donors/me` endpoint works
- Open browser console and check for errors
- Verify token is saved: `localStorage.getItem('auth_token')`

### Issue: Search returns error
**Solution**:
- Check server logs for errors
- Verify database connection
- Check if search service is working

## Success Criteria

✅ User name displays in green with role after login
✅ User name persists across page navigation
✅ User name disappears after logout
✅ NGO search returns results
✅ Search filters work correctly
✅ NGO cards display all information
✅ Rating badges show correct colors

## Quick Debug Commands

```bash
# Check if donor exists and is verified
python debug_donor_login.py +919535681818

# Check approved NGOs
python -c "from src.database import SessionLocal; from src.models.ngo import NGO, NGOStatus; db = SessionLocal(); print(f'Approved: {db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).count()}'); db.close()"

# Test search API directly
curl "http://localhost:8000/search/ngos"

# Test with auth token
curl -H "Authorization: Bearer YOUR_TOKEN" "http://localhost:8000/donors/me"
```

## Report Issues

If you find any issues, please provide:
1. Browser console errors (F12 → Console tab)
2. Network tab errors (F12 → Network tab)
3. Steps to reproduce
4. Expected vs actual behavior
