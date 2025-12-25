# Database Tables Quick Reference

## 13 Tables Overview

### Core Tables (5)

1. **donors** - Donor accounts with encrypted PII
   - 15 columns | Encrypted: PAN, Aadhaar, email, phone
   - Privacy settings, language preferences
   
2. **ngos** - NGO organizations with ratings
   - 28 columns | Ratings, compliance, verification status
   - QR codes and VPAs for fraud detection
   
3. **donations** - One-time donation transactions
   - 18 columns | Payment tracking, receipts, status
   - Links to donors, NGOs, campaigns
   
4. **recurring_donations** - Recurring donation configs
   - 16 columns | Advanced scheduling, Hindu calendar
   - Supports 4 scheduling types, 2 calendar systems
   
5. **scheduled_donations** - Future-dated one-time donations
   - 12 columns | Scheduled execution, calendar system
   - Converts to donation on scheduled date

### Campaign & Receipts (2)

6. **campaigns** - Time-limited fundraising
   - 12 columns | Target tracking, date ranges
   
7. **receipts** - Tax-compliant 80G receipts
   - 18 columns | Multi-language, financial year tracking

### Fraud & Security (2)

8. **fraud_alerts** - Fraud detection events
   - 16 columns | QR/VPA verification, impersonation detection
   
9. **audit_logs** - Immutable compliance logs
   - 10 columns | All sensitive operations tracked

### Ratings (1)

10. **rating_history** - NGO rating changes over time
    - 9 columns | Historical tracking of all rating components

### API Integration (3)

11. **api_keys** - NGO API access keys
    - 13 columns | Rate limiting, expiration, usage tracking
    
12. **webhooks** - Webhook endpoint configs
    - 12 columns | Event subscriptions, retry logic
    
13. **webhook_deliveries** - Webhook delivery logs
    - 10 columns | Attempt tracking, response logging

---

## Key Statistics

- **Total Tables**: 13
- **Total Columns**: ~180
- **Encrypted Fields**: 4 (in donors)
- **JSON Fields**: 12
- **Enum Types**: 15
- **Foreign Keys**: 20+
- **Indexes**: 40+

---

## Relationships Summary

```
donors (1:M) → donations, recurring_donations, scheduled_donations, receipts
ngos (1:M) → donations, recurring_donations, scheduled_donations, campaigns, receipts, api_keys, webhooks, rating_history
campaigns (1:M) → donations, recurring_donations, scheduled_donations
recurring_donations (1:M) → donations
donations (1:1) → receipts
webhooks (1:M) → webhook_deliveries
scheduled_donations (1:1) → donations (after processing)
```

---

## Scheduling Features

### Recurring Donations Support

**Frequencies**: monthly, quarterly, yearly

**Scheduling Types**:
1. **simple** - Basic frequency-based (e.g., every month on same date)
2. **day_of_month** - Specific day(s) of month (e.g., 1st and 15th)
3. **day_of_week** - Specific day(s) of week (e.g., every Monday and Friday)
4. **specific_dates** - Specific date(s) in year (e.g., Jan 1, Dec 25)

**Calendar Systems**:
- **gregorian** - Standard Gregorian calendar
- **hindu** - Hindu lunar calendar (Panchang)

**Scheduling Config Examples**:

```json
// Day of month: 1st and 15th
{
  "days_of_month": [1, 15]
}

// Specific dates: New Year and Christmas
{
  "specific_dates": [
    {"month": 1, "day": 1},
    {"month": 12, "day": 25}
  ]
}

// Hindu dates: Chaitra 15 and Ashwin 10
{
  "hindu_dates": [
    {"month": 1, "day": 15},
    {"month": 9, "day": 10}
  ]
}
```

---

## Security Features

### Encryption
- **PII Fields**: Fernet symmetric encryption
- **Passwords**: Bcrypt hashing
- **API Keys**: SHA-256 hashing

### Audit Trail
- All sensitive operations logged in `audit_logs`
- Immutable records (no updates)
- Includes IP address and user agent

### Privacy
- Donor PII encrypted at rest
- Privacy settings per donor
- Anonymous donation support

---

## Fraud Detection

### Registered Identifiers
- NGOs register official QR codes in `ngos.official_qr_codes`
- NGOs register official VPAs in `ngos.official_vpas`

### Fraud Alerts
- Invalid QR code detection
- Invalid VPA detection
- Impersonation detection
- Similarity analysis

---

## Compliance Features

### Tax Compliance
- Section 80G receipt generation
- Section 12A tracking
- Financial year tracking
- Multi-language receipts

### NGO Verification
- Multi-stage verification workflow
- Status: pending → approved/rejected/suspended
- Verification audit trail

### Rating System
- 5 rating components (overall, compliance, efficiency, transparency, legal)
- Historical tracking in `rating_history`
- Automatic recalculation

---

## API Integration

### API Keys
- Hashed storage
- Rate limiting (per minute/hour)
- Expiration support
- Usage tracking

### Webhooks
- Event subscriptions
- HMAC signature verification
- Automatic retry with exponential backoff
- Delivery logging

**Supported Events**:
- donation.created
- donation.completed
- donation.failed
- donation.refunded
- recurring_payment.processed
- recurring_payment.failed

---

## Common Queries

### Active Recurring Donations Due Today
```python
RecurringDonation.query.filter(
    RecurringDonation.status == 'active',
    RecurringDonation.next_payment_date == date.today()
).all()
```

### Donor Donation History
```python
Donation.query.filter(
    Donation.donor_id == donor_id,
    Donation.status == 'completed'
).order_by(Donation.created_at.desc()).all()
```

### Search Approved NGOs
```python
NGO.query.filter(
    NGO.status == 'approved',
    NGO.city == city
).order_by(NGO.rating_overall.desc()).all()
```

### Pending Fraud Alerts
```python
FraudAlert.query.filter(
    FraudAlert.status == 'active'
).order_by(FraudAlert.created_at.desc()).all()
```

---

## Migration Files

Located in `alembic/versions/`:
1. Initial schema
2. Campaigns
3. Receipts
4. Fraud detection
5. Rating system
6. Audit logs
7. API integration
8. **008_add_scheduling_features.py** - Recurring & scheduled donations

---

## For More Details

See `DATABASE_SCHEMA.md` for:
- Complete column definitions
- All enum values
- Detailed relationships
- Index specifications
- Security best practices
- Performance considerations
- Query examples
