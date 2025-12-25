# Receipt API Route Conflict - FIXED

## Issue
User Kuttu was still getting "Failed to load receipts: Invalid JSON response from server" error even after the server was started.

## Root Cause
**Route Conflict**: The receipt API router had prefix `/receipts`, which created a conflict with the HTML page route `/receipts` in `src/main.py`.

When the frontend called `/receipts`, FastAPI was matching the HTML route first (which returns the receipts.html file) instead of the API endpoint, causing the "Invalid JSON response" error.

## Solution

### 1. Changed API Router Prefix
**File**: `src/api/receipt.py`

Changed from:
```python
router = APIRouter(prefix="/receipts", tags=["receipts"])
```

To:
```python
router = APIRouter(prefix="/api/receipts", tags=["receipts"])
```

### 2. Updated Frontend API Client
**File**: `src/static/js/api.js`

Updated all receipt endpoint calls to use `/api/receipts` instead of `/receipts`:
- `GET /api/receipts` - Get receipts list
- `GET /api/receipts/{id}/download` - Download receipt PDF
- `POST /api/receipts/bulk-download` - Bulk download receipts

### 3. Restarted Server
Stopped and restarted the server to apply the changes.

## API Endpoints Now Available

### Receipt Endpoints (with /api prefix)
- `GET /api/receipts` - Get all receipts for authenticated donor
- `GET /api/receipts/{receipt_id}` - Get specific receipt
- `GET /api/receipts/{receipt_id}/download` - Download receipt PDF
- `POST /api/receipts/generate` - Generate new receipt
- `POST /api/receipts/filter` - Filter receipts (POST version)
- `POST /api/receipts/deliver` - Deliver receipt via email/WhatsApp
- `POST /api/receipts/bulk-download` - Download multiple receipts as ZIP

### HTML Routes (no /api prefix)
- `GET /receipts` - Serves receipts.html page
- `GET /dashboard` - Serves dashboard.html page
- `GET /donate` - Serves donate.html page
- etc.

## Testing

### Test from Browser Console
After logging in as Kuttu, open browser console (F12) and run:

```javascript
// Test receipts API
fetch('/api/receipts', {
    headers: {
        'Authorization': 'Bearer ' + localStorage.getItem('auth_token')
    }
})
.then(r => r.json())
.then(data => console.log('Receipts:', data))
.catch(err => console.error('Error:', err));
```

Expected response:
```json
[
    {
        "id": "d9a9b170-...",
        "amount": 2100.0,
        "donation_date": "2025-12-18",
        ...
    },
    {
        "id": "d41e6a02-...",
        "amount": 1100.0,
        "donation_date": "2025-12-18",
        ...
    }
]
```

## Verification

### Database State
✅ Kuttu has 2 receipts in database:
- ₹2100 on 2025-12-18
- ₹1100 on 2025-12-18

### Server Status
✅ Server running at http://localhost:8000
✅ Process ID: 3

### API Routes
✅ Receipt API now at `/api/receipts/*`
✅ HTML page still at `/receipts`
✅ No route conflicts

## What Changed

| Component | Before | After |
|-----------|--------|-------|
| API Router Prefix | `/receipts` | `/api/receipts` |
| Frontend API Call | `/receipts` | `/api/receipts` |
| HTML Route | `/receipts` | `/receipts` (unchanged) |
| Route Conflict | ❌ Yes | ✅ No |

## Next Steps for User

1. **Refresh your browser** (Ctrl+F5 or Cmd+Shift+R) to clear cache
2. **Login as Kuttu** if not already logged in
3. **Click on "Receipts"** in the navigation menu
4. **You should now see** your 2 receipts displayed without errors

## Why This Happened

FastAPI routes are matched in the order they're defined. The HTML route `/receipts` was defined directly on the app object, while the API route was defined in a router with the same prefix. FastAPI matched the HTML route first, returning HTML instead of JSON.

By adding the `/api` prefix to the receipt router, we ensure:
- API calls go to `/api/receipts` → Returns JSON
- Page navigation goes to `/receipts` → Returns HTML

This is consistent with other API endpoints like `/api/donations`, `/api/payments`, etc.

## Summary

✅ **Fixed**: Route conflict resolved by adding `/api` prefix to receipt router
✅ **Updated**: Frontend API client to use new `/api/receipts` endpoints  
✅ **Restarted**: Server now running with updated routes
✅ **Verified**: Kuttu's 2 receipts exist in database and are ready to display

The "Invalid JSON response" error should now be completely resolved!
