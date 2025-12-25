# Why Donations Get Stuck in PENDING Status

## Overview

Donations in the system go through a two-step process:
1. **Initiation** - Creates donation record (PENDING status)
2. **Confirmation** - Payment gateway confirms payment (COMPLETED status)

When step 2 doesn't happen, donations remain PENDING indefinitely.

## The Payment Flow

### Step 1: Donation Initiation
```
User clicks "Donate" → POST /api/donations/one-time
  ↓
Creates Donation record (status = PENDING)
  ↓
Creates payment gateway order
  ↓
Returns payment session to frontend
  ↓
Frontend redirects to payment gateway
```

**Code Location:** `src/services/payment_service.py` - `initiate_payment()`

```python
donation = Donation(
    id=donation_id,
    transaction_id=transaction_id,
    donor_id=donor_id,
    ngo_id=ngo_id,
    amount=amount,
    status=DonationStatus.PENDING,  # ← Starts as PENDING
    ...
)
```

### Step 2: Payment Confirmation
```
User completes payment on gateway
  ↓
Gateway redirects back with payment details
  ↓
Frontend calls POST /api/payments/confirm
  ↓
Backend verifies payment signature
  ↓
Updates donation status to COMPLETED
  ↓
Auto-generates receipt
```

**Code Location:** `src/services/payment_service.py` - `process_payment()`

```python
# Update donation status
donation.status = DonationStatus.COMPLETED  # ← Changes to COMPLETED
donation.completed_at = datetime.utcnow().date()
db.commit()

# Auto-generate receipt
receipt_service.generate_receipt(donation.transaction_id)
```

## Why Donations Stay PENDING

### 1. User Abandonment (Most Common)
**What happens:**
- User initiates donation
- Gets redirected to payment gateway
- Closes browser/tab before completing payment
- Changes mind and doesn't proceed

**Result:** Donation created but never completed

### 2. Payment Gateway Errors
**What happens:**
- Payment gateway page fails to load
- Gateway returns error
- Network timeout
- Gateway maintenance

**Result:** User can't complete payment

### 3. Testing Without Real Payment
**What happens:**
- Developer/tester creates donation
- Doesn't go through actual payment flow
- Just tests the initiation step

**Result:** Test donations stuck in PENDING

### 4. Webhook Failures
**What happens:**
- Payment completed on gateway
- Gateway tries to send webhook
- Webhook endpoint down/unreachable
- Webhook signature verification fails

**Result:** Payment succeeded but donation not updated

### 5. Frontend Errors
**What happens:**
- Payment completed on gateway
- Frontend fails to call `/api/payments/confirm`
- JavaScript error
- Network error on callback

**Result:** Payment succeeded but backend not notified

## Impact of PENDING Donations

### For Donors
- ❌ No receipt generated
- ❌ Donation doesn't appear in dashboard
- ❌ Can't download receipt
- ❌ Confusing user experience

### For NGOs
- ❌ Don't see the donation
- ❌ Can't track actual donations
- ❌ Analytics incorrect

### For System
- ❌ Database cluttered with incomplete records
- ❌ Misleading statistics
- ❌ Potential duplicate donations

## Detection

### Find PENDING Donations
```python
from src.models.donation import Donation, DonationStatus
from datetime import datetime, timedelta

# Find old pending donations (>24 hours)
old_pending = db.query(Donation).filter(
    Donation.status == DonationStatus.PENDING,
    Donation.created_at < datetime.utcnow() - timedelta(hours=24)
).all()

print(f"Found {len(old_pending)} stale pending donations")
```

### Check Specific Donor
```python
# Find pending donations for a donor
pending = db.query(Donation).filter(
    Donation.donor_id == donor_id,
    Donation.status == DonationStatus.PENDING
).all()

for donation in pending:
    print(f"₹{donation.amount} - {donation.created_at}")
```

## Solutions

### 1. Automatic Cleanup Job
Create a cron job to handle stale PENDING donations:

```python
# cleanup_pending_donations.py
from datetime import datetime, timedelta

def cleanup_stale_donations():
    """Mark old pending donations as FAILED"""
    cutoff = datetime.utcnow() - timedelta(hours=24)
    
    stale_donations = db.query(Donation).filter(
        Donation.status == DonationStatus.PENDING,
        Donation.created_at < cutoff
    ).all()
    
    for donation in stale_donations:
        donation.status = DonationStatus.FAILED
        donation.payment_metadata["failure_reason"] = "Payment timeout"
        
    db.commit()
    logger.info(f"Marked {len(stale_donations)} donations as FAILED")
```

**Schedule:** Run every hour

### 2. Payment Status Polling
Add frontend polling to check payment status:

```javascript
// After initiating payment
function pollPaymentStatus(donationId) {
    const interval = setInterval(async () => {
        const donation = await api.getDonation(donationId);
        
        if (donation.status === 'completed') {
            clearInterval(interval);
            showSuccess("Payment completed!");
            redirectToDashboard();
        } else if (donation.status === 'failed') {
            clearInterval(interval);
            showError("Payment failed");
        }
    }, 3000); // Check every 3 seconds
    
    // Stop after 5 minutes
    setTimeout(() => clearInterval(interval), 300000);
}
```

### 3. Webhook Retry Logic
Implement retry for failed webhooks:

```python
# In payment gateway webhook handler
@router.post("/webhook/{gateway}")
def payment_webhook(gateway: str, payload: dict):
    try:
        PaymentService.handle_webhook(db, gateway, payload)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Webhook failed: {e}")
        # Queue for retry
        retry_queue.add({
            "gateway": gateway,
            "payload": payload,
            "attempt": 1,
            "next_retry": datetime.utcnow() + timedelta(minutes=5)
        })
        return {"status": "queued_for_retry"}
```

### 4. Manual Completion Tool
Create admin tool to manually complete donations:

```python
# admin_complete_donation.py
def manually_complete_donation(donation_id: str, admin_id: str):
    """Manually mark donation as completed (admin only)"""
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    
    if not donation:
        raise ValueError("Donation not found")
    
    if donation.status != DonationStatus.PENDING:
        raise ValueError("Only pending donations can be completed")
    
    # Update status
    donation.status = DonationStatus.COMPLETED
    donation.completed_at = datetime.utcnow().date()
    donation.payment_metadata["manually_completed"] = True
    donation.payment_metadata["completed_by_admin"] = admin_id
    
    db.commit()
    
    # Generate receipt
    receipt_service.generate_receipt(donation.transaction_id)
    
    logger.info(f"Donation {donation_id} manually completed by admin {admin_id}")
```

### 5. Payment Timeout Handling
Add timeout to payment sessions:

```python
# In PaymentService
SESSION_EXPIRY_SECONDS = 1800  # 30 minutes

# Store expiry in session
session_data = {
    "session_id": session_id,
    "donation_id": donation_id,
    "expires_at": (datetime.utcnow() + timedelta(seconds=SESSION_EXPIRY_SECONDS)).isoformat()
}

# Check expiry before processing
if datetime.fromisoformat(session_data["expires_at"]) < datetime.utcnow():
    donation.status = DonationStatus.FAILED
    donation.payment_metadata["failure_reason"] = "Session expired"
    db.commit()
    raise HTTPException(status_code=400, detail="Payment session expired")
```

### 6. User Notification
Send email/SMS for incomplete donations:

```python
# Send reminder after 1 hour
def send_incomplete_donation_reminder(donation_id: str):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    
    if donation.status == DonationStatus.PENDING:
        donor = db.query(Donor).filter(Donor.id == donation.donor_id).first()
        
        # Send email
        send_email(
            to=donor.email,
            subject="Complete Your Donation",
            body=f"You started a donation of ₹{donation.amount}. Click here to complete: {payment_link}"
        )
```

## Best Practices

### For Development
1. **Always test full payment flow** - Don't just test initiation
2. **Use test payment gateway** - Razorpay/Stripe test mode
3. **Clean up test data** - Mark test donations clearly
4. **Monitor PENDING donations** - Set up alerts

### For Production
1. **Implement webhook retry** - Don't rely on single webhook attempt
2. **Add payment polling** - Frontend should poll status
3. **Set up monitoring** - Alert on high PENDING count
4. **Regular cleanup** - Auto-fail old PENDING donations
5. **Admin tools** - Allow manual completion when needed

### For Users
1. **Clear instructions** - Tell users to complete payment
2. **Progress indicators** - Show payment flow steps
3. **Timeout warnings** - Warn before session expires
4. **Retry options** - Allow users to retry failed payments

## Monitoring Queries

### Dashboard Metrics
```sql
-- Count by status
SELECT status, COUNT(*) as count, SUM(amount) as total_amount
FROM donations
GROUP BY status;

-- Old pending donations
SELECT COUNT(*) as stale_pending
FROM donations
WHERE status = 'PENDING'
AND created_at < NOW() - INTERVAL '24 hours';

-- Completion rate
SELECT 
    COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END) * 100.0 / COUNT(*) as completion_rate
FROM donations
WHERE created_at > NOW() - INTERVAL '7 days';
```

### Alerts
Set up alerts for:
- PENDING donations > 24 hours old
- Completion rate < 80%
- Sudden spike in FAILED donations
- Webhook failures

## Summary

**Why Kuttu's donations were PENDING:**
- Kuttu initiated donations (step 1)
- Never completed payment through gateway (step 2)
- Donations stuck in PENDING status
- No receipts generated

**The fix:**
- Manually updated status to COMPLETED
- Generated receipts
- Now visible in receipts page

**Prevention:**
- Implement automatic cleanup
- Add payment status polling
- Set up webhook retry
- Monitor PENDING donations
- Provide admin tools for manual completion

**Key Takeaway:**
PENDING status is normal and expected during payment flow. The issue is when donations stay PENDING for too long (>30 minutes), indicating the payment flow was never completed.
