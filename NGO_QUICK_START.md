# NGO Portal - Quick Start Guide

## Overview

The NGO Portal is a web-based interface for NGO management, running separately from the donor mobile app. It provides NGO registration, authentication, dashboard, and donation tracking.

## Architecture

- **Donor App**: React Native (Expo) on port 8081 - Mobile app for donors
- **NGO Portal**: Static HTML/CSS/JS on port 8082 - Web interface for NGOs  
- **Backend API**: FastAPI on port 8000 - Shared API for both frontends
- **Database**: PostgreSQL - Shared database
- **No Conflicts**: Both frontends run independently

## Getting Started

### 1. Start the NGO Portal

```bash
# Navigate to NGO portal directory
cd ngo-portal

# Start HTTP server (choose one)
python -m http.server 8082
# OR
npx http-server -p 8082
```

### 2. Access the Portal

Open your browser and go to: **http://localhost:8082**

## Registration

### Access Registration Page
Go to: **http://localhost:8082/register.html**

### Fill Registration Form

#### Basic Information
- **NGO Name:** Your organization's official name
- **Registration Number:** Your NGO registration number
- **PAN Number:** 10-character PAN (e.g., ABCDE1234F)
- **Description:** Brief description of your NGO

#### Contact Information
- **Phone Number:** Include country code (e.g., +919876543210)
- **Email:** Your NGO's email address
- **Website:** Your NGO's website (optional)
- **Address:** Complete address
- **City & State:** Location details

#### Causes
Select all causes your NGO supports:
- Education
- Healthcare
- Environment
- Poverty Alleviation
- Women Empowerment
- Child Welfare
- Animal Welfare
- Disaster Relief

#### Bank Account Details (Required)
- **Account Number:** Your NGO's bank account
- **IFSC Code:** 11-character IFSC code (e.g., SBIN0001234)
- **Account Holder Name:** As per bank records
- **Bank Name:** Name of your bank
- **Branch Name:** Branch name

**All bank account fields are mandatory for registration.**

#### Security
- **Password:** Minimum 8 characters
- **Confirm Password:** Re-enter password

Click "Register NGO" to submit.

### 3. Approval Process

After registration:
- Your NGO status will be **PENDING**
- You can login immediately but won't appear in search results
- An admin must approve your NGO using the management script
- Once approved, you'll appear in donor search results

**To approve your NGO (for testing):**

```bash
# List all NGOs
python manage_ngo_status.py --list

# Approve by name
python manage_ngo_status.py --approve "Your NGO Name"

# Or approve by phone
python manage_ngo_status.py --approve "+919888888888"

# Or approve all pending NGOs
python manage_ngo_status.py --approve-all
```

### 4. Login

1. Go to: **http://localhost:8082/index.html**
2. Enter your phone number (with country code, e.g., +919888888888)
3. Enter your password
4. Click "Login"

You'll be redirected to your dashboard at **http://localhost:8082/dashboard.html**

## Dashboard Overview

The dashboard shows:

### Key Metrics (Top Cards)
- **Total Donations:** Number of donations received
- **Total Amount:** Total amount received (₹)
- **Active Campaigns:** Number of active campaigns
- **Status:** Your NGO's approval status (PENDING/APPROVED/REJECTED/SUSPENDED)

### Recent Donations Table
- Last 10 donations received
- Shows: Date, Donor (or Anonymous), Amount, Status
- Auto-refreshes when you reload the page

### NGO Profile Section
- Your NGO's basic information
- Contact details
- Location
- Causes
- Rating (overall score out of 5.0)
- Verification status

## API Endpoints Used

The NGO portal uses these backend endpoints:

### Authentication
- `POST /auth/ngo/login` - Login with phone_number and password
- `POST /auth/logout` - Logout

### NGO Management  
- `POST /ngo/register` - Register new NGO
- `GET /ngo/me` - Get current NGO profile
- `GET /ngo/{ngo_id}` - Get specific NGO details

### Donations
- `GET /api/donations/ngo/me` - Get donations received by NGO

### Campaigns
- `GET /api/campaigns/ngo/me` - Get NGO's campaigns

## Managing NGO Status

Use the `manage_ngo_status.py` script to change NGO status:

```bash
# List all NGOs with their status
python manage_ngo_status.py --list

# Approve an NGO (PENDING → APPROVED)
python manage_ngo_status.py --approve "NGO Name"
python manage_ngo_status.py --approve "+919888888888"

# Reject an NGO
python manage_ngo_status.py --reject "NGO Name"

# Suspend an NGO
python manage_ngo_status.py --suspend "NGO Name"

# Set back to pending
python manage_ngo_status.py --pending "NGO Name"

# Approve all pending NGOs
python manage_ngo_status.py --approve-all

# Show detailed NGO information
python manage_ngo_status.py --details "NGO Name"
```

### NGO Status Types

- **PENDING** - Waiting for approval (default after registration)
  - Can login but won't appear in search results
  - Cannot receive donations yet
  
- **APPROVED** - Approved and active
  - Appears in donor search results
  - Can receive donations
  - Can manage campaigns
  
- **REJECTED** - Application rejected
  - Will not appear in search results
  - Cannot receive donations
  
- **SUSPENDED** - Temporarily suspended
  - Will not appear in search results
  - Cannot receive new donations

## Common Issues

### Can't Login

**Problem:** Login fails with "Invalid phone number or password"

**Solutions:**
1. Check phone number format (must include country code: +919888888888)
2. Verify password is correct (case-sensitive)
3. Ensure NGO is registered (check registration was successful)
4. Try registering again if needed

### NGO Not Appearing in Search

**Problem:** Donors can't find your NGO

**Solutions:**
1. Check your NGO status (must be APPROVED)
2. Run: `python manage_ngo_status.py --list`
3. If PENDING, approve it: `python manage_ngo_status.py --approve "Your NGO"`
4. Refresh donor app after approval

### Dashboard Not Loading

**Problem:** Dashboard shows loading or blank page

**Solutions:**
1. Check if backend is running (port 8000)
2. Check browser console for errors (F12)
3. Verify you're logged in (check localStorage for token)
4. Try logging out and back in
5. Clear browser cache and cookies

### Registration Fails

**Problem:** Registration returns validation error

**Solutions:**
1. Check all required fields are filled
2. Verify PAN format: ABCDE1234F (5 letters, 4 digits, 1 letter)
3. Verify IFSC format: SBIN0001234 (4 letters, 0, 6 alphanumeric)
4. Ensure phone includes country code: +919888888888
5. Check password is at least 8 characters
6. Verify all bank account fields are filled

### CORS Errors

**Problem:** Browser shows CORS policy errors

**Solutions:**
1. Ensure backend CORS is configured for your origin
2. Check backend is running on port 8000
3. Verify API_BASE_URL in auth.js and dashboard.js
4. Try accessing from http://localhost (not file://)

## File Structure

```
ngo-portal/
├── index.html          # Login page
├── register.html       # Registration page  
├── dashboard.html      # Dashboard page
├── styles.css          # Shared styles
├── auth.js            # Authentication logic
├── dashboard.js       # Dashboard data loading
└── README.md          # Setup instructions
```

## Technology Stack

### Frontend (NGO Portal)
- Pure HTML5, CSS3, JavaScript (ES6+)
- No frameworks or build tools required
- LocalStorage for token management
- Fetch API for HTTP requests

### Backend (Shared)
- FastAPI (Python)
- PostgreSQL database
- JWT authentication
- RESTful API

### Donor App (Separate)
- React Native (Expo)
- Runs on port 8081
- Uses same backend API

## Getting Help

### Documentation
- [NGO Portal README](ngo-portal/README.md) - Setup and usage
- [NGO UI Implementation Summary](NGO_UI_IMPLEMENTATION_SUMMARY.md) - Technical details
- [API Documentation](http://localhost:8000/docs) - Interactive API docs
- [manage_ngo_status.py](manage_ngo_status.py) - NGO status management script

### Testing
- Use `manage_ngo_status.py` to approve test NGOs
- Check browser console (F12) for errors
- View network tab to see API requests
- Check backend logs for server errors

### Support
- Review this documentation
- Check troubleshooting section
- Inspect browser console for errors
- Check backend API logs

## Quick Reference

### URLs
- **NGO Portal Home:** http://localhost:8082/index.html
- **Register:** http://localhost:8082/register.html
- **Dashboard:** http://localhost:8082/dashboard.html
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Donor App:** http://localhost:8081

### API Endpoints
- **Login:** POST /auth/ngo/login
- **Register:** POST /ngo/register
- **Profile:** GET /ngo/me
- **Donations:** GET /api/donations/ngo/me
- **Campaigns:** GET /api/campaigns/ngo/me

### Management Scripts
```bash
# List NGOs
python manage_ngo_status.py --list

# Approve NGO
python manage_ngo_status.py --approve "NGO Name"

# Approve all
python manage_ngo_status.py --approve-all
```

### Phone Number Format
- ✓ Correct: +919876543210
- ✗ Wrong: 9876543210 (missing country code)
- ✗ Wrong: 919876543210 (missing +)

### PAN Format
- ✓ Correct: ABCDE1234F
- ✗ Wrong: abcde1234f (must be uppercase)
- ✗ Wrong: ABCDE1234 (missing last letter)

### IFSC Format
- ✓ Correct: SBIN0001234
- ✗ Wrong: sbin0001234 (must be uppercase)
- ✗ Wrong: SBIN1234 (must have 0 as 5th character)

## Browser Support

Tested and working on:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Security

### Authentication
- JWT token-based authentication
- Tokens stored in browser localStorage
- Automatic logout on token expiration
- Secure password hashing on backend

### Best Practices
1. Use strong passwords (min 8 characters)
2. Don't share login credentials
3. Logout when done
4. Clear browser data on shared computers
5. Use HTTPS in production

## Development

### Local Setup
```bash
# Start backend (in project root)
docker-compose up

# Start NGO portal (in ngo-portal directory)
cd ngo-portal
python -m http.server 8082
```

### Configuration
Edit `ngo-portal/auth.js` and `ngo-portal/dashboard.js` to change:
- `API_BASE_URL` - Backend API URL (default: http://localhost:8000)

### Testing
1. Register a test NGO
2. Approve it: `python manage_ngo_status.py --approve-all`
3. Login and test dashboard
4. Create test donations via donor app
5. Verify donations appear in NGO dashboard

## Conclusion

The NGO Portal provides a simple web interface for NGO management. It runs independently from the donor mobile app, sharing only the backend API. 

**Key Points:**
- ✅ Separate from donor app (no conflicts)
- ✅ Simple HTML/CSS/JS (no build required)
- ✅ Token-based authentication
- ✅ Real-time dashboard data
- ✅ Easy to deploy and maintain

For technical details, see [NGO UI Implementation Summary](NGO_UI_IMPLEMENTATION_SUMMARY.md).

Happy fundraising! 🎉
