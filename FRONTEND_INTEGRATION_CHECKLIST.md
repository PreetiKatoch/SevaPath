# Frontend Integration Checklist

Use this checklist to integrate your React frontend with the FastAPI backend.

---

## Phase 1: Preparation & Planning (30 minutes)

### 1.1 Get Information from Frontend Developer

- [ ] Get GitHub repository URL
- [ ] Get branch name (usually `main` or `master`)
- [ ] Confirm build command (usually `npm run build`)
- [ ] Confirm build output directory (`build` or `dist`)
- [ ] Get list of environment variables needed
- [ ] Confirm Node.js version required
- [ ] Get API endpoint list they're using
- [ ] Confirm authentication method (JWT tokens)

### 1.2 Review Frontend Code

- [ ] Clone repository: `git clone <repo-url>`
- [ ] Check `package.json` for dependencies
- [ ] Review `.env.example` or `.env.template`
- [ ] Check API client implementation (usually in `src/services/api.ts` or `src/api/`)
- [ ] Verify API base URL configuration
- [ ] Check authentication token storage (localStorage/sessionStorage)

### 1.3 Choose Deployment Strategy

Select one option:

- [ ] **Option A:** S3 + CloudFront (Frontend) + ECS (Backend) ⭐ RECOMMENDED
- [ ] **Option B:** Vercel (Frontend) + ECS (Backend)
- [ ] **Option C:** Both on ECS (Separate Services)
- [ ] **Option D:** Backend Serves Frontend (Single Deployment)

**Selected Option:** _______________

---

## Phase 2: Local Development Setup (1 hour)

### 2.1 Clone and Setup Frontend

```bash
# Clone repository
git clone <frontend-repo-url>
cd ngo-frontend

# Install dependencies
npm install

# Check for errors
npm audit
```

- [ ] Repository cloned successfully
- [ ] Dependencies installed without errors
- [ ] No critical security vulnerabilities

### 2.2 Configure Frontend Environment

Create `.env` file:

```env
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_ENV=development
```

- [ ] `.env` file created
- [ ] API base URL points to local backend
- [ ] All required environment variables added

### 2.3 Update Backend CORS

**File: `src/main.py`**

Verify CORS middleware is configured:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Or update `.env`:

```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:8000
```

- [ ] CORS middleware configured
- [ ] Local frontend origins added
- [ ] `allow_credentials=True` set

### 2.4 Test Local Integration

**Terminal 1 - Backend:**
```bash
python -m uvicorn src.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd ngo-frontend
npm run dev
```

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:3000 (or 5173)
- [ ] No CORS errors in browser console
- [ ] API calls reaching backend successfully

### 2.5 Test Core Functionality

- [ ] **Login Flow:**
  - [ ] Login page loads
  - [ ] Can submit login form
  - [ ] Token stored in localStorage
  - [ ] Redirects to dashboard after login

- [ ] **NGO Search:**
  - [ ] Search page loads
  - [ ] Can search for NGOs
  - [ ] Results display correctly
  - [ ] Can click on NGO for details

- [ ] **Donation Flow:**
  - [ ] Can navigate to donation page
  - [ ] Form fields work correctly
  - [ ] Can submit donation
  - [ ] Payment initiation works

- [ ] **Dashboard:**
  - [ ] Dashboard loads with user data
  - [ ] Donation history displays
  - [ ] Receipts are accessible

### 2.6 Fix Any Issues

Common issues to check:

- [ ] API endpoint paths match backend routes
- [ ] Request/response data formats match
- [ ] Authentication headers sent correctly
- [ ] Error handling works properly
- [ ] Loading states display correctly

---

## Phase 3: Production Setup (2-3 hours)

### 3.1 Backend Production Configuration

**Update `.env` for production:**

```env
# CORS - Add production frontend domain
ALLOWED_ORIGINS=https://yourfrontend.com,https://www.yourfrontend.com,https://d1234567890.cloudfront.net

# Ensure production settings
DEBUG=False
SECRET_KEY=<strong-production-key>
ENCRYPTION_KEY=<production-encryption-key>
```

- [ ] Production CORS origins added
- [ ] DEBUG set to False
- [ ] Strong SECRET_KEY configured
- [ ] ENCRYPTION_KEY secured

### 3.2 Frontend Production Build

**Create `.env.production`:**

```env
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
REACT_APP_ENV=production
```

**Test build locally:**

```bash
cd ngo-frontend
npm run build
```

- [ ] `.env.production` created
- [ ] API URL points to production backend
- [ ] Build completes without errors
- [ ] Build output directory created (`build` or `dist`)

### 3.3 AWS S3 Setup (If using S3 + CloudFront)

**Create S3 bucket:**

```bash
aws s3 mb s3://ngo-frontend-prod --region us-east-1
```

**Configure for static website hosting:**

```bash
aws s3 website s3://ngo-frontend-prod \
    --index-document index.html \
    --error-document index.html
```

**Set bucket policy:**

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::ngo-frontend-prod/*"
        }
    ]
}
```

- [ ] S3 bucket created
- [ ] Static website hosting enabled
- [ ] Bucket policy configured for public read
- [ ] Bucket name noted: _______________

### 3.4 CloudFront Distribution Setup

**Via AWS Console:**

1. Go to CloudFront → Create Distribution
2. **Origin Settings:**
   - Origin Domain: `ngo-frontend-prod.s3.amazonaws.com`
   - Origin Path: (leave empty)
   - Name: `S3-ngo-frontend`

3. **Default Cache Behavior:**
   - Viewer Protocol Policy: Redirect HTTP to HTTPS
   - Allowed HTTP Methods: GET, HEAD, OPTIONS
   - Cache Policy: CachingOptimized

4. **Distribution Settings:**
   - Price Class: Use All Edge Locations (or choose based on budget)
   - Alternate Domain Names (CNAMEs): `yourfrontend.com`, `www.yourfrontend.com`
   - SSL Certificate: Request from ACM or use default

5. **Error Pages:**
   - 404 → /index.html (200 status)
   - 403 → /index.html (200 status)

- [ ] CloudFront distribution created
- [ ] Origin configured correctly
- [ ] HTTPS redirect enabled
- [ ] Error pages configured for React Router
- [ ] Distribution ID noted: _______________
- [ ] CloudFront domain noted: _______________

### 3.5 SSL Certificate (ACM)

**Request certificate:**

```bash
aws acm request-certificate \
    --domain-name yourfrontend.com \
    --subject-alternative-names www.yourfrontend.com \
    --validation-method DNS \
    --region us-east-1
```

- [ ] Certificate requested
- [ ] DNS validation records added to Route 53
- [ ] Certificate validated and issued
- [ ] Certificate ARN noted: _______________

### 3.6 Route 53 DNS Configuration

**Create A records:**

1. Go to Route 53 → Hosted Zones → Your domain
2. Create Record:
   - Name: (empty for root domain)
   - Type: A
   - Alias: Yes
   - Alias Target: CloudFront distribution
3. Create Record:
   - Name: www
   - Type: A
   - Alias: Yes
   - Alias Target: CloudFront distribution

- [ ] Root domain A record created
- [ ] www subdomain A record created
- [ ] DNS propagation verified (may take 5-10 minutes)

### 3.7 Deploy Frontend

**Using deployment script:**

```bash
chmod +x scripts/deploy-frontend.sh
./scripts/deploy-frontend.sh
```

**Or manually:**

```bash
cd ngo-frontend
npm run build
aws s3 sync build/ s3://ngo-frontend-prod --delete
aws cloudfront create-invalidation \
    --distribution-id YOUR_DISTRIBUTION_ID \
    --paths "/*"
```

- [ ] Build created successfully
- [ ] Files uploaded to S3
- [ ] CloudFront cache invalidated
- [ ] Deployment completed without errors

### 3.8 Update Backend CORS

**Add CloudFront domain to CORS:**

```env
ALLOWED_ORIGINS=https://yourfrontend.com,https://www.yourfrontend.com,https://d1234567890.cloudfront.net
```

**Redeploy backend:**

```bash
./scripts/deploy.sh
```

- [ ] CORS updated with production domains
- [ ] Backend redeployed
- [ ] Backend health check passing

---

## Phase 4: CI/CD Setup (1-2 hours)

### 4.1 GitHub Actions for Frontend

**Create `.github/workflows/deploy-frontend.yml`:**

```yaml
name: Deploy Frontend

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Node
        uses: actions/setup-node@v2
        with:
          node-version: '18'
      
      - name: Install and Build
        run: |
          npm ci
          npm run build
        env:
          REACT_APP_API_BASE_URL: ${{ secrets.API_BASE_URL }}
      
      - name: Deploy to S3
        uses: jakejarvis/s3-sync-action@master
        with:
          args: --delete
        env:
          AWS_S3_BUCKET: ${{ secrets.AWS_S3_BUCKET }}
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          SOURCE_DIR: 'build'
      
      - name: Invalidate CloudFront
        run: |
          aws cloudfront create-invalidation \
            --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
            --paths "/*"
```

- [ ] Workflow file created
- [ ] GitHub Secrets configured:
  - [ ] `API_BASE_URL`
  - [ ] `AWS_S3_BUCKET`
  - [ ] `AWS_ACCESS_KEY_ID`
  - [ ] `AWS_SECRET_ACCESS_KEY`
  - [ ] `CLOUDFRONT_DISTRIBUTION_ID`
- [ ] Workflow tested with a commit
- [ ] Deployment successful

### 4.2 Backend CI/CD (Already Set Up)

Verify existing backend pipeline:

- [ ] CodePipeline configured
- [ ] Triggers on git push
- [ ] Builds Docker image
- [ ] Deploys to ECS
- [ ] Health checks passing

---

## Phase 5: Testing & Validation (1 hour)

### 5.1 Production Smoke Tests

**Test from production URL:**

- [ ] **Homepage:**
  - [ ] Loads without errors
  - [ ] All assets load (CSS, JS, images)
  - [ ] No console errors

- [ ] **Login:**
  - [ ] Login page accessible
  - [ ] Can submit credentials
  - [ ] Successful login redirects correctly
  - [ ] Token stored properly

- [ ] **NGO Search:**
  - [ ] Search functionality works
  - [ ] Results display correctly
  - [ ] Pagination works
  - [ ] Filters work

- [ ] **Donation Flow:**
  - [ ] Can create one-time donation
  - [ ] Can create scheduled donation
  - [ ] Can create recurring donation
  - [ ] Payment initiation works

- [ ] **Dashboard:**
  - [ ] User profile displays
  - [ ] Donation history loads
  - [ ] Receipts accessible
  - [ ] Can download receipts

- [ ] **Recurring Donations:**
  - [ ] List displays correctly
  - [ ] Can edit recurring donation
  - [ ] Can pause recurring donation
  - [ ] Can cancel recurring donation

### 5.2 Cross-Browser Testing

Test on:

- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Chrome (Android)
- [ ] Mobile Safari (iOS)

### 5.3 Performance Testing

- [ ] Lighthouse score > 90
- [ ] Page load time < 3 seconds
- [ ] Time to Interactive < 5 seconds
- [ ] No memory leaks
- [ ] API response times acceptable

### 5.4 Security Testing

- [ ] HTTPS enforced
- [ ] SSL certificate valid
- [ ] No mixed content warnings
- [ ] CORS configured correctly
- [ ] Authentication tokens secure
- [ ] No sensitive data in localStorage
- [ ] XSS protection enabled
- [ ] CSRF protection enabled

### 5.5 Error Handling

- [ ] 404 pages handled correctly
- [ ] API errors display user-friendly messages
- [ ] Network errors handled gracefully
- [ ] Loading states display correctly
- [ ] Empty states display correctly

---

## Phase 6: Monitoring & Maintenance

### 6.1 Set Up Monitoring

**CloudWatch:**

- [ ] Frontend access logs enabled
- [ ] Backend API logs monitored
- [ ] Error rate alerts configured
- [ ] Performance metrics tracked

**Frontend Monitoring:**

- [ ] Sentry or similar error tracking configured
- [ ] Google Analytics or similar analytics configured
- [ ] User session recording (optional)

### 6.2 Documentation

- [ ] Update README with deployment instructions
- [ ] Document environment variables
- [ ] Document API endpoints used
- [ ] Create runbook for common issues
- [ ] Document rollback procedure

### 6.3 Backup & Recovery

- [ ] S3 versioning enabled
- [ ] CloudFront distribution backed up
- [ ] Route 53 records documented
- [ ] Rollback procedure tested

---

## Phase 7: Handoff & Training

### 7.1 Team Training

- [ ] Demo production application
- [ ] Explain deployment process
- [ ] Show monitoring dashboards
- [ ] Review troubleshooting procedures

### 7.2 Documentation Handoff

Provide team with:

- [ ] `FRONTEND_INTEGRATION_SUMMARY.md`
- [ ] `REACT_GITHUB_INTEGRATION.md`
- [ ] `AWS_DEPLOYMENT_GUIDE.md`
- [ ] API documentation
- [ ] Deployment scripts
- [ ] Troubleshooting guide

---

## Troubleshooting Checklist

### Issue: CORS Errors

- [ ] Check backend CORS configuration
- [ ] Verify frontend domain in ALLOWED_ORIGINS
- [ ] Check browser console for specific error
- [ ] Verify OPTIONS preflight requests succeed
- [ ] Check for trailing slashes in URLs

### Issue: 404 on Page Refresh

- [ ] Verify CloudFront error pages configured
- [ ] Check S3 website hosting settings
- [ ] Verify React Router configuration
- [ ] Check nginx configuration (if applicable)

### Issue: API Calls Failing

- [ ] Verify API base URL in frontend
- [ ] Check backend is running and healthy
- [ ] Verify authentication token is sent
- [ ] Check API endpoint paths match
- [ ] Review backend logs for errors

### Issue: Slow Performance

- [ ] Check CloudFront cache hit ratio
- [ ] Verify assets are compressed
- [ ] Check bundle size (should be < 1MB)
- [ ] Enable code splitting
- [ ] Optimize images

### Issue: Build Failures

- [ ] Check Node.js version matches
- [ ] Verify all dependencies installed
- [ ] Check for TypeScript errors
- [ ] Review build logs for specific errors
- [ ] Clear node_modules and reinstall

---

## Success Criteria

Integration is complete when:

- [ ] Frontend deployed to production
- [ ] Backend deployed to production
- [ ] All core features working
- [ ] No critical bugs
- [ ] Performance acceptable
- [ ] Security measures in place
- [ ] Monitoring configured
- [ ] Documentation complete
- [ ] Team trained
- [ ] CI/CD pipeline working

---

## Estimated Timeline

- **Phase 1 (Preparation):** 30 minutes
- **Phase 2 (Local Setup):** 1 hour
- **Phase 3 (Production Setup):** 2-3 hours
- **Phase 4 (CI/CD):** 1-2 hours
- **Phase 5 (Testing):** 1 hour
- **Phase 6 (Monitoring):** 30 minutes
- **Phase 7 (Handoff):** 30 minutes

**Total: 6-9 hours**

---

## Cost Summary

### Development
- **Total: $0/month** (local development)

### Production (S3 + CloudFront + ECS)
- Frontend: $10-25/month
- Backend: $100-300/month
- **Total: $110-325/month**

---

## Support Resources

- **Integration Guide:** `REACT_GITHUB_INTEGRATION.md`
- **Quick Summary:** `FRONTEND_INTEGRATION_SUMMARY.md`
- **API Docs:** `API_DOCUMENTATION.md`
- **AWS Guide:** `AWS_DEPLOYMENT_GUIDE.md`
- **Deployment Script:** `scripts/deploy-frontend.sh`

---

## Notes

- Keep this checklist updated as you progress
- Mark items complete as you finish them
- Document any deviations from the plan
- Note any issues encountered and solutions
- Share learnings with the team

**Started:** _______________  
**Completed:** _______________  
**Deployed By:** _______________
