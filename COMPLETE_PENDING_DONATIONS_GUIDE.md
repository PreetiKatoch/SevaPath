# Complete Pending Donations - User Guide

## Overview

The `complete_pending_donations.py` script is a utility tool to manually complete pending donations and generate receipts. This is useful when donations get stuck in PENDING status due to payment flow interruptions.

## When to Use This Script

Use this script when:
- Donor reports missing receipt for completed payment
- Donations stuck in PENDING status for >24 hours
- Payment gateway webhook failed
- Testing donations need to be marked complete
- Manual intervention required by admin

## Usage Modes

### 1. Interactive Mode (Recommended for Beginners)

Simply run the script without arguments:

```bash
python complete_pending_donations.py
```

You'll see a menu:
```
Choose an option:
  1. Complete donations for specific donor (by email/phone/name)
  2. Complete specific donation (by donation ID)
  3. Complete ALL pending donations (admin mode)
  4. Exit
```

### 2. Command Line Mode (Quick Access)

#### Complete by Donor Email
```bash
python complete_pending_donations.py --email kuttu@gmail.com
```

#### Complete by Donor Phone
```bash
python complete_pending_donations.py --phone +919876543210
```

#### Complete by Donor Name
```bash
python complete_pending_donations.py --name kuttu
```

#### Complete by Donor ID
```bash
python complete_pending_donations.py --donor-id dd6230dd-333c-4404-8ad6-5437187a2eeb
```

#### Complete Specific Donation
```bash
python complete_pending_donations.py --donation-id fa8445ed-39bd-48fe-ac49-c9b79f752ac8
```

#### Complete ALL Pending Donations (Admin Only)
```bash
python complete_pending_donations.py --all
```

**⚠️ WARNING:** The `--all` flag will complete ALL pending donations in the system. Use with caution!

## What the Script Does

For each pending donation, the script:

1. ✅ **Updates Status** - Changes from PENDING → COMPLETED
2. ✅ **Sets Timestamp** - Records completion time
3. ✅ **Generates Receipt** - Creates Section 80G compliant receipt
4. ✅ **Links Receipt** - Associates receipt with donation
5. ✅ **Creates PDF** - Generates downloadable receipt PDF

## Output Example

### Successful Completion
```
================================================================================
COMPLETE PENDING DONATIONS
================================================================================

Mode: Complete pending donations for donor 'kuttu@gmail.com'
✓ Found donor: kuttu (kuttu@gmail.com)

✓ Found 2 pending donation(s)

Processing donation:
  ID: fa8445ed-39bd-48fe-ac49-c9b79f752ac8
  Amount: ₹2100
  Transaction ID: TXNF4AA483E6680
  Current Status: DonationStatus.PENDING
  ✓ Status updated to COMPLETED
  ✓ Receipt generated: d9a9b170-1e6e-4ae1-9def-b5c35608083b
     Amount: ₹2100.0
     Date: 2025-12-18
     Financial Year: 2025-26

Processing donation:
  ID: a3aebda1-bbf7-454c-a405-b526268f2dec
  Amount: ₹1100
  Transaction ID: TXNC9E36E387785
  Current Status: DonationStatus.PENDING
  ✓ Status updated to COMPLETED
  ✓ Receipt generated: d41e6a02-7f3f-41b1-a4cd-5b57baaefb03
     Amount: ₹1100.0
     Date: 2025-12-18
     Financial Year: 2025-26

================================================================================
SUMMARY
================================================================================
Donor: kuttu (kuttu@gmail.com)
Total Processed: 2
Successfully Completed: 2
Failed: 0

✓ Donations completed and receipts generated!

Donors can now:
  1. Login at http://localhost:8000/login
  2. View receipts at http://localhost:8000/receipts
  3. View dashboard at http://localhost:8000/dashboard
================================================================================
```

### No Pending Donations
```
Mode: Complete pending donations for donor 'kuttu@gmail.com'
✓ Found donor: kuttu (kuttu@gmail.com)

✓ No pending donations found
```

### Donor Not Found
```
Mode: Complete pending donations for donor 'unknown@example.com'
✗ Donor not found with search term: unknown@example.com

Tip: Try searching by:
  - Email: kuttu@gmail.com
  - Phone: +919876543210
  - Name: kuttu
  - Donor ID: dd6230dd-333c-4404-8ad6-5437187a2eeb
```

## Search Capabilities

The script can find donors by:

### 1. Email (Partial Match)
```bash
python complete_pending_donations.py --email kuttu
# Finds: kuttu@gmail.com
```

### 2. Phone Number (Exact Match)
```bash
python complete_pending_donations.py --phone +919876543210
```

### 3. Name (Partial Match, Case Insensitive)
```bash
python complete_pending_donations.py --name kuttu
# Finds: Kuttu, KUTTU, kuttu, etc.
```

### 4. Donor ID (Exact Match)
```bash
python complete_pending_donations.py --donor-id dd6230dd-333c-4404-8ad6-5437187a2eeb
```

## Common Use Cases

### Case 1: Donor Reports Missing Receipt
**Scenario:** Donor says "I paid ₹2100 but don't see receipt"

**Steps:**
1. Run script with donor's email:
   ```bash
   python complete_pending_donations.py --email donor@example.com
   ```

2. Script completes pending donations and generates receipts

3. Inform donor to refresh receipts page

### Case 2: Testing Donations
**Scenario:** Created test donations that need receipts

**Steps:**
1. Run script with test donor email:
   ```bash
   python complete_pending_donations.py --email testdonor1@example.com
   ```

2. All pending test donations completed

### Case 3: Webhook Failure
**Scenario:** Payment gateway webhook failed, payment succeeded but donation not updated

**Steps:**
1. Verify payment succeeded in gateway dashboard
2. Get donation ID from database
3. Run script:
   ```bash
   python complete_pending_donations.py --donation-id <donation_id>
   ```

### Case 4: Bulk Cleanup
**Scenario:** Multiple donors have pending donations from yesterday

**Steps:**
1. Run for each donor:
   ```bash
   python complete_pending_donations.py --email donor1@example.com
   python complete_pending_donations.py --email donor2@example.com
   ```

2. Or use admin mode (careful!):
   ```bash
   python complete_pending_donations.py --all
   ```

## Safety Features

### 1. Status Check
- Only completes donations in PENDING status
- Skips donations already COMPLETED or FAILED
- Prevents duplicate processing

### 2. Confirmation for Bulk Operations
- `--all` flag requires typing "YES" to confirm
- Prevents accidental bulk completion

### 3. Error Handling
- Continues processing even if one donation fails
- Shows detailed error messages
- Rolls back failed transactions

### 4. Audit Trail
- All completions logged in database
- Timestamps recorded
- Can track who completed what

## Troubleshooting

### Issue: "Donor not found"
**Solution:** 
- Check spelling of email/name
- Try different search terms (email, phone, name)
- Use `find_donor_by_email.py` to search first

### Issue: "No pending donations found"
**Solution:**
- Donations may already be completed
- Check with `quick_check_kuttu.py` (modify for any donor)
- Verify donor has made donations

### Issue: "Receipt generation failed"
**Solution:**
- Check NGO exists and has valid details
- Verify donor has PAN and Aadhaar
- Check storage directory permissions
- Review error message for specific issue

### Issue: "Database error"
**Solution:**
- Ensure database is running
- Check database connection settings
- Verify no other process is locking records

## Best Practices

### For Admins
1. **Verify First** - Check donation status before running script
2. **One at a Time** - Complete donations for one donor at a time
3. **Document** - Keep record of manual completions
4. **Communicate** - Inform donor when their donation is completed
5. **Investigate** - Find out why donation was pending

### For Developers
1. **Test Mode** - Use test donors for testing
2. **Backup** - Backup database before bulk operations
3. **Monitor** - Check logs after running script
4. **Cleanup** - Mark test donations clearly

### For Support Team
1. **Confirm Payment** - Verify payment actually succeeded before completing
2. **Check Gateway** - Look at payment gateway dashboard
3. **Get Details** - Ask donor for transaction ID, amount, date
4. **Follow Up** - Confirm donor can see receipt after completion

## Integration with Other Scripts

### 1. Check Before Completing
```bash
# First, check donor's donations
python quick_check_kuttu.py  # (modify for any donor)

# Then complete if needed
python complete_pending_donations.py --email donor@example.com
```

### 2. Find Donor First
```bash
# Search for donor
python find_donor_by_email.py donor@example.com

# Complete their donations
python complete_pending_donations.py --email donor@example.com
```

### 3. Verify After Completion
```bash
# Complete donations
python complete_pending_donations.py --email donor@example.com

# Verify receipts created
python quick_check_kuttu.py  # (modify for any donor)
```

## Automation

### Scheduled Cleanup (Cron Job)
Create a cron job to auto-complete old pending donations:

```bash
# Run every hour to complete donations pending >24 hours
0 * * * * cd /path/to/project && python auto_complete_old_pending.py
```

Create `auto_complete_old_pending.py`:
```python
from datetime import datetime, timedelta
from src.database import SessionLocal
from src.models.donation import Donation, DonationStatus

db = SessionLocal()

# Find donations pending >24 hours
cutoff = datetime.utcnow() - timedelta(hours=24)
old_pending = db.query(Donation).filter(
    Donation.status == DonationStatus.PENDING,
    Donation.created_at < cutoff
).all()

# Complete each one
for donation in old_pending:
    # Run completion logic
    pass
```

## Security Considerations

### Access Control
- Script should only be run by admins
- Requires database access
- Can modify financial records

### Audit Logging
- All completions are logged
- Includes timestamp and user
- Can be reviewed later

### Validation
- Verifies donation exists
- Checks current status
- Prevents invalid state transitions

## Related Files

- `complete_pending_donations.py` - Main script (this tool)
- `quick_check_kuttu.py` - Check donor donations
- `find_donor_by_email.py` - Search for donors
- `check_kuttu_donation.py` - Detailed donation diagnostics
- `PENDING_DONATIONS_EXPLANATION.md` - Why donations stay pending

## Support

If you encounter issues:
1. Check error message carefully
2. Review troubleshooting section
3. Verify database connectivity
4. Check server logs
5. Contact development team

## Summary

The `complete_pending_donations.py` script is a powerful tool for manually completing pending donations and generating receipts. Use it responsibly and always verify payment actually succeeded before completing donations.

**Key Points:**
- ✅ Works for any donor (not just Kuttu)
- ✅ Multiple search options (email, phone, name, ID)
- ✅ Interactive and command-line modes
- ✅ Safe with confirmation prompts
- ✅ Detailed output and error handling
- ✅ Generates receipts automatically
