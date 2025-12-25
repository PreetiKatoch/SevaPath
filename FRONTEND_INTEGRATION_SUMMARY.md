# Frontend Integration - Quick Summary

## TL;DR - Best Approach for Your Setup

### Recommended: Separate Deployments with S3 + CloudFront

**Frontend:** React app on S3 + CloudFront (CDN)  
**Backend:** FastAPI on ECS/Fargate (already set up)

**Why this approach:**
- ✅ Best performance (CDN for frontend)
- ✅ Independent scaling
- ✅ You already have backend on ECS
- ✅ Cost-effective ($110-325/month total)
- ✅ Production-ready
- ✅ Easy CI/CD setup

---

## What You Need from Your Developer

1. **GitHub Repository URL** for the React frontend
2. **Build instructions** (usually `npm run build`)
3. **Environment variables** they're using (e.g., `REACT_APP_API_BASE_URL`)
4. **API client implementation** (how they call your backend)

---

## What You Need to Do

### 1. Update Backend CORS (5 minutes)

**File: `src/main.py`**

Add frontend domain to allowed origins:

```python
# Update .env file
ALLOWED_ORIGINS=http://localhost:3000,https://yourfrontend.com,https://d1234567890.cloudfront.net
```

### 2. Set Up Frontend Deployment (30 minutes)

```bash
# Clone frontend repo
git clone https://github.com/your-org/ngo-frontend.git
cd ngo-frontend

# Install dependencies
npm install

# Create production build
npm run build

# Create S3 bucket
aws s3 mb s3://ngo-frontend-prod

# Upload build files
aws s3 sync build/ s3://ngo-frontend-prod --delete

# Create CloudFront distribution (via AWS Console)
# - Origin: S3 bucket
# - SSL certificate: Request from ACM
# - Error pages: 404 → /index.html
```

### 3. Configure Environment Variables

**Frontend `.env.production`:**
```env
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

**Backend `.env`:**
```env
ALLOWED_ORIGINS=https://yourfrontend.com,https://www.yourfrontend.com
```

### 4. Test Integration (15 minutes)

**Local testing:**
```bash
# Terminal 1: Backend
python -m uvicorn src.main:app --reload

# Terminal 2: Frontend
cd ngo-frontend
npm run dev
```

Visit http://localhost:3000 and test:
- Login
- Search NGOs
- Create donation
- View receipts

---

## Deployment Options Comparison

| Option | Frontend | Backend | Cost/Month | Complexity | Best For |
|--------|----------|---------|------------|------------|----------|
| **S3 + CloudFront + ECS** ⭐ | S3 + CloudFront | ECS | $110-325 | Medium | Production |
| **Vercel + ECS** | Vercel | ECS | $100-320 | Low | Quick setup |
| **Both on ECS** | ECS | ECS | $145-370 | High | Full AWS |
| **Backend serves frontend** | FastAPI static | FastAPI | $100-300 | Low | MVP/Internal |

---

## Architecture Diagram

### Recommended Setup

```
┌─────────────────────────────────────────┐
│  User Browser                            │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  CloudFront CDN                          │
│  - Caches static files                   │
│  - SSL/TLS termination                   │
│  - Global edge locations                 │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  S3 Bucket (React Build)                 │
│  - index.html                            │
│  - static/js/*.js                        │
│  - static/css/*.css                      │
└─────────────────────────────────────────┘

              ↓ API Calls (HTTPS)

┌─────────────────────────────────────────┐
│  Application Load Balancer               │
│  - SSL/TLS termination                   │
│  - Health checks                         │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  ECS/Fargate (FastAPI Backend)          │
│  - Your existing setup                   │
│  - Port 8000                             │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  RDS PostgreSQL + ElastiCache Redis     │
└─────────────────────────────────────────┘
```

---

## CI/CD Pipeline

### Automated Deployment on Git Push

**Frontend (GitHub Actions):**
```yaml
# On push to main branch:
1. npm install
2. npm run build
3. Upload to S3
4. Invalidate CloudFront cache
```

**Backend (CodePipeline):**
```yaml
# On push to main branch:
1. Build Docker image
2. Push to ECR
3. Deploy to ECS
4. Run health checks
```

---

## Step-by-Step Integration Checklist

### Phase 1: Local Development (1 hour)

- [ ] Clone frontend repository
- [ ] Install dependencies (`npm install`)
- [ ] Create `.env` file with `REACT_APP_API_BASE_URL=http://localhost:8000`
- [ ] Update backend CORS to allow `http://localhost:3000`
- [ ] Run both servers
- [ ] Test login, search, donation flows
- [ ] Fix any API integration issues

### Phase 2: Production Setup (2 hours)

- [ ] Create S3 bucket for frontend
- [ ] Configure S3 for static website hosting
- [ ] Create CloudFront distribution
- [ ] Request SSL certificate from ACM
- [ ] Build React app (`npm run build`)
- [ ] Upload to S3
- [ ] Update backend CORS with CloudFront domain
- [ ] Configure custom domain (Route 53)

### Phase 3: CI/CD Setup (1 hour)

- [ ] Create GitHub Actions workflow for frontend
- [ ] Configure AWS credentials in GitHub Secrets
- [ ] Test automated deployment
- [ ] Set up monitoring (CloudWatch)

### Phase 4: Testing (1 hour)

- [ ] Test all user flows in production
- [ ] Check CORS configuration
- [ ] Verify SSL certificates
- [ ] Test payment integration
- [ ] Check error handling

**Total Time: 4-5 hours**

---

## Common Issues & Solutions

### Issue 1: CORS Errors

**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Solution:**
```python
# In src/main.py, ensure frontend domain is in ALLOWED_ORIGINS
ALLOWED_ORIGINS=https://yourfrontend.com,https://d1234567890.cloudfront.net
```

### Issue 2: 404 on React Routes

**Error:** Refreshing page shows 404

**Solution:**
Configure CloudFront error pages:
- 404 → /index.html (200 status)
- 403 → /index.html (200 status)

### Issue 3: Environment Variables Not Working

**Error:** API calls go to wrong URL

**Solution:**
```bash
# Rebuild with correct env vars
REACT_APP_API_BASE_URL=https://api.yourngodomain.com npm run build
```

### Issue 4: Authentication Token Issues

**Error:** Token not persisted across page refreshes

**Solution:**
Ensure frontend stores token in localStorage:
```javascript
localStorage.setItem('auth_token', token);
```

---

## Cost Breakdown

### Development Environment
- **Frontend:** Free (localhost)
- **Backend:** Free (localhost)
- **Database:** Free (local PostgreSQL)
- **Total: $0/month**

### Production Environment (Recommended Setup)

**Frontend:**
- S3 Storage: $1-2/month
- CloudFront: $5-20/month
- Route 53: $0.50/month
- **Subtotal: $6.50-22.50/month**

**Backend (Your Existing Setup):**
- ECS Fargate: $25-100/month
- RDS PostgreSQL: $15-30/month
- ElastiCache Redis: $12-25/month
- Application Load Balancer: $20/month
- Data Transfer: $5-20/month
- **Subtotal: $77-195/month**

**Total: $83.50-217.50/month**

---

## Quick Commands Reference

### Local Development

```bash
# Start backend
python -m uvicorn src.main:app --reload

# Start frontend (in separate terminal)
cd ngo-frontend
npm run dev
```

### Production Deployment

```bash
# Build frontend
cd ngo-frontend
npm run build

# Deploy to S3
aws s3 sync build/ s3://ngo-frontend-prod --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation \
    --distribution-id YOUR_DISTRIBUTION_ID \
    --paths "/*"

# Deploy backend (your existing scripts)
cd ../backend
./scripts/build-and-push.sh
./scripts/deploy.sh
```

---

## Documentation References

- **Complete Integration Guide:** `REACT_GITHUB_INTEGRATION.md`
- **React Integration Details:** `REACT_INTEGRATION_GUIDE.md`
- **React Quick Start:** `REACT_QUICK_START.md`
- **API Documentation:** `API_DOCUMENTATION.md`
- **AWS Deployment:** `AWS_DEPLOYMENT_GUIDE.md`
- **AWS Quick Start:** `AWS_QUICK_START.md`

---

## Next Steps

1. **Get frontend repo URL** from your developer
2. **Test locally** (both servers running)
3. **Choose deployment option** (recommend S3 + CloudFront)
4. **Deploy frontend** to AWS
5. **Update CORS** configuration
6. **Set up CI/CD** for automated deployments
7. **Test in production**

**Need help?** All detailed instructions are in `REACT_GITHUB_INTEGRATION.md`
