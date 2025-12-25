# NGO Portal - Quick Start Guide

## Getting Started

### 1. Access the NGO Portal
Open your browser and go to: **http://localhost:8000/ngo**

### 2. Register Your NGO

Click "Register Your NGO" and fill in the form:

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

#### Bank Account Details
- **Account Holder Name:** As per bank records
- **Account Number:** Your NGO's bank account
- **IFSC Code:** 11-character IFSC code
- **Bank Name:** Name of your bank
- **Branch Name:** Branch name

#### Security
- **Password:** Minimum 8 characters
- **Confirm Password:** Re-enter password

Click "Register NGO" to submit.

### 3. Wait for Verification

After registration:
- Your NGO status will be **PENDING**
- A compliance officer will review your application
- You'll be notified once verified
- You can login even while pending

### 4. Login

1. Go to: **http://localhost:8000/ngo/login**
2. Enter your phone number (with country code)
3. Enter your password
4. Click "Login"

You'll be redirected to your dashboard.

## Dashboard Overview

### Key Metrics
- **Total Donations:** All-time donation amount
- **Total Donors:** Number of unique donors
- **This Month:** Current month's donations
- **Rating:** Your NGO's overall rating

### Recent Activity
- View last 5 donations
- See active campaigns
- Monitor progress

### Quick Actions
- Create Campaign
- Upload Documents
- View Analytics
- API Integration

## Managing Campaigns

### Create a Campaign

1. Go to **Campaigns** page
2. Click "Create Campaign"
3. Fill in details:
   - **Title:** Campaign name
   - **Description:** What the campaign is about
   - **Goal Amount:** Target amount in ₹
   - **End Date:** When campaign ends (optional)
   - **Cause:** Select relevant cause
4. Click "Create Campaign"

### View Campaigns

Filter campaigns by status:
- **All:** View all campaigns
- **Active:** Currently running
- **Completed:** Reached goal or ended
- **Paused:** Temporarily stopped

Each campaign shows:
- Progress bar
- Amount raised vs goal
- Percentage complete
- End date

## Analytics & Reports

### View Analytics

1. Go to **Analytics** page
2. See summary statistics:
   - Total donations
   - Average donation
   - Unique donors
   - Recurring donors

### Filter by Date

1. Select start date
2. Select end date
3. Click "Filter"

### Breakdowns

View donations by:
- **Status:** Completed, Pending, Failed
- **Cause:** Which cause received donations

### Recent Donations Table

See detailed list of recent donations with:
- Date
- Amount
- Type (One-time or Recurring)
- Campaign
- Status

## Upload Documents

### Required Documents

Upload compliance certificates:
- **Section 12A Certificate:** Income tax exemption
- **Section 80G Certificate:** Tax deduction for donors
- **FCRA Registration:** Foreign contribution (if applicable)
- **Registration Certificate:** NGO registration
- **PAN Card:** Organization PAN
- **Bank Statement:** Recent statement
- **Audit Report:** Annual audit

### Upload Process

1. Go to **Documents** page
2. Select document type
3. Choose file (PDF, JPG, or PNG)
4. Click "Upload Document"
5. Wait for success message

**Limits:**
- Maximum file size: 10MB
- Accepted formats: PDF, JPG, PNG

## Profile Management

### View Profile

Your profile shows:
- Basic information
- Contact details
- Verification status
- Rating breakdown
- Bank account details

### Update Profile

(Coming soon - currently via API only)

## Verification Status

### Status Types

- **✓ Verified:** Approved by compliance officer, can accept donations
- **⏳ Pending:** Under review, waiting for verification
- **✗ Rejected:** Application rejected, contact support
- **⚠ Suspended:** Temporarily suspended, contact support

### What to Do

**If Pending:**
- Wait for compliance officer review
- Ensure all documents are uploaded
- Check email for updates

**If Rejected:**
- Contact support for reason
- Fix issues and re-apply

**If Suspended:**
- Contact support immediately
- Review suspension reason
- Take corrective action

## Best Practices

### 1. Keep Information Updated
- Update contact details regularly
- Keep bank account information current
- Upload latest compliance certificates

### 2. Create Meaningful Campaigns
- Clear, descriptive titles
- Detailed descriptions
- Realistic goals
- Appropriate end dates

### 3. Monitor Analytics
- Check dashboard regularly
- Track donation trends
- Identify top causes
- Engage with donors

### 4. Maintain Compliance
- Upload certificates before expiry
- Keep documents up to date
- Respond to compliance requests
- Maintain good rating

## Common Issues

### Can't Login

**Problem:** Login fails

**Solutions:**
1. Check phone number format (include +91)
2. Verify password is correct
3. Ensure NGO is registered
4. Try password reset (if available)

### Dashboard Not Loading

**Problem:** Dashboard shows loading indefinitely

**Solutions:**
1. Refresh the page
2. Clear browser cache
3. Check internet connection
4. Try different browser

### Document Upload Fails

**Problem:** Upload returns error

**Solutions:**
1. Check file size (< 10MB)
2. Verify file format (PDF/JPG/PNG)
3. Try different file
4. Check internet connection

### Campaigns Not Showing

**Problem:** No campaigns visible

**Solutions:**
1. Create a campaign first
2. Check filter settings
3. Refresh the page
4. Check if campaigns exist

## Tips for Success

### 1. Complete Your Profile
- Fill in all details
- Upload all required documents
- Add a good description
- Include website and social media

### 2. Create Engaging Campaigns
- Use clear, compelling titles
- Write detailed descriptions
- Set realistic goals
- Add end dates for urgency

### 3. Stay Active
- Check dashboard regularly
- Respond to donors
- Update campaign progress
- Share success stories

### 4. Build Trust
- Maintain high rating
- Keep documents current
- Be transparent
- Communicate regularly

## Getting Help

### Documentation
- [NGO UI Implementation Summary](NGO_UI_IMPLEMENTATION_SUMMARY.md)
- [API Documentation](http://localhost:8000/docs)
- [Setup Guide](SETUP_GUIDE.md)

### Support
- Check documentation first
- Review troubleshooting section
- Contact platform support
- Report bugs or issues

## Next Steps

1. ✅ Register your NGO
2. ✅ Complete verification
3. ✅ Upload documents
4. ✅ Create first campaign
5. ✅ Monitor analytics
6. ✅ Engage with donors
7. ✅ Maintain compliance

## Quick Reference

### URLs
- **Home:** http://localhost:8000/ngo
- **Register:** http://localhost:8000/ngo/register
- **Login:** http://localhost:8000/ngo/login
- **Dashboard:** http://localhost:8000/ngo/dashboard
- **Campaigns:** http://localhost:8000/ngo/campaigns
- **Analytics:** http://localhost:8000/ngo/analytics
- **Documents:** http://localhost:8000/ngo/documents

### Phone Number Format
- ✓ Correct: +919876543210
- ✗ Wrong: 9876543210
- ✗ Wrong: 919876543210

### PAN Format
- ✓ Correct: ABCDE1234F
- ✗ Wrong: abcde1234f
- ✗ Wrong: ABCDE1234

### File Upload
- **Max Size:** 10MB
- **Formats:** PDF, JPG, PNG
- **Types:** Certificates, documents, reports

## Keyboard Shortcuts

- **Tab:** Navigate between fields
- **Enter:** Submit form
- **Esc:** Close modal
- **Ctrl+R:** Refresh page

## Browser Support

Recommended browsers:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Security Tips

1. **Use Strong Password**
   - Minimum 8 characters
   - Mix of letters, numbers, symbols
   - Don't share with anyone

2. **Keep Credentials Safe**
   - Don't save in browser
   - Don't share login details
   - Logout after use

3. **Verify URLs**
   - Check you're on correct domain
   - Look for HTTPS in production
   - Beware of phishing

4. **Regular Updates**
   - Change password periodically
   - Update contact information
   - Review account activity

## Conclusion

You're now ready to use the NGO Portal! Start by registering your NGO, creating campaigns, and accepting donations. Monitor your analytics to track progress and maintain compliance to build trust with donors.

For detailed information, see the [NGO UI Implementation Summary](NGO_UI_IMPLEMENTATION_SUMMARY.md).

Happy fundraising! 🎉
