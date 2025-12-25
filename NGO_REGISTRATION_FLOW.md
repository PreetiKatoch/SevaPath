# NGO Registration Flow

## Visual Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    NGO Portal Home                          │
│                 http://localhost:8000/ngo                   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Welcome to NGO Portal                              │  │
│  │  Join our platform to receive transparent donations │  │
│  │                                                      │  │
│  │  [Register Your NGO]  [Login]                       │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Click "Register"
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              NGO Registration Form                          │
│          http://localhost:8000/ngo/register                 │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Basic Information                                    │  │
│  │ • NGO Name                                          │  │
│  │ • Registration Number                               │  │
│  │ • PAN Number (10 chars)                            │  │
│  │ • Description                                       │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Contact Information                                  │  │
│  │ • Phone Number (+91...)                             │  │
│  │ • Email                                             │  │
│  │ • Website                                           │  │
│  │ • Address, City, State                              │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Causes (Select Multiple)                            │  │
│  │ ☐ Education      ☐ Healthcare                       │  │
│  │ ☐ Environment    ☐ Poverty                          │  │
│  │ ☐ Women          ☐ Child Welfare                    │  │
│  │ ☐ Animal         ☐ Disaster Relief                  │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Bank Account Details                                 │  │
│  │ • Account Holder Name                               │  │
│  │ • Account Number                                    │  │
│  │ • IFSC Code                                         │  │
│  │ • Bank Name                                         │  │
│  │ • Branch Name                                       │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Security                                             │  │
│  │ • Password (min 8 chars)                            │  │
│  │ • Confirm Password                                  │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  [Register NGO]                                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Submit Form
                            ▼
                    ┌───────────────┐
                    │  API Request  │
                    │ POST /ngo/    │
                    │   register    │
                    └───────────────┘
                            │
                ┌───────────┴───────────┐
                │                       │
            Success                  Error
                │                       │
                ▼                       ▼
    ┌───────────────────┐    ┌──────────────────┐
    │ Registration      │    │ Show Error       │
    │ Successful!       │    │ Message          │
    │                   │    │ • Invalid data   │
    │ Status: PENDING   │    │ • Duplicate PAN  │
    │                   │    │ • Server error   │
    │ Redirect to login │    └──────────────────┘
    │ in 3 seconds...   │
    └───────────────────┘
                │
                │ Auto-redirect
                ▼
┌─────────────────────────────────────────────────────────────┐
│                    NGO Login                                │
│           http://localhost:8000/ngo/login                   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ NGO Login                                            │  │
│  │                                                      │  │
│  │ Phone Number: [+919876543210]                       │  │
│  │ Password:     [••••••••••••]                        │  │
│  │                                                      │  │
│  │ [Login]                                              │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Submit Login
                            ▼
                    ┌───────────────┐
                    │  API Request  │
                    │ POST /auth/   │
                    │   ngo/login   │
                    └───────────────┘
                            │
                ┌───────────┴───────────┐
                │                       │
            Success                  Error
                │                       │
                ▼                       ▼
    ┌───────────────────┐    ┌──────────────────┐
    │ Store Tokens      │    │ Show Error       │
    │ • access_token    │    │ • Invalid creds  │
    │ • refresh_token   │    │ • Not verified   │
    │ • user_id         │    │ • Account locked │
    │ • session_id      │    └──────────────────┘
    └───────────────────┘
                │
                │ Redirect
                ▼
┌─────────────────────────────────────────────────────────────┐
│                  NGO Dashboard                              │
│         http://localhost:8000/ngo/dashboard                 │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Welcome, Test NGO for Education                      │  │
│  │ Status: ⏳ Pending Verification                      │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐    │
│  │ Total    │ │ Total    │ │ This     │ │ Rating   │    │
│  │ Donations│ │ Donors   │ │ Month    │ │          │    │
│  │ ₹0       │ │ 0        │ │ ₹0       │ │ 0.0      │    │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘    │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Recent Donations                                     │  │
│  │ No donations yet                                     │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Active Campaigns                                     │  │
│  │ No active campaigns                                  │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  Quick Actions:                                             │
│  [Create Campaign] [Upload Documents] [View Analytics]      │
└─────────────────────────────────────────────────────────────┘
```

## Step-by-Step Process

### Step 1: Visit NGO Portal
```
URL: http://localhost:8000/ngo
Action: Click "Register Your NGO"
```

### Step 2: Fill Registration Form

#### Section 1: Basic Information
```
NGO Name:            Test NGO for Education
Registration Number: NGO/2024/TEST001
PAN Number:          ABCDE1234F
Description:         A test NGO focused on education
```

#### Section 2: Contact Information
```
Phone Number: +919876543210
Email:        test@testngo.org
Website:      https://testngo.org
Address:      123 Test Street, Test Area
City:         Mumbai
State:        Maharashtra
```

#### Section 3: Causes
```
☑ Education
☑ Child Welfare
☐ Healthcare
☐ Environment
☐ Poverty
☐ Women Empowerment
☐ Animal Welfare
☐ Disaster Relief
```

#### Section 4: Bank Account
```
Account Holder Name: Test NGO for Education
Account Number:      1234567890
IFSC Code:          SBIN0001234
Bank Name:          State Bank of India
Branch Name:        Test Branch
```

#### Section 5: Security
```
Password:         testpass123
Confirm Password: testpass123
```

### Step 3: Submit Registration
```
Click: [Register NGO]
Result: "Registration successful! Your NGO is pending verification."
Auto-redirect to login page in 3 seconds
```

### Step 4: Login
```
URL: http://localhost:8000/ngo/login
Phone Number: +919876543210
Password:     testpass123
Click: [Login]
```

### Step 5: Access Dashboard
```
URL: http://localhost:8000/ngo/dashboard
Status: ⏳ Pending Verification
Features Available:
  ✓ View dashboard
  ✓ Create campaigns
  ✓ Upload documents
  ✓ View analytics
  ✗ Accept donations (requires verification)
```

## Verification Process

```
┌─────────────────────────────────────────────────────────────┐
│                  Verification Flow                          │
└─────────────────────────────────────────────────────────────┘

NGO Registers
     │
     ▼
Status: PENDING
     │
     ▼
Compliance Officer Reviews
     │
     ├─────────────┬─────────────┐
     │             │             │
  Approve      Reject        Request More Info
     │             │             │
     ▼             ▼             ▼
Status:       Status:       Status:
VERIFIED      REJECTED      PENDING
     │             │             │
     ▼             ▼             ▼
Can Accept    Cannot        NGO Updates
Donations     Accept        Documents
              Donations          │
                                 ▼
                            Review Again
```

## Status Meanings

### ✓ VERIFIED
- NGO is approved
- Can accept donations
- Full access to all features
- Appears in donor search

### ⏳ PENDING
- Under review
- Cannot accept donations yet
- Can use dashboard
- Can create campaigns
- Can upload documents

### ✗ REJECTED
- Application rejected
- Cannot accept donations
- Contact support for reason
- Can re-apply after fixing issues

### ⚠ SUSPENDED
- Temporarily suspended
- Cannot accept donations
- Contact support immediately
- Take corrective action

## API Flow

```
Registration:
POST /ngo/register
  ↓
Response: NGO object with status=PENDING
  ↓
Store NGO in database

Login:
POST /auth/ngo/login
  ↓
Verify credentials
  ↓
Generate JWT tokens
  ↓
Response: access_token, refresh_token, user_id, session_id

Dashboard:
GET /ngo/me (with Authorization header)
  ↓
Verify token
  ↓
Return NGO profile

GET /api/analytics/ngo (with Authorization header)
  ↓
Verify token
  ↓
Return analytics data
```

## Data Flow

```
Browser → JavaScript → API → Database
   ↑                              ↓
   └──────── Response ────────────┘

1. User fills form
2. JavaScript validates
3. JavaScript sends to API
4. API validates
5. API saves to database
6. API returns response
7. JavaScript shows result
8. Browser updates UI
```

## Security Flow

```
Login
  ↓
Generate JWT tokens
  ↓
Store in localStorage
  ↓
Include in API requests
  ↓
Verify on server
  ↓
Grant/Deny access
  ↓
If 401: Clear tokens, redirect to login
```

## Complete User Journey

```
Day 1: Registration
  → Visit portal
  → Fill registration form
  → Submit
  → Status: PENDING

Day 2-3: Waiting
  → Login to check status
  → Upload documents
  → Create campaigns (draft)

Day 4: Verification
  → Compliance officer reviews
  → Status: VERIFIED
  → Email notification

Day 5+: Active
  → Accept donations
  → Monitor analytics
  → Manage campaigns
  → Upload reports
```

## Testing Flow

```
1. Run test script:
   python test_ngo_registration.py

2. Script does:
   ✓ POST /ngo/register
   ✓ POST /auth/ngo/login
   ✓ Display results

3. Manual testing:
   ✓ Visit http://localhost:8000/ngo
   ✓ Click register
   ✓ Fill form
   ✓ Submit
   ✓ Login
   ✓ Check dashboard
```

## Quick Reference

### URLs
```
Home:       http://localhost:8000/ngo
Register:   http://localhost:8000/ngo/register
Login:      http://localhost:8000/ngo/login
Dashboard:  http://localhost:8000/ngo/dashboard
Campaigns:  http://localhost:8000/ngo/campaigns
Analytics:  http://localhost:8000/ngo/analytics
Documents:  http://localhost:8000/ngo/documents
```

### Test Credentials
```
Phone:    +919876543210
Password: testpass123
```

### API Endpoints
```
POST   /ngo/register              - Register NGO
POST   /auth/ngo/login            - Login
GET    /ngo/me                    - Get profile
GET    /api/analytics/ngo         - Get analytics
GET    /api/campaigns             - List campaigns
POST   /api/campaigns             - Create campaign
POST   /ngo/me/documents/upload   - Upload document
```

---

This flow diagram shows the complete journey from registration to dashboard access. Follow this guide to understand how NGOs interact with the platform.
