# NGO Portal Templates

This directory contains HTML templates for the NGO-facing web interface.

## Pages

### 1. index.html
**Route:** `/ngo`  
**Purpose:** Landing page for NGO portal  
**Features:**
- Overview of platform benefits
- Registration and login links
- Feature highlights
- Call-to-action sections

### 2. register.html
**Route:** `/ngo/register`  
**Purpose:** NGO registration form  
**Features:**
- Multi-section registration form
- Basic information (name, registration number, PAN)
- Contact details
- Cause selection (checkboxes)
- Bank account details
- Password setup
- Client-side validation
- Success/error messages

**Required Fields:**
- Name, Registration Number, PAN
- Phone Number, Address, City, State
- At least one cause
- Complete bank account details
- Password (min 8 characters)

### 3. login.html
**Route:** `/ngo/login`  
**Purpose:** NGO authentication  
**Features:**
- Phone number + password login
- Token storage in localStorage
- Auto-redirect to dashboard
- Error handling

### 4. dashboard.html
**Route:** `/ngo/dashboard`  
**Purpose:** Main NGO dashboard  
**Authentication:** Required  
**Features:**
- Verification status badge
- Key metrics (donations, donors, rating)
- Recent donations list
- Active campaigns overview
- Quick action cards
- Logout functionality

### 5. campaigns.html
**Route:** `/ngo/campaigns`  
**Purpose:** Campaign management  
**Authentication:** Required  
**Features:**
- Tab-based filtering (All, Active, Completed, Paused)
- Campaign cards with progress bars
- Create campaign modal
- Campaign statistics
- Goal tracking

### 6. analytics.html
**Route:** `/ngo/analytics`  
**Purpose:** Analytics and reporting  
**Authentication:** Required  
**Features:**
- Date range filtering
- Summary statistics
- Donations by status breakdown
- Donations by cause breakdown
- Recent donations table
- Export capabilities (future)

### 7. documents.html
**Route:** `/ngo/documents`  
**Purpose:** Document upload and management  
**Authentication:** Required  
**Features:**
- File upload form
- Document type selection
- File validation (10MB limit, PDF/JPG/PNG)
- Required documents information
- Upload status feedback

## JavaScript Dependencies

All pages use:
- `/static/js/ngo-api.js` - API client for NGO operations
- `/static/css/main.css` - Shared styles

Dashboard additionally uses:
- `/static/js/ngo-dashboard.js` - Dashboard-specific functionality

## Authentication Flow

1. User visits any protected page (dashboard, campaigns, analytics, documents)
2. `ngo-api.js` checks for `ngo_access_token` in localStorage
3. If no token found, redirects to `/ngo/login`
4. After successful login, tokens stored in localStorage
5. All API requests include Authorization header with token
6. On 401 error, tokens cleared and user redirected to login

## API Endpoints Used

### Authentication
- `POST /ngo/register` - Register new NGO
- `POST /auth/ngo/login` - Login
- `POST /auth/logout` - Logout

### NGO Management
- `GET /ngo/me` - Get NGO profile
- `PUT /ngo/me` - Update NGO profile
- `POST /ngo/me/documents/upload` - Upload document

### Analytics
- `GET /api/analytics/ngo` - Get analytics data

### Campaigns
- `GET /api/campaigns` - List campaigns
- `POST /api/campaigns` - Create campaign
- `PUT /api/campaigns/{id}` - Update campaign

### Donations
- `GET /api/donations/ngo` - List donations for NGO

## Styling

All pages use the shared CSS framework from `/static/css/main.css` with NGO-specific styles including:
- Status badges (verified, pending, rejected, suspended)
- Dashboard layouts
- Campaign cards and progress bars
- Modal dialogs
- Analytics breakdowns
- Data tables
- Form sections

## Local Development

1. Start the server:
   ```bash
   python -m src.main
   ```

2. Access NGO portal:
   ```
   http://localhost:8000/ngo
   ```

3. Test registration:
   ```bash
   python test_ngo_registration.py
   ```

## Testing

### Manual Testing
1. Register a new NGO at `/ngo/register`
2. Login at `/ngo/login`
3. Verify dashboard loads correctly
4. Create a campaign
5. View analytics
6. Upload a document
7. Logout and verify redirect

### Test Credentials
After running `test_ngo_registration.py`:
- Phone: +919876543210
- Password: testpass123

## Notes

- All protected pages require authentication
- NGO must be verified by compliance officer to accept donations
- Phone numbers must include country code (e.g., +91)
- PAN must be 10 characters (5 letters, 4 digits, 1 letter)
- File uploads limited to 10MB
- Supported file formats: PDF, JPG, PNG

## Future Enhancements

- Profile edit page
- API keys management UI
- Webhook configuration UI
- Campaign edit/delete
- Document list and management
- Advanced analytics with charts
- Export functionality
- Real-time notifications
