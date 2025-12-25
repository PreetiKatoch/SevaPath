# React Frontend Integration from GitHub - Complete Guide

## Overview

This guide explains how to integrate a React frontend application (from GitHub) with your FastAPI backend. We'll cover multiple deployment strategies and best practices for a production-ready setup.

---

## Table of Contents

1. [Integration Architecture Options](#integration-architecture-options)
2. [Development Setup](#development-setup)
3. [Production Deployment Options](#production-deployment-options)
4. [AWS Deployment Strategies](#aws-deployment-strategies)
5. [Configuration & Environment Variables](#configuration--environment-variables)
6. [CORS Setup](#cors-setup)
7. [CI/CD Pipeline](#cicd-pipeline)
8. [Testing Integration](#testing-integration)

---

## 1. Integration Architecture Options

### Option A: Separate Deployments (Recommended for Production)

**Architecture:**
```
┌─────────────────────────────────────────┐
│  React Frontend (Port 3000/5173)        │
│  - Hosted on: S3 + CloudFront           │
│  - Or: Vercel/Netlify                   │
│  - Or: Separate ECS Service             │
└─────────────────────────────────────────┘
              ↓ API Calls (HTTPS)
┌─────────────────────────────────────────┐
│  FastAPI Backend (Port 8000)            │
│  - Hosted on: ECS/Fargate               │
│  - Database: RDS PostgreSQL             │
│  - Cache: ElastiCache Redis             │
└─────────────────────────────────────────┘
```

**Pros:**
- Independent scaling
- Separate CI/CD pipelines
- Better performance (CDN for frontend)
- Technology flexibility
- Easier to maintain

**Cons:**
- CORS configuration required
- Two separate deployments
- More complex initial setup

---

### Option B: Backend Serves Frontend (Simpler for Small Projects)

**Architecture:**
```
┌─────────────────────────────────────────┐
│  FastAPI Backend (Port 8000)            │
│  ├── /api/* → API endpoints             │
│  └── /* → React static files            │
│                                          │
│  React build files in src/static/       │
└─────────────────────────────────────────┘
```

**Pros:**
- Single deployment
- No CORS issues
- Simpler setup
- Single domain

**Cons:**
- Backend serves static files (not optimal)
- Coupled deployments
- No CDN benefits
- Harder to scale independently

---

### Option C: Reverse Proxy (Nginx/ALB)

**Architecture:**
```
┌─────────────────────────────────────────┐
│  Application Load Balancer / Nginx      │
│  ├── /api/* → Backend (Port 8000)       │
│  └── /* → Frontend (Port 3000)          │
└─────────────────────────────────────────┘
```

**Pros:**
- Single entry point
- No CORS issues
- Independent services
- Good for microservices

**Cons:**
- Additional infrastructure
- More complex configuration

---

## 2. Development Setup

### Step 1: Clone Frontend Repository

```bash
# Clone your developer's React repository
git clone https://github.com/your-org/ngo-frontend.git
cd ngo-frontend

# Install dependencies
npm install
```

### Step 2: Configure Environment Variables

Create `.env` file in React project:

```env
# Development
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_ENV=development

# Production (will be different)
# REACT_APP_API_BASE_URL=https://api.yourngodomain.com
# REACT_APP_ENV=production
```

### Step 3: Update API Client

Ensure the React app uses the correct API base URL:

**File: `src/services/api.ts` or `src/config/api.js`**

```typescript
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
```

### Step 4: Configure Backend CORS

Update your FastAPI backend to allow frontend origin:

**File: `src/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI()

# CORS Configuration
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Update `.env` file:**

```env
# Add React dev server to allowed origins
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:8000
```

### Step 5: Run Both Servers

**Terminal 1 - Backend:**
```bash
cd /path/to/backend
python -m uvicorn src.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd /path/to/frontend
npm run dev
# Or for Create React App:
npm start
```

**Access:**
- Frontend: http://localhost:3000 (or 5173 for Vite)
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## 3. Production Deployment Options

### Option 1: AWS S3 + CloudFront (Frontend) + ECS (Backend) ⭐ RECOMMENDED

**Best for:** Production applications with high traffic

**Frontend Deployment:**

1. **Build React App:**
```bash
cd ngo-frontend
npm run build
# Creates 'build' or 'dist' folder
```

2. **Create S3 Bucket:**
```bash
aws s3 mb s3://ngo-frontend-prod
aws s3 website s3://ngo-frontend-prod --index-document index.html --error-document index.html
```

3. **Upload Build Files:**
```bash
aws s3 sync build/ s3://ngo-frontend-prod --delete
# Or for Vite:
aws s3 sync dist/ s3://ngo-frontend-prod --delete
```

4. **Create CloudFront Distribution:**
```bash
# Via AWS Console:
# - Origin: S3 bucket
# - Default root object: index.html
# - Error pages: 404 → /index.html (for React Router)
# - SSL Certificate: Request from ACM
```

5. **Update Environment Variables:**
```env
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

**Backend Deployment:**
- Use existing ECS/Fargate setup (see `AWS_DEPLOYMENT_GUIDE.md`)
- Update CORS to allow CloudFront domain

**Estimated Cost:**
- S3: $1-5/month
- CloudFront: $5-20/month
- Backend (ECS): $100-300/month
- **Total: $106-325/month**

---

### Option 2: Vercel (Frontend) + AWS ECS (Backend)

**Best for:** Quick deployment, automatic CI/CD

**Frontend Deployment:**

1. **Connect GitHub to Vercel:**
   - Go to https://vercel.com
   - Import GitHub repository
   - Configure build settings

2. **Configure Environment Variables in Vercel:**
```
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

3. **Deploy:**
   - Vercel auto-deploys on git push
   - Custom domain: Configure in Vercel dashboard

**Backend Deployment:**
- Use existing ECS setup
- Update CORS to allow Vercel domain

**Estimated Cost:**
- Vercel: Free (Hobby) or $20/month (Pro)
- Backend (ECS): $100-300/month
- **Total: $100-320/month**

---

### Option 3: Both on AWS ECS (Separate Services)

**Best for:** Full AWS ecosystem, unified management

**Architecture:**
```
Application Load Balancer
├── /api/* → Backend ECS Service (Port 8000)
└── /* → Frontend ECS Service (Port 80)
```

**Frontend Dockerfile:**
```dockerfile
# Build stage
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**nginx.conf:**
```nginx
server {
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

**Deploy:**
```bash
# Build and push frontend image
docker build -t ngo-frontend .
docker tag ngo-frontend:latest $ECR_REGISTRY/ngo-frontend:latest
docker push $ECR_REGISTRY/ngo-frontend:latest

# Create ECS service for frontend
aws ecs create-service \
    --cluster ngo-donation-cluster \
    --service-name ngo-frontend-service \
    --task-definition ngo-frontend-task \
    --desired-count 2 \
    --launch-type FARGATE
```

**Estimated Cost:**
- Frontend ECS: $25-50/month
- Backend ECS: $100-300/month
- ALB: $20/month
- **Total: $145-370/month**

---

### Option 4: Backend Serves Frontend (Single Deployment)

**Best for:** Small projects, MVP, internal tools

**Setup:**

1. **Build React App:**
```bash
cd ngo-frontend
npm run build
```

2. **Copy Build to Backend:**
```bash
# Copy React build files to FastAPI static directory
cp -r build/* /path/to/backend/src/static/react/
```

3. **Update FastAPI to Serve React:**

**File: `src/main.py`**

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="src/static"), name="static")

# Serve React app
@app.get("/{full_path:path}")
async def serve_react_app(full_path: str):
    # API routes should be handled before this
    if full_path.startswith("api/"):
        return {"error": "Not found"}
    
    # Serve React index.html for all other routes
    react_index = "src/static/react/index.html"
    if os.path.exists(react_index):
        return FileResponse(react_index)
    
    return {"error": "Frontend not found"}
```

4. **Update React Build Script:**

**Add to `package.json`:**
```json
{
  "scripts": {
    "build": "react-scripts build",
    "deploy": "npm run build && cp -r build/* ../backend/src/static/react/"
  }
}
```

**Pros:**
- Single deployment
- No CORS issues
- Simple setup

**Cons:**
- Coupled deployments
- Backend serves static files
- No CDN benefits

---

## 4. AWS Deployment Strategies

### Strategy 1: Separate Repositories, Separate Pipelines (RECOMMENDED)

**Repository Structure:**
```
ngo-backend/          (Your current repo)
├── src/
├── alembic/
├── scripts/
└── ...

ngo-frontend/         (Developer's repo)
├── src/
├── public/
└── package.json
```

**CI/CD Setup:**

**Backend Pipeline (CodePipeline):**
```yaml
# buildspec.yml (backend)
version: 0.2
phases:
  pre_build:
    commands:
      - aws ecr get-login-password | docker login --username AWS --password-stdin $ECR_REGISTRY
  build:
    commands:
      - docker build -t ngo-backend .
      - docker tag ngo-backend:latest $ECR_REGISTRY/ngo-backend:latest
  post_build:
    commands:
      - docker push $ECR_REGISTRY/ngo-backend:latest
      - printf '[{"name":"ngo-backend","imageUri":"%s"}]' $ECR_REGISTRY/ngo-backend:latest > imagedefinitions.json
artifacts:
  files: imagedefinitions.json
```

**Frontend Pipeline (CodePipeline or GitHub Actions):**
```yaml
# buildspec.yml (frontend)
version: 0.2
phases:
  pre_build:
    commands:
      - npm ci
  build:
    commands:
      - npm run build
  post_build:
    commands:
      - aws s3 sync build/ s3://ngo-frontend-prod --delete
      - aws cloudfront create-invalidation --distribution-id $CLOUDFRONT_ID --paths "/*"
```

**Or GitHub Actions:**
```yaml
# .github/workflows/deploy.yml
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
      
      - name: Install dependencies
        run: npm ci
      
      - name: Build
        run: npm run build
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
        uses: chetan/invalidate-cloudfront-action@v2
        env:
          DISTRIBUTION: ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }}
          PATHS: '/*'
          AWS_REGION: 'us-east-1'
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
```

---

### Strategy 2: Monorepo (Single Repository)

**Repository Structure:**
```
ngo-donation-platform/
├── backend/
│   ├── src/
│   ├── alembic/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
└── docker-compose.yml
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    environment:
      - REACT_APP_API_BASE_URL=http://localhost:8000
    depends_on:
      - backend

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=ngo_donation_platform
      - POSTGRES_USER=ngo_user
      - POSTGRES_PASSWORD=ngo123#
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

**Run locally:**
```bash
docker-compose up
```

---

## 5. Configuration & Environment Variables

### Backend Environment Variables

**File: `backend/.env.production`**
```env
# Database
DATABASE_URL=postgresql://user:pass@rds-endpoint:5432/dbname

# Redis
REDIS_URL=redis://elasticache-endpoint:6379/0

# Security
SECRET_KEY=your-production-secret-key
ENCRYPTION_KEY=your-production-encryption-key

# CORS - Add frontend domains
ALLOWED_ORIGINS=https://yourfrontend.com,https://www.yourfrontend.com

# Application
DEBUG=False
APP_NAME=NGO Donation Platform
```

### Frontend Environment Variables

**File: `frontend/.env.production`**
```env
# API Configuration
REACT_APP_API_BASE_URL=https://api.yourngodomain.com

# Environment
REACT_APP_ENV=production

# Optional: Analytics, monitoring
REACT_APP_GOOGLE_ANALYTICS_ID=UA-XXXXXXXXX-X
REACT_APP_SENTRY_DSN=https://xxx@sentry.io/xxx
```

### Managing Secrets

**AWS Secrets Manager:**
```bash
# Store backend secrets
aws secretsmanager create-secret \
    --name ngo-donation/backend \
    --secret-string '{
        "DATABASE_URL":"postgresql://...",
        "SECRET_KEY":"...",
        "ENCRYPTION_KEY":"..."
    }'

# Store frontend config
aws secretsmanager create-secret \
    --name ngo-donation/frontend \
    --secret-string '{
        "REACT_APP_API_BASE_URL":"https://api.yourngodomain.com"
    }'
```

---

## 6. CORS Setup

### Backend CORS Configuration

**File: `src/main.py`**

```python
from fastapi.middleware.cors import CORSMiddleware
import os

# Get allowed origins from environment
allowed_origins_str = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",") if origin.strip()]

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Frontend domains
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],  # For file downloads
)
```

**Environment-specific CORS:**

**Development:**
```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000
```

**Production:**
```env
ALLOWED_ORIGINS=https://yourfrontend.com,https://www.yourfrontend.com,https://d1234567890.cloudfront.net
```

### Testing CORS

```bash
# Test CORS from frontend domain
curl -H "Origin: https://yourfrontend.com" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     https://api.yourngodomain.com/api/donations

# Should return:
# Access-Control-Allow-Origin: https://yourfrontend.com
# Access-Control-Allow-Methods: GET, POST, PUT, DELETE, PATCH, OPTIONS
# Access-Control-Allow-Headers: *
```

---

## 7. CI/CD Pipeline

### Complete GitHub Actions Workflow

**File: `.github/workflows/deploy-full-stack.yml`**

```yaml
name: Deploy Full Stack

on:
  push:
    branches: [main]

jobs:
  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v1
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
      
      - name: Build and push backend
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: ngo-backend
          IMAGE_TAG: ${{ github.sha }}
        run: |
          cd backend
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
          docker tag $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG $ECR_REGISTRY/$ECR_REPOSITORY:latest
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:latest
      
      - name: Deploy to ECS
        run: |
          aws ecs update-service \
            --cluster ngo-donation-cluster \
            --service ngo-backend-service \
            --force-new-deployment

  deploy-frontend:
    runs-on: ubuntu-latest
    needs: deploy-backend  # Wait for backend to deploy first
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Node
        uses: actions/setup-node@v2
        with:
          node-version: '18'
      
      - name: Install and build
        run: |
          cd frontend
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
          SOURCE_DIR: 'frontend/build'
      
      - name: Invalidate CloudFront
        run: |
          aws cloudfront create-invalidation \
            --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
            --paths "/*"
```

---

## 8. Testing Integration

### Local Integration Testing

**Test Script: `test-integration.sh`**

```bash
#!/bin/bash

echo "Testing Backend..."
curl http://localhost:8000/health
echo ""

echo "Testing Frontend..."
curl http://localhost:3000
echo ""

echo "Testing API from Frontend..."
curl -H "Origin: http://localhost:3000" \
     http://localhost:8000/api/donations
echo ""

echo "Testing CORS..."
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS \
     http://localhost:8000/api/donations
echo ""
```

### End-to-End Testing

**Using Cypress:**

```bash
cd frontend
npm install --save-dev cypress
```

**File: `frontend/cypress/e2e/donation-flow.cy.js`**

```javascript
describe('Donation Flow', () => {
  it('should complete a donation', () => {
    // Login
    cy.visit('/login');
    cy.get('input[name="phone"]').type('+919876543210');
    cy.get('input[name="password"]').type('password123');
    cy.get('button[type="submit"]').click();
    
    // Search NGO
    cy.visit('/search');
    cy.get('input[name="search"]').type('education');
    cy.get('.ngo-card').first().click();
    
    // Create donation
    cy.get('button').contains('Donate').click();
    cy.get('input[name="amount"]').type('1000');
    cy.get('select[name="payment_method"]').select('UPI_VPA');
    cy.get('button[type="submit"]').click();
    
    // Verify success
    cy.url().should('include', '/payment');
  });
});
```

---

## Quick Start Commands

### Development

```bash
# Terminal 1: Backend
cd backend
python -m uvicorn src.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

### Production Build

```bash
# Build frontend
cd frontend
npm run build

# Deploy frontend to S3
aws s3 sync build/ s3://ngo-frontend-prod --delete

# Deploy backend to ECS
cd ../backend
./scripts/build-and-push.sh
./scripts/deploy.sh
```

---

## Recommended Setup for Your Case

Based on your current setup, I recommend:

### **Option: S3 + CloudFront (Frontend) + ECS (Backend)**

**Why:**
- You already have ECS backend setup
- Best performance with CloudFront CDN
- Independent scaling
- Cost-effective
- Production-ready

**Steps:**

1. **Frontend Developer:**
   - Ensures React app uses environment variables for API URL
   - Provides build instructions
   - Pushes code to GitHub

2. **You (Backend):**
   - Update CORS in backend to allow frontend domain
   - Create S3 bucket for frontend
   - Set up CloudFront distribution
   - Configure CI/CD for frontend deployment

3. **Integration:**
   - Test locally first (both servers running)
   - Deploy backend to ECS (already done)
   - Deploy frontend to S3 + CloudFront
   - Update DNS records

**Estimated Time:**
- Initial setup: 2-3 hours
- Testing: 1 hour
- **Total: 3-4 hours**

**Monthly Cost:**
- Frontend (S3 + CloudFront): $10-25
- Backend (ECS): $100-300
- **Total: $110-325/month**

---

## Next Steps

1. **Get frontend repository URL** from your developer
2. **Review frontend code** to understand API integration
3. **Choose deployment strategy** (recommend S3 + CloudFront)
4. **Update backend CORS** configuration
5. **Set up frontend deployment** pipeline
6. **Test integration** locally
7. **Deploy to production**

Need help with any specific step? Let me know!
