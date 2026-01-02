# NGO UI Implementation Summary

## Latest NGO API Endpoints

### Authentication
- **POST** `/auth/ngo/login` - NGO login with phone_number and password
- **POST** `/auth/logout` - Logout (requires authentication)

### NGO Management
- **POST** `/ngo/register` - Register new NGO
  - Required fields: name, registration_number, pan, email, phone_number, password, address, city, state, causes, bank_account
  - bank_account requires: account_number, ifsc_code, account_holder_name, bank_name, branch_name
  
- **GET** `/ngo/me` - Get current NGO profile (requires authentication)
- **PUT** `/ngo/me` - Update NGO profile (requires authentication)
- **GET** `/ngo/{ngo_id}` - Get specific NGO details

### Donations
- **GET** `/api/donations/ngo/me` - Get donations received by NGO (requires authentication)
- **GET** `/api/donations/{donation_id}` - Get specific donation details

### Campaigns
- **GET** `/api/campaigns/ngo/me` - Get NGO's campaigns (requires authentication)
- **POST** `/api/campaigns` - Create new campaign (requires authentication)
- **PUT** `/api/campaigns/{campaign_id}` - Update campaign (requires authentication)

### Analytics
- **GET** `/api/analytics/ngo/me` - Get NGO analytics (requires authentication)

## Web-Based NGO Portal

A separate web interface for NGO management accessible at `http://localhost:8081/ngo-portal/` or via a separate port.

### Features
- NGO Registration with bank account details
- NGO Login/Logout
- Dashboard showing:
  - Total donations received
  - Total amount
  - Active campaigns
  - NGO verification status
  - Recent donations list
  - Profile information

### Setup
The NGO portal is located in the `ngo-portal/` directory and can be served separately:

```bash
# Option 1: Python HTTP Server
cd ngo-portal
python -m http.server 8082

# Option 2: Node.js HTTP Server
cd ngo-portal
npx http-server -p 8082
```

Access at: `http://localhost:8082`

### Architecture
- **Donor App**: React Native (Expo) on port 8081 - Mobile-first UI for donors
- **NGO Portal**: Static HTML/CSS/JS on port 8082 - Web-based admin interface for NGOs
- **Backend API**: FastAPI on port 8000 - Shared by both frontends
- **No Conflicts**: Both frontends can run simultaneously

### Files
- `ngo-portal/index.html` - Login page
- `ngo-portal/register.html` - Registration page
- `ngo-portal/dashboard.html` - Dashboard
- `ngo-portal/styles.css` - Styling
- `ngo-portal/auth.js` - Authentication logic
- `ngo-portal/dashboard.js` - Dashboard logic

## Implementation Status

✅ NGO Registration endpoint with bank account validation
✅ NGO Login endpoint
✅ NGO Profile endpoint
✅ NGO Donations endpoint
✅ NGO Campaigns endpoint
✅ Web-based NGO portal (separate from donor app)
✅ Dashboard with statistics and recent donations
✅ Profile management

## Next Steps

- Add campaign creation/management UI
- Add analytics visualization
- Add receipt generation for NGOs
- Add webhook configuration UI

# NGO UI Implementation Summary

## Overview
Complete NGO-facing web interface for the NGO Donation Platform, allowing NGOs to register, manage campaigns, view analytics, and handle documents.

## Implementation Date
December 11, 2024

## Files Created

### HTML Templates (src/templates/ngo/)
1. **index.html** - NGO portal landing page
   - Features overview
   - Registration and login links
   - Call-to-action sections

2. **register.html** - NGO registration form
   - Basic information (name, registration number, PAN)
   - Contact details (phone, email, address)
   - Cause selection (multiple checkboxes)
   - Bank account details
   - Password setup
   - Form validation

3. **login.html** - NGO authentication
   - Phone number and password login
   - Token storage
   - Redirect to dashboard

4. **dashboard.html** - Main NGO dashboard
   - Verification status badge
   - Key metrics (total donations, donors, monthly stats, rating)
   - Recent donations list
   - Active campaigns overview
   - Quick action cards

5. **campaigns.html** - Campaign management
   - Tab-based filtering (All, Active, Completed, Paused)
   - Campaign cards with progress bars
   - Create campaign modal
   - Campaign statistics

6. **analytics.html** - Analytics and reporting
   - Date range filtering
   - Summary statistics
   - Donations by status breakdown
   - Donations by cause breakdown
   - Recent donations table

7. **documents.html** - Document upload
   - File upload form
   - Document type selection
   - Required documents information
   - File validation (10MB limit)

### JavaScript Files (src/static/js/)
1. **ngo-api.js** - NGO API client
   - Authentication (register, login, logout)
   - Profile management
   - Analytics retrieval
   - Campaign CRUD operations
   - Document upload
   - Donations listing
   - API key management
   - Webhook management
   - Error handling and token refresh

2. **ngo-dashboard.js** - Dashboard functionality
   - Load NGO profile
   - Display verification status
   - Load analytics data
   - Recent donations display
   - Active campaigns display
   - Logout handler

### CSS Updates (src/static/css/main.css)
Added comprehensive NGO-specific styles:
- Status badges (verified, pending, rejected, suspended)
- Dashboard layouts and grids
- Campaign cards and progress bars
- Modal dialogs
- Analytics breakdowns
- Data tables
- Document upload sections
- Form sections
- Responsive design

### Backend Updates (src/main.py)
Added NGO UI routes:
- `/ngo` - NGO home page
- `/ngo/register` - Registration page
- `/ngo/login` - Login page
- `/ngo/dashboard` - Dashboard
- `/ngo/campaigns` - Campaigns management
- `/ngo/analytics` - Analytics page
- `/ngo/documents` - Document upload

## Features Implemented

### 1. NGO Registration
- **Fields Collected:**
  - Basic: Name, Registration Number, PAN
  - Contact: Phone, Email, Website, Address, City, State
  - Causes: Multiple selection (education, healthcare, environment, etc.)
  - Bank Account: Full details (account number, IFSC, bank name, branch)
  - Security: Password (min 8 characters)

- **Validation:**
  - PAN format validation (10 characters)
  - Phone number format (international with +)
  - Password confirmation
  - At least one cause required
  - All required fields validated

- **API Endpoint:** `POST /ngo/register`
- **Status:** Creates NGO with PENDING status

### 2. NGO Login
- **Authentication:** Phone number + Password
- **Token Storage:** JWT tokens in localStorage
- **API Endpoint:** `POST /auth/ngo/login`
- **Redirect:** Automatic redirect to dashboard on success

### 3. Dashboard
- **Verification Status:** Visual badge showing NGO status
- **Key Metrics:**
  - Total donations (all time)
  - Total unique donors
  - Monthly donations with % change
  - Overall rating

- **Recent Activity:**
  - Last 5 donations
  - Active campaigns with progress

- **Quick Actions:**
  - Create campaign
  - Upload documents
  - View analytics
  - API integration

### 4. Campaign Management
- **Features:**
  - View all campaigns with filtering
  - Create new campaigns
  - Progress tracking
  - Goal vs raised amount
  - Campaign status badges

- **Campaign Creation:**
  - Title and description
  - Goal amount
  - End date (optional)
  - Cause selection

- **API Endpoints:**
  - `GET /api/campaigns` - List campaigns
  - `POST /api/campaigns` - Create campaign
  - `PUT /api/campaigns/{id}` - Update campaign

### 5. Analytics & Reports
- **Date Filtering:** Custom date range selection
- **Summary Stats:**
  - Total donations amount
  - Average donation
  - Unique donors
  - Recurring donors

- **Breakdowns:**
  - By status (completed, pending, failed)
  - By cause
  - Recent donations table

- **API Endpoint:** `GET /api/analytics/ngo`

### 6. Document Management
- **Upload Types:**
  - Section 12A Certificate
  - Section 80G Certificate
  - FCRA Registration
  - NGO Registration Certificate
  - PAN Card
  - Bank Statement
  - Audit Report
  - Other

- **Validation:**
  - File size limit: 10MB
  - Accepted formats: PDF, JPG, PNG

- **API Endpoint:** `POST /ngo/me/documents/upload`

## API Integration

### Authentication Flow
1. NGO registers via `/ngo/register`
2. NGO status set to PENDING
3. Compliance officer verifies via admin panel
4. NGO can login via `/ngo/login`
5. JWT tokens stored in localStorage
6. Tokens included in all authenticated requests

### Token Management
- **Access Token:** Short-lived, included in Authorization header
- **Refresh Token:** Long-lived, used to get new access token
- **Session ID:** Tracks user session
- **Auto-redirect:** Unauthorized requests redirect to login

### Error Handling
- 401 Unauthorized → Redirect to login
- 403 Forbidden → Show error message
- 500 Server Error → Show error message
- Network errors → Show error message

## User Experience

### Navigation
- Consistent navbar across all pages
- Active page highlighting
- Quick access to all sections
- Logout button always visible

### Visual Feedback
- Loading states on buttons
- Success/error messages
- Progress bars for campaigns
- Status badges with colors
- Hover effects on interactive elements

### Responsive Design
- Mobile-friendly layouts
- Grid-based responsive design
- Touch-friendly buttons
- Readable on all screen sizes

## Security Features

### Authentication
- JWT-based authentication
- Secure token storage
- Automatic token refresh
- Session management

### Authorization
- Role-based access (NGO role required)
- Protected routes
- API endpoint protection

### Data Validation
- Client-side validation
- Server-side validation
- File type and size validation
- Input sanitization

## Testing

### Manual Testing Checklist
- [ ] NGO registration with valid data
- [ ] NGO registration with invalid data
- [ ] NGO login with correct credentials
- [ ] NGO login with incorrect credentials
- [ ] Dashboard loads all data correctly
- [ ] Campaign creation works
- [ ] Campaign filtering works
- [ ] Analytics displays correctly
- [ ] Date filtering in analytics works
- [ ] Document upload succeeds
- [ ] Document upload fails with large file
- [ ] Logout clears tokens and redirects
- [ ] Protected pages redirect when not logged in

### API Endpoints Used
- `POST /ngo/register` - NGO registration
- `POST /auth/ngo/login` - NGO login
- `POST /auth/logout` - Logout
- `GET /ngo/me` - Get NGO profile
- `PUT /ngo/me` - Update NGO profile
- `GET /api/analytics/ngo` - Get analytics
- `GET /api/campaigns` - List campaigns
- `POST /api/campaigns` - Create campaign
- `PUT /api/campaigns/{id}` - Update campaign
- `POST /ngo/me/documents/upload` - Upload document
- `GET /api/donations/ngo` - List donations
- `GET /api/integration/keys` - List API keys
- `POST /api/integration/keys` - Create API key
- `GET /api/integration/webhooks` - List webhooks
- `POST /api/integration/webhooks` - Create webhook

## Usage Instructions

### For NGOs

#### 1. Registration
1. Visit `http://localhost:8000/ngo`
2. Click "Register Your NGO"
3. Fill in all required information:
   - Basic details (name, registration number, PAN)
   - Contact information
   - Select causes
   - Bank account details
   - Create password
4. Submit form
5. Wait for verification from compliance officer

#### 2. Login
1. Visit `http://localhost:8000/ngo/login`
2. Enter phone number (with country code, e.g., +919876543210)
3. Enter password
4. Click "Login"
5. Redirected to dashboard

#### 3. Dashboard
- View verification status
- Check donation statistics
- See recent donations
- Monitor active campaigns
- Access quick actions

#### 4. Create Campaign
1. Go to Campaigns page
2. Click "Create Campaign"
3. Fill in campaign details
4. Submit form
5. Campaign appears in list

#### 5. View Analytics
1. Go to Analytics page
2. Optionally filter by date range
3. View summary statistics
4. Check breakdowns by status and cause
5. Review recent donations table

#### 6. Upload Documents
1. Go to Documents page
2. Select document type
3. Choose file (PDF, JPG, or PNG)
4. Click "Upload Document"
5. Wait for success message

### For Developers

#### Starting the Server
```bash
# Start server
python -m src.main

# Or use background script
.\start_server.ps1
```

#### Accessing NGO Portal
- Home: http://localhost:8000/ngo
- Register: http://localhost:8000/ngo/register
- Login: http://localhost:8000/ngo/login
- Dashboard: http://localhost:8000/ngo/dashboard

#### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Known Limitations

1. **No Profile Edit Page:** NGOs can update profile via API but no dedicated UI page yet
2. **No API Keys UI:** API key management mentioned but no dedicated page created
3. **No Campaign Edit:** Can create campaigns but no edit UI yet
4. **No Document List:** Can upload documents but can't view uploaded documents
5. **Limited Analytics:** Basic analytics only, no advanced charts/graphs
6. **No Notifications:** No real-time notifications for new donations
7. **No Export:** Can't export analytics data to CSV/Excel

## Future Enhancements

### High Priority
1. NGO profile edit page
2. Campaign edit/delete functionality
3. Document list and management
4. API keys management UI
5. Webhook configuration UI

### Medium Priority
1. Advanced analytics with charts
2. Export functionality (CSV, PDF)
3. Real-time notifications
4. Email notifications
5. Campaign sharing features

### Low Priority
1. Dark mode
2. Multi-language support
3. Mobile app
4. Advanced filtering
5. Bulk operations

## Troubleshooting

### NGO Can't Login
**Issue:** Login fails with "Invalid phone number or password"

**Solutions:**
1. Check phone number format (must include + and country code)
2. Verify NGO is registered
3. Check if NGO is verified (status must be VERIFIED or PENDING)
4. Try password reset (if implemented)

### Dashboard Not Loading
**Issue:** Dashboard shows "Loading..." indefinitely

**Solutions:**
1. Check browser console for errors
2. Verify access token is valid
3. Check if API endpoints are accessible
4. Verify NGO has permission to access endpoints

### Document Upload Fails
**Issue:** Document upload returns error

**Solutions:**
1. Check file size (must be < 10MB)
2. Verify file format (PDF, JPG, PNG only)
3. Check server logs for detailed error
4. Verify NGO is authenticated

### Campaigns Not Showing
**Issue:** Campaigns page is empty

**Solutions:**
1. Create a campaign first
2. Check if campaigns API is working
3. Verify NGO has campaigns
4. Check browser console for errors

## Comparison with Donor UI

### Similarities
- Same CSS framework and styling
- Similar navigation structure
- Consistent API client pattern
- Token-based authentication
- Responsive design

### Differences
- NGO UI has campaign management
- NGO UI has document upload
- NGO UI has analytics dashboard
- Donor UI has donation flow
- Donor UI has receipt download
- Donor UI has recurring donation management

## Integration Points

### With Donor UI
- NGOs appear in donor search results
- Donors can donate to NGO campaigns
- Donations appear in NGO analytics

### With Admin Panel
- Compliance officers verify NGOs
- Admins can suspend NGOs
- Admins view all NGO data

### With API Integration
- NGOs can create API keys
- NGOs can configure webhooks
- External systems can integrate

## Conclusion

The NGO UI provides a complete interface for NGOs to:
- Register and get verified
- Manage fundraising campaigns
- View donation analytics
- Upload compliance documents
- Monitor their performance

All backend APIs were already implemented, so this UI provides the missing frontend layer for NGO users. The implementation follows the same patterns as the donor UI for consistency and maintainability.

## Next Steps

1. Test all functionality thoroughly
2. Create test NGO accounts
3. Verify integration with existing APIs
4. Add missing features (profile edit, API keys UI)
5. Implement advanced analytics
6. Add export functionality
7. Create admin verification UI
