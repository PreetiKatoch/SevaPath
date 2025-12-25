# Frontend Integration - Troubleshooting Guide

## Quick Diagnostics

### Check Backend Health
```bash
curl http://localhost:8000/health
# Should return: {"status": "healthy"}
```

### Check Frontend Build
```bash
cd ngo-frontend
npm run build
# Should complete without errors
```

### Check CORS
```bash
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS \
     http://localhost:8000/api/donations
# Should return CORS headers
```

---

## Common Issues

### 1. CORS Error: "Access blocked by CORS policy"

**Symptoms:**
- Browser console shows CORS error
- API calls fail with 0 status code
- Network tab shows failed OPTIONS request

**Solutions:**

**A. Update Backend CORS (`.env`):**
```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourfrontend.com
```

**B. Restart Backend:**
```bash
python -m uvicorn src.main:app --reload
```

**C. Clear Browser Cache:**
- Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
- Or open DevTools → Network → Disable cache

**D. Verify CORS Middleware:**
```python
# src/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  # Important!
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### 2. 404 Error on Page Refresh (React Router)

**Symptoms:**
- Direct URL works initially
- Refreshing page shows 404
- Only happens in production

**Solutions:**

**A. CloudFront Error Pages:**

1. Go to CloudFront → Your Distribution → Error Pages
2. Create Custom Error Response:
   - HTTP Error Code: 404
   - Response Page Path: /index.html
   - HTTP Response Code: 200
3. Create another for 403 error

**B. S3 Website Hosting:**
```bash
aws s3 website s3://your-bucket \
    --index-document index.html \
    --error-document index.html
```

**C. Nginx Configuration (if using):**
```nginx
location / {
    try_files $uri $uri/ /index.html;
}
```

---

### 3. Environment Variables Not Working

**Symptoms:**
- API calls go to wrong URL
- Features not working as expected
- Console shows undefined values

**Solutions:**

**A. Rebuild with Correct Env:**
```bash
# Set env vars before build
export REACT_APP_API_BASE_URL=https://api.yourngodomain.com
npm run build
```

**B. Check Variable Names:**
- Must start with `REACT_APP_` (Create React App)
- Must start with `VITE_` (Vite)

**C. Restart Dev Server:**
```bash
# Stop server (Ctrl+C)
npm run dev
```

---

### 4. Authentication Token Not Persisting

**Symptoms:**
- User logged out on page refresh
- Token not sent with API calls
- 401 Unauthorized errors

**Solutions:**

**A. Check Token Storage:**
```javascript
// Should store token
localStorage.setItem('auth_token', token);

// Should retrieve token
const token = localStorage.getItem('auth_token');
```

**B. Check API Client:**
```javascript
// Should add token to headers
headers: {
    'Authorization': `Bearer ${token}`
}
```

**C. Check Token Expiry:**
- Tokens expire after configured time
- Implement token refresh logic
- Or redirect to login on 401

---

### 5. API Calls Failing (Network Error)

**Symptoms:**
- All API calls fail
- Network tab shows failed requests
- Console shows network errors

**Solutions:**

**A. Check API Base URL:**
```javascript
// Should be correct URL
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL;
console.log('API URL:', API_BASE_URL);
```

**B. Check Backend Running:**
```bash
curl http://localhost:8000/health
```

**C. Check Network Tab:**
- Request URL correct?
- Request method correct?
- Headers sent correctly?
- Response status code?

---

### 6. Build Fails

**Symptoms:**
- `npm run build` fails
- TypeScript errors
- Module not found errors

**Solutions:**

**A. Clear and Reinstall:**
```bash
rm -rf node_modules package-lock.json
npm install
npm run build
```

**B. Check Node Version:**
```bash
node --version
# Should match required version in package.json
```

**C. Fix TypeScript Errors:**
```bash
npm run type-check
# Fix reported errors
```

---

### 7. Slow Performance

**Symptoms:**
- Pages load slowly
- Large bundle size
- Poor Lighthouse scores

**Solutions:**

**A. Check Bundle Size:**
```bash
npm run build
# Check build output for large files
```

**B. Enable Code Splitting:**
```javascript
// Use React.lazy for route-based splitting
const Dashboard = React.lazy(() => import('./pages/Dashboard'));
```

**C. Optimize Images:**
- Use WebP format
- Compress images
- Use lazy loading

**D. Enable CloudFront Caching:**
- Check cache hit ratio
- Verify cache headers
- Invalidate cache if needed

---

### 8. Payment Integration Issues

**Symptoms:**
- Payment redirect fails
- Payment status not updating
- Webhook not received

**Solutions:**

**A. Check Payment Gateway Config:**
```env
PAYMENT_GATEWAY_API_KEY=your-key
PAYMENT_GATEWAY_SECRET=your-secret
```

**B. Test Payment Flow:**
```bash
# Create test donation
curl -X POST http://localhost:8000/api/donations/one-time \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ngo_id":"...","amount":100,...}'
```

**C. Check Webhook URL:**
- Must be publicly accessible
- Must use HTTPS in production
- Check webhook logs

---

## Debugging Tools

### Browser DevTools

**Console Tab:**
- Check for JavaScript errors
- Check for API errors
- Check console.log outputs

**Network Tab:**
- Check API requests/responses
- Check status codes
- Check request/response headers
- Check request/response bodies

**Application Tab:**
- Check localStorage
- Check sessionStorage
- Check cookies

### Backend Logs

```bash
# View backend logs
tail -f logs/app.log

# Or in production (ECS)
aws logs tail /ecs/ngo-donation --follow
```

### Frontend Logs

```bash
# Check build logs
npm run build 2>&1 | tee build.log

# Check dev server logs
npm run dev 2>&1 | tee dev.log
```

---

## Testing Commands

### Test Backend API
```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/auth/donor/login \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919876543210","password":"password123"}'

# Get NGOs
curl http://localhost:8000/search/ngos?text=education
```

### Test Frontend Build
```bash
cd ngo-frontend
npm run build
npx serve -s build
# Visit http://localhost:3000
```

### Test CORS
```bash
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8000/api/donations
```

---

## Getting Help

### Check Documentation
- `REACT_GITHUB_INTEGRATION.md` - Complete integration guide
- `FRONTEND_INTEGRATION_SUMMARY.md` - Quick summary
- `API_DOCUMENTATION.md` - API reference
- `AWS_DEPLOYMENT_GUIDE.md` - AWS deployment

### Check Logs
- Backend: `logs/app.log` or CloudWatch
- Frontend: Browser console
- Build: Terminal output

### Common Log Locations
- Backend: `/var/log/app.log` or CloudWatch `/ecs/ngo-donation`
- Nginx: `/var/log/nginx/error.log`
- CloudFront: CloudFront access logs in S3

---

## Quick Fixes

### Reset Everything
```bash
# Backend
cd backend
rm -rf __pycache__
python -m uvicorn src.main:app --reload

# Frontend
cd frontend
rm -rf node_modules build
npm install
npm run dev
```

### Clear All Caches
```bash
# Browser: Hard refresh (Ctrl+Shift+R)
# CloudFront
aws cloudfront create-invalidation \
    --distribution-id YOUR_ID \
    --paths "/*"
```

### Restart Services
```bash
# Backend
pkill -f uvicorn
python -m uvicorn src.main:app --reload

# Frontend
pkill -f "npm run dev"
npm run dev
```

---

## Contact

If issues persist:
1. Check all documentation files
2. Review error logs carefully
3. Test each component individually
4. Verify configuration files
5. Ask for help with specific error messages
