# Mobile App + Web Interface Deployment Guide

## Overview

Good news! Your FastAPI backend already supports both mobile apps and web interfaces with **no infrastructure changes needed**. The same API serves both platforms.

---

## Architecture: One Backend, Multiple Frontends

```
┌─────────────────────────────────────────┐
│  Mobile Apps                             │
│  ├── Android (React Native/Flutter)     │
│  └── iOS (React Native/Flutter)         │
└─────────────────────────────────────────┘
              ↓
              ↓ HTTPS API Calls
              ↓
┌─────────────────────────────────────────┐
│  Web Interface                           │
│  └── React (S3 + CloudFront)            │
└─────────────────────────────────────────┘
              ↓
              ↓ HTTPS API Calls
              ↓
┌─────────────────────────────────────────┐
│  Single FastAPI Backend                  │
│  - Same API for all platforms            │
│  - JWT authentication                    │
│  - RESTful endpoints                     │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Database + Cache                        │
│  - PostgreSQL                            │
│  - Redis                                 │
└─────────────────────────────────────────┘
```

---

## What Changes Are Needed?

### ✅ No Infrastructure Changes Required!

Your existing setup already works for both:
- ✅ Same API endpoints
- ✅ Same authentication (JWT)
- ✅ Same database
- ✅ Same backend logic

### 📱 Only Frontend Changes Needed

**What you need:**
1. Mobile app codebase (React Native/Flutter)
2. App store accounts (Google Play, Apple App Store)
3. Mobile-specific configurations

**What stays the same:**
- Backend API (no changes)
- Database (no changes)
- AWS infrastructure (no changes)

---

## Configuration Updates

### 1. Update CORS for Mobile Apps

Mobile apps make API calls from different origins, so update CORS:

**File: `.env`**

```env
# Add mobile app origins (if using web views)
ALLOWED_ORIGINS=https://yourwebsite.com,https://www.yourwebsite.com,capacitor://localhost,ionic://localhost,http://localhost

# For native mobile apps, CORS is not an issue
# Native apps don't have CORS restrictions
```

**Note:** Native mobile apps (React Native, Flutter) **don't have CORS restrictions**. CORS only applies to web browsers. So if you're building native apps, you don't need to change CORS settings.

---

### 2. API Base URL Configuration

**Mobile App Configuration:**

**React Native:**
```javascript
// config.js
const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000'  // Development (Android emulator: 10.0.2.2:8000)
  : 'https://api.yourngodomain.com';  // Production

export default {
  API_BASE_URL,
};
```

**Flutter:**
```dart
// config.dart
class Config {
  static const String apiBaseUrl = kDebugMode
      ? 'http://10.0.2.2:8000'  // Android emulator
      : 'https://api.yourngodomain.com';  // Production
}
```

**Web App Configuration:**
```javascript
// .env
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

---

## Cost Impact: Mobile + Web

### Good News: Minimal Cost Increase!

**Cost-Optimized Setup (Single EC2):**

| Component | Web Only | Web + Mobile | Increase |
|-----------|----------|--------------|----------|
| Backend (EC2) | $8-12/mo | $8-12/mo | **$0** |
| Database | $0 | $0 | **$0** |
| Web Frontend (S3+CF) | $1-5/mo | $1-5/mo | **$0** |
| Mobile App Hosting | $0 | $0 | **$0** |
| **Total** | **$9-17/mo** | **$9-17/mo** | **$0** |

**Additional Costs (One-time):**
- Google Play Developer: $25 (one-time)
- Apple Developer: $99/year
- **Total: $124 first year, $99/year after**

**Backend handles both with no additional cost!**

---

## Mobile App Deployment

### Option 1: React Native (Recommended)

**Pros:**
- ✅ Share code with React web app
- ✅ Single codebase for iOS + Android
- ✅ Large community
- ✅ Fast development

**Setup:**
```bash
# Create React Native app
npx react-native init NGODonationApp

# Install dependencies
npm install axios @react-navigation/native react-native-async-storage

# Use same API client as web
# Copy from web app: src/services/api.ts
```

**Build & Deploy:**
```bash
# Android
cd android && ./gradlew assembleRelease

# iOS
cd ios && xcodebuild -workspace NGODonation.xcworkspace -scheme NGODonation -configuration Release

# Upload to stores
# Google Play: Upload APK/AAB
# Apple App Store: Upload via Xcode
```

---

### Option 2: Flutter

**Pros:**
- ✅ High performance
- ✅ Beautiful UI
- ✅ Single codebase
- ✅ Fast development

**Setup:**
```bash
# Create Flutter app
flutter create ngo_donation_app

# Install dependencies
flutter pub add http shared_preferences

# Create API client
# Similar to React Native
```

**Build & Deploy:**
```bash
# Android
flutter build apk --release

# iOS
flutter build ios --release

# Upload to stores
```

---

### Option 3: Progressive Web App (PWA)

**Pros:**
- ✅ No app store needed
- ✅ Works on all platforms
- ✅ Same codebase as web
- ✅ Instant updates
- ✅ **Zero additional cost**

**Cons:**
- ❌ Limited native features
- ❌ Not in app stores
- ❌ Requires browser

**Setup:**
```bash
# Add to existing React app
npm install workbox-webpack-plugin

# Configure service worker
# Add manifest.json
# Enable PWA features
```

**Cost: $0 additional** (uses same S3 + CloudFront)

---

## Recommended Approach for Low Budget

### Phase 1: Start with PWA (Free)

**Why:**
- ✅ Zero additional cost
- ✅ Works on all devices
- ✅ No app store fees
- ✅ Instant updates
- ✅ Same codebase as web

**Setup:**
1. Add PWA manifest to React app
2. Configure service worker
3. Enable "Add to Home Screen"
4. Users install from browser

**Cost: $0 additional**

---

### Phase 2: Add Native Apps (When Revenue Justifies)

**When to build native apps:**
- [ ] Monthly revenue > $500
- [ ] Users requesting native app
- [ ] Need native features (push notifications, camera, etc.)
- [ ] Can afford $99-124/year for app stores

**Build:**
- React Native (share code with web)
- Deploy to Google Play + Apple App Store

**Additional Cost: $124 first year, $99/year after**

---

## Infrastructure Comparison

### Current Setup (Web Only)

```
┌─────────────────────────────────────────┐
│  CloudFront → S3 (React Web)            │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  EC2 (FastAPI Backend)                   │
└─────────────────────────────────────────┘
```

**Cost: $9-17/month**

---

### With Mobile Apps (No Changes!)

```
┌─────────────────────────────────────────┐
│  Mobile Apps (iOS + Android)            │
│  - Installed on user devices             │
│  - No hosting needed                     │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  CloudFront → S3 (React Web)            │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  EC2 (FastAPI Backend)                   │
│  - Same API for all platforms            │
└─────────────────────────────────────────┘
```

**Cost: $9-17/month** (same!)

**App Store Fees: $99-124/year**

---

## Backend Considerations

### 1. API Versioning (Optional)

If you want to support multiple app versions:

```python
# src/main.py
from fastapi import APIRouter

# Version 1 (current)
router_v1 = APIRouter(prefix="/api/v1")

# Version 2 (future)
router_v2 = APIRouter(prefix="/api/v2")

app.include_router(router_v1)
app.include_router(router_v2)
```

**Cost Impact: $0**

---

### 2. Push Notifications (Optional)

If you need push notifications:

**Option A: Firebase Cloud Messaging (Free)**
- Free tier: Unlimited messages
- Setup: Add Firebase SDK to mobile app
- Backend: Send via Firebase Admin SDK

**Option B: AWS SNS**
- Cost: $0.50 per million notifications
- For 10,000 notifications/month: $0.005

**Cost Impact: ~$0-1/month**

---

### 3. File Uploads (Optional)

If mobile app needs to upload files (photos, documents):

**Current Setup:**
- Upload to S3 via presigned URLs
- No backend changes needed

**Cost Impact:**
- S3 storage: $0.023/GB/month
- For 10 GB: $0.23/month

**Total: ~$0.25/month**

---

## Mobile-Specific Features

### Features That Work Without Changes

✅ **Authentication**
- JWT tokens work same as web
- Store in AsyncStorage (React Native) or SharedPreferences (Flutter)

✅ **API Calls**
- Same endpoints as web
- Same request/response format

✅ **Payments**
- Same payment gateway integration
- Mobile browsers handle payment flows

✅ **Receipts**
- Same PDF generation
- Download and view in app

---

### Features That Need Mobile Implementation

📱 **Push Notifications**
- Requires: Firebase Cloud Messaging or AWS SNS
- Cost: Free (Firebase) or $0-1/month (SNS)

📱 **Biometric Authentication**
- Requires: Mobile SDK (Face ID, Fingerprint)
- Cost: $0 (built into mobile OS)

📱 **Camera Access**
- Requires: Mobile permissions
- Cost: $0

📱 **Offline Mode**
- Requires: Local storage (SQLite, Realm)
- Cost: $0

---

## Updated Cost Breakdown

### Year 1 (With Free Tier)

| Component | Cost |
|-----------|------|
| Backend (EC2 Free Tier) | $0 |
| Web Frontend (S3+CF Free Tier) | $0 |
| Mobile Apps (Hosting) | $0 |
| Data Transfer | $1-3/mo |
| Google Play (one-time) | $25 |
| Apple Developer (annual) | $99 |
| **Total First Year** | **$136-161** |
| **Monthly Average** | **$11-13** |

---

### Year 2+ (After Free Tier)

| Component | Monthly | Annual |
|-----------|---------|--------|
| Backend (EC2 t4g.micro) | $8 | $96 |
| Web Frontend (S3+CF) | $1-2 | $12-24 |
| Mobile Apps (Hosting) | $0 | $0 |
| Data Transfer | $1-2 | $12-24 |
| Apple Developer | - | $99 |
| **Total** | **$10-12/mo** | **$219-243/year** |

---

## Traffic Handling

### Single EC2 Can Handle:

**Web + Mobile Combined:**
- 1,000 users/day (500 web + 500 mobile)
- 10,000 API calls/day
- 100 concurrent users
- No infrastructure changes needed

**When to Scale:**
- Users > 1,000/day total
- API calls > 10,000/day
- Database > 10 GB

---

## Deployment Checklist

### Backend (No Changes Needed)

- [x] API already works for mobile
- [x] JWT authentication works
- [x] CORS not needed for native apps
- [x] Same endpoints for all platforms

### Web Frontend

- [ ] Deploy React app to S3 + CloudFront
- [ ] Configure domain
- [ ] Test on desktop and mobile browsers

### Mobile Apps

- [ ] Build React Native/Flutter app
- [ ] Configure API base URL
- [ ] Test on iOS and Android
- [ ] Submit to app stores
- [ ] Wait for approval (1-7 days)

### Optional Enhancements

- [ ] Add push notifications (Firebase)
- [ ] Add biometric auth
- [ ] Add offline mode
- [ ] Add deep linking

---

## Testing Strategy

### Test Same Backend with All Platforms

```bash
# 1. Start backend
python -m uvicorn src.main:app --reload

# 2. Test with web
# Open http://localhost:3000

# 3. Test with mobile
# Run React Native app on emulator
# Point to http://10.0.2.2:8000 (Android)
# Point to http://localhost:8000 (iOS)

# 4. Test API directly
curl http://localhost:8000/api/donations
```

---

## Summary

### Infrastructure Changes: NONE! ✅

Your existing setup already supports both web and mobile:
- ✅ Same backend API
- ✅ Same database
- ✅ Same authentication
- ✅ Same AWS infrastructure
- ✅ Same monthly cost ($9-17)

### Additional Costs: Minimal

**One-time:**
- Google Play: $25
- Apple Developer: $99/year

**Monthly:**
- Backend: $0 additional
- Hosting: $0 additional
- Push notifications: $0-1 (optional)

**Total Additional: $124 first year, $99/year after**

### Recommended Approach

**Phase 1: Start with PWA (Free)**
- Convert React web app to PWA
- Users install from browser
- Zero additional cost

**Phase 2: Add Native Apps (When Ready)**
- Build React Native app
- Share code with web
- Deploy to app stores
- Cost: $99-124/year

**Your backend is already mobile-ready! No infrastructure changes needed.**
