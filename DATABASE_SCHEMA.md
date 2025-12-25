# Database Schema Documentation

## Overview

The NGO Donation Platform uses SQLite/PostgreSQL with SQLAlchemy ORM. The database consists of 13 main tables organized into logical domains.

---

## Table Summary

| # | Table Name | Purpose | Key Features |
|---|------------|---------|--------------|
| 1 | `donors` | Donor accounts and profiles | Encrypted PII, privacy settings |
| 2 | `ngos` | NGO organizations | Ratings, compliance, verification |
| 3 | `donations` | One-time donation transactions | Payment tracking, receipts |
| 4 | `recurring_donations` | Recurring donation configurations | Advanced scheduling, Hindu calendar |
| 5 | `scheduled_donations` | One-time scheduled donations | Future-dated donations |
| 6 | `campaigns` | Fundraising campaigns | Time-limited, target-based |
| 7 | `receipts` | Tax-compliant receipts | 80G compliance, multi-language |
| 8 | `fraud_alerts` | Fraud detection events | QR/VPA verification |
| 9 | `rating_history` | NGO rating changes over time | Historical tracking |
| 10 | `audit_logs` | Compliance and security logs | Immutable audit trail |
| 11 | `api_keys` | NGO API integration keys | Rate limiting, expiration |
| 12 | `webhooks` | Webhook configurations | Real-time notifications |
| 13 | `webhook_deliveries` | Webhook delivery logs | Retry tracking |

---

## Detailed Schema

### 1. Donors Table

**Table:** `donors`

**Purpose:** Store donor account information with encrypted PII fields

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `pan_encrypted` | String(500) | NOT NULL, UNIQUE | Encrypted PAN number |
| `aadhaar_encrypted` | String(500) | NOT NULL, UNIQUE | Encrypted Aadhaar number |
| `email_encrypted` | String(500) | NOT NULL | Encrypted email |
| `phone_number_encrypted` | String(500) | NOT NULL | Encrypted phone number |
| `name` | String(200) | NOT NULL | Donor name (not encrypted) |
| `address` | String(500) | | Physical address |
| `share_contact_with_ngos` | Boolean | NOT NULL, DEFAULT FALSE | Privacy setting |
| `share_contact_with_third_parties` | Boolean | NOT NULL, DEFAULT FALSE | Privacy setting |
| `allow_marketing_communications` | Boolean | NOT NULL, DEFAULT FALSE | Privacy setting |
| `preferred_language` | Enum | NOT NULL, DEFAULT 'en' | UI language preference |
| `password_hash` | String(255) | NOT NULL | Hashed password |
| `is_active` | Boolean | NOT NULL, DEFAULT FALSE | Account active status |
| `is_verified` | Boolean | NOT NULL, DEFAULT FALSE | Email/phone verified |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `LanguageEnum`: en, hi, ta, te, bn, mr, gu, kn, ml, pa

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE on `pan_encrypted`, `aadhaar_encrypted`

**Relationships:**
- One-to-Many with `donations`
- One-to-Many with `recurring_donations`

**Security Features:**
- PII fields encrypted at rest using Fernet encryption
- Properties for transparent encryption/decryption
- Password hashed with bcrypt

---

### 2. NGOs Table

**Table:** `ngos`

**Purpose:** Store NGO organization information, ratings, and compliance data

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `registration_number` | String(100) | NOT NULL, UNIQUE | Government registration number |
| `pan` | String(20) | NOT NULL, UNIQUE | PAN number |
| `name` | String(300) | NOT NULL, INDEXED | NGO name |
| `description` | String(2000) | | Mission/description |
| `address` | String(500) | | Physical address |
| `city` | String(100) | NOT NULL, INDEXED | City |
| `state` | String(100) | NOT NULL, INDEXED | State |
| `phone_number` | String(20) | NOT NULL | Contact phone |
| `email` | String(255) | | Contact email |
| `website` | String(255) | | Website URL |
| `password_hash` | String(255) | | Hashed password (nullable) |
| `is_active` | Boolean | NOT NULL, DEFAULT TRUE | Account active status |
| `causes` | JSON | NOT NULL | Array of cause categories |
| `bank_account` | JSON | NOT NULL | Bank account details |
| `rating_overall` | Float | DEFAULT 0.0 | Overall rating (0-5) |
| `rating_compliance` | Float | DEFAULT 0.0 | Compliance rating |
| `rating_efficiency` | Float | DEFAULT 0.0 | Efficiency rating |
| `rating_transparency` | Float | DEFAULT 0.0 | Transparency rating |
| `rating_legal_history` | Float | DEFAULT 0.0 | Legal history rating |
| `rating_last_updated` | Date | | Last rating calculation date |
| `compliance_certificates` | JSON | DEFAULT [] | Array of certificates |
| `legal_disputes` | JSON | DEFAULT [] | Array of legal disputes |
| `status` | Enum | NOT NULL, DEFAULT 'pending', INDEXED | Verification status |
| `verified_at` | Date | | Verification date |
| `verified_by` | String(36) | | Verifier user ID |
| `official_qr_codes` | JSON | DEFAULT [] | Registered QR codes |
| `official_vpas` | JSON | DEFAULT [] | Registered VPA addresses |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `NGOStatus`: pending, approved, rejected, suspended
- `CertificateType`: section_12a, section_80g, fcra

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE on `registration_number`, `pan`
- INDEX on `name`, `city`, `state`, `status`

**Relationships:**
- One-to-Many with `campaigns`
- One-to-Many with `donations`
- One-to-Many with `api_keys`
- One-to-Many with `webhooks`

---

### 3. Donations Table

**Table:** `donations`

**Purpose:** Store one-time donation transactions

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `transaction_id` | String(100) | NOT NULL, UNIQUE, INDEXED | Unique transaction ID |
| `donor_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to donors |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `campaign_id` | String(36) | FOREIGN KEY, INDEXED | Reference to campaigns (optional) |
| `recurring_donation_id` | String(36) | FOREIGN KEY | Reference to recurring_donations (optional) |
| `amount` | Float | NOT NULL | Donation amount |
| `currency` | String(3) | NOT NULL, DEFAULT 'INR' | Currency code |
| `payment_method` | Enum | NOT NULL | Payment method used |
| `payment_gateway` | String(50) | NOT NULL | Payment gateway name |
| `payment_gateway_transaction_id` | String(100) | | Gateway transaction ID |
| `status` | Enum | NOT NULL, DEFAULT 'pending', INDEXED | Transaction status |
| `receipt_id` | String(36) | FOREIGN KEY | Reference to receipts |
| `is_recurring` | Boolean | NOT NULL, DEFAULT FALSE | Part of recurring donation |
| `is_anonymous` | Boolean | NOT NULL, DEFAULT FALSE | Anonymous donation flag |
| `payment_metadata` | JSON | DEFAULT {} | Additional payment data |
| `completed_at` | Date | | Completion timestamp |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `PaymentMethod`: google_pay, paytm, amazon_pay, upi_vpa, credit_card, debit_card, net_banking
- `DonationStatus`: pending, processing, completed, failed, refunded, cancelled

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE on `transaction_id`
- INDEX on `donor_id`, `ngo_id`, `campaign_id`, `status`

**Relationships:**
- Many-to-One with `donors`
- Many-to-One with `ngos`
- Many-to-One with `campaigns`
- Many-to-One with `recurring_donations`
- One-to-One with `receipts`

---

### 4. Recurring Donations Table

**Table:** `recurring_donations`

**Purpose:** Store recurring donation configurations with advanced scheduling

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `donor_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to donors |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `campaign_id` | String(36) | FOREIGN KEY | Reference to campaigns (optional) |
| `amount` | Float | NOT NULL | Recurring amount |
| `currency` | String(3) | NOT NULL, DEFAULT 'INR' | Currency code |
| `frequency` | Enum | NOT NULL | Donation frequency |
| `next_payment_date` | Date | NOT NULL, INDEXED | Next scheduled payment |
| `last_payment_date` | Date | | Last processed payment |
| `scheduling_type` | String(20) | NOT NULL, DEFAULT 'simple' | Scheduling pattern type |
| `calendar_system` | String(20) | NOT NULL, DEFAULT 'gregorian' | Calendar system |
| `scheduling_config` | JSON | DEFAULT {} | Advanced scheduling configuration |
| `status` | Enum | NOT NULL, DEFAULT 'active', INDEXED | Recurring status |
| `failure_count` | Float | NOT NULL, DEFAULT 0 | Failed payment attempts |
| `payment_method` | Enum | NOT NULL | Payment method |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `RecurringFrequency`: monthly, quarterly, yearly
- `RecurringStatus`: active, paused, cancelled, failed
- `SchedulingType`: simple, day_of_month, day_of_week, specific_dates, one_time
- `CalendarSystem`: gregorian, hindu

**Scheduling Config JSON Structure:**
```json
{
  "days_of_month": [1, 15],           // For day_of_month scheduling
  "days_of_week": [1, 5],             // For day_of_week scheduling (1=Mon, 7=Sun)
  "specific_dates": [                 // For specific_dates scheduling (Gregorian)
    {"month": 1, "day": 1},
    {"month": 12, "day": 25}
  ],
  "hindu_dates": [                    // For specific_dates scheduling (Hindu)
    {"month": 1, "day": 15},
    {"month": 9, "day": 10}
  ]
}
```

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `donor_id`, `ngo_id`, `next_payment_date`, `status`

**Relationships:**
- Many-to-One with `donors`
- Many-to-One with `ngos`
- Many-to-One with `campaigns`
- One-to-Many with `donations`

---

### 5. Scheduled Donations Table

**Table:** `scheduled_donations`

**Purpose:** Store one-time donations scheduled for future dates

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `donor_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to donors |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `campaign_id` | String(36) | FOREIGN KEY | Reference to campaigns (optional) |
| `amount` | Float | NOT NULL | Donation amount |
| `currency` | String(3) | NOT NULL, DEFAULT 'INR' | Currency code |
| `payment_method` | Enum | NOT NULL | Payment method |
| `scheduled_date` | Date | NOT NULL, INDEXED | Scheduled execution date |
| `calendar_system` | String(20) | NOT NULL, DEFAULT 'gregorian' | Calendar system used |
| `status` | String(20) | NOT NULL, DEFAULT 'scheduled', INDEXED | Scheduled donation status |
| `donation_id` | String(36) | FOREIGN KEY | Created donation after processing |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `ScheduledDonationStatus`: scheduled, processed, cancelled, failed

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `donor_id`, `ngo_id`, `scheduled_date`, `status`

**Relationships:**
- Many-to-One with `donors`
- Many-to-One with `ngos`
- Many-to-One with `campaigns`
- One-to-One with `donations` (after processing)

---

### 6. Campaigns Table

**Table:** `campaigns`

**Purpose:** Store time-limited fundraising campaigns

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `name` | String(300) | NOT NULL | Campaign name |
| `description` | String(2000) | | Campaign description |
| `cause` | String(100) | NOT NULL, INDEXED | Primary cause category |
| `target_amount` | Float | NOT NULL | Fundraising target |
| `current_amount` | Float | NOT NULL, DEFAULT 0.0 | Amount raised so far |
| `start_date` | Date | NOT NULL | Campaign start date |
| `end_date` | Date | NOT NULL, INDEXED | Campaign end date |
| `status` | Enum | NOT NULL, DEFAULT 'active', INDEXED | Campaign status |
| `receipt_template_id` | String(36) | | Custom receipt template |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `CampaignStatus`: active, completed, cancelled

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `ngo_id`, `cause`, `end_date`, `status`

**Relationships:**
- Many-to-One with `ngos`
- One-to-Many with `donations`

---

### 7. Receipts Table

**Table:** `receipts`

**Purpose:** Store tax-compliant donation receipts (Section 80G)

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `transaction_id` | String(100) | NOT NULL, UNIQUE, INDEXED | Reference to donation |
| `donor_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to donors |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `donor_pan` | String(20) | NOT NULL | Donor PAN (for tax) |
| `donor_name` | String(200) | NOT NULL | Donor name |
| `ngo_name` | String(300) | NOT NULL | NGO name |
| `ngo_registration` | String(100) | NOT NULL | NGO registration number |
| `section_80g_number` | String(100) | | 80G certificate number |
| `section_12a_number` | String(100) | | 12A certificate number |
| `amount` | Float | NOT NULL | Donation amount |
| `currency` | String(3) | NOT NULL, DEFAULT 'INR' | Currency code |
| `donation_date` | Date | NOT NULL | Date of donation |
| `financial_year` | String(10) | NOT NULL | Financial year (e.g., "2024-25") |
| `receipt_file_url` | String(500) | | Public URL to receipt PDF |
| `receipt_file_path` | String(500) | | Local file path |
| `template_id` | String(36) | | Template used for generation |
| `language` | String(10) | DEFAULT 'en' | Receipt language |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE on `transaction_id`
- INDEX on `donor_id`, `ngo_id`

**Relationships:**
- One-to-One with `donations`
- Many-to-One with `donors`
- Many-to-One with `ngos`

---

### 8. Fraud Alerts Table

**Table:** `fraud_alerts`

**Purpose:** Track fraud detection events and suspicious activities

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `alert_type` | Enum | NOT NULL, INDEXED | Type of fraud detected |
| `ngo_id` | String(36) | INDEXED | Affected NGO (if applicable) |
| `suspicious_identifier` | String(500) | NOT NULL | Suspicious QR/VPA/domain |
| `identifier_type` | String(50) | NOT NULL | Type: qr_code, vpa, domain |
| `confidence_score` | String(20) | NOT NULL | low, medium, high |
| `details` | JSON | DEFAULT {} | Additional detection details |
| `similar_to_ngo_id` | String(36) | | NGO being impersonated |
| `similar_to_identifier` | String(500) | | Legitimate identifier |
| `status` | Enum | NOT NULL, DEFAULT 'active', INDEXED | Alert status |
| `notification_sent` | Boolean | DEFAULT FALSE | Notification sent flag |
| `notification_sent_at` | DateTime | | Notification timestamp |
| `resolved_at` | DateTime | | Resolution timestamp |
| `resolved_by` | String(36) | | Resolver user ID |
| `resolution_notes` | String(2000) | | Resolution notes |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `FraudAlertType`: invalid_qr_code, invalid_vpa, impersonation_detected, unregistered_identifier, suspicious_similarity
- `FraudAlertStatus`: active, investigating, resolved, false_positive

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `alert_type`, `ngo_id`, `status`

---

### 9. Rating History Table

**Table:** `rating_history`

**Purpose:** Track NGO rating changes over time

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `overall` | Float | NOT NULL | Overall rating |
| `compliance` | Float | NOT NULL | Compliance rating |
| `efficiency` | Float | NOT NULL | Efficiency rating |
| `transparency` | Float | NOT NULL | Transparency rating |
| `legal_history` | Float | NOT NULL | Legal history rating |
| `calculated_at` | Date | NOT NULL, INDEXED | Calculation date |
| `calculation_metadata` | JSON | DEFAULT {} | Calculation details |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `ngo_id`, `calculated_at`

**Relationships:**
- Many-to-One with `ngos`

---

### 10. Audit Logs Table

**Table:** `audit_logs`

**Purpose:** Immutable audit trail for compliance and security

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `action_type` | Enum | NOT NULL, INDEXED | Type of action performed |
| `user_id` | String(36) | INDEXED | User who performed action |
| `user_role` | Enum | NOT NULL, INDEXED | Role of user |
| `resource_type` | String(50) | INDEXED | Type of resource affected |
| `resource_id` | String(36) | INDEXED | ID of resource affected |
| `details` | JSON | DEFAULT {} | Additional action details |
| `ip_address` | String(45) | | User IP address |
| `user_agent` | String(500) | | User agent string |
| `timestamp` | DateTime | NOT NULL, INDEXED | Action timestamp (immutable) |

**Enums:**
- `ActionType`: verification_lookup, consent_capture, receipt_issuance, data_access, payment_processed, ngo_approved, ngo_rejected, ngo_registered, ngo_updated, ngo_verified, ngo_suspended, exception_created, exception_resolved, donor_registered, donor_login, donor_logout, password_reset, privacy_settings_updated, campaign_created, campaign_updated, campaign_closed, campaign_notification_sent, fraud_alert_generated, dispute_created, dispute_resolved, unauthorized_access_attempt
- `UserRole`: donor, ngo, ngo_admin, compliance_officer, system_admin, system

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `action_type`, `user_id`, `user_role`, `resource_type`, `resource_id`, `timestamp`

**Special Features:**
- Immutable records (no updates allowed)
- Comprehensive audit trail for compliance

---

### 11. API Keys Table

**Table:** `api_keys`

**Purpose:** Manage NGO API integration keys

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `key_hash` | String(255) | NOT NULL, UNIQUE, INDEXED | Hashed API key |
| `key_prefix` | String(20) | NOT NULL | First chars for identification |
| `name` | String(100) | NOT NULL | Friendly name |
| `description` | String(500) | | Key description |
| `is_active` | Boolean | NOT NULL, DEFAULT TRUE | Active status |
| `rate_limit_per_minute` | Integer | NOT NULL, DEFAULT 60 | Rate limit per minute |
| `rate_limit_per_hour` | Integer | NOT NULL, DEFAULT 1000 | Rate limit per hour |
| `last_used_at` | Date | | Last usage timestamp |
| `total_requests` | Integer | NOT NULL, DEFAULT 0 | Total request count |
| `expires_at` | Date | | Expiration date (optional) |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes:**
- PRIMARY KEY on `id`
- UNIQUE on `key_hash`
- INDEX on `ngo_id`, `key_hash`

**Relationships:**
- Many-to-One with `ngos`

**Security Features:**
- API keys hashed before storage
- Rate limiting per key
- Expiration support

---

### 12. Webhooks Table

**Table:** `webhooks`

**Purpose:** Configure webhook endpoints for real-time notifications

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `ngo_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to ngos |
| `url` | String(500) | NOT NULL | Webhook endpoint URL |
| `secret` | String(255) | NOT NULL | HMAC signature secret |
| `events` | JSON | NOT NULL | Array of subscribed events |
| `is_active` | Boolean | NOT NULL, DEFAULT TRUE | Active status |
| `max_retries` | Integer | NOT NULL, DEFAULT 3 | Max retry attempts |
| `retry_delay_seconds` | Integer | NOT NULL, DEFAULT 60 | Delay between retries |
| `total_deliveries` | Integer | NOT NULL, DEFAULT 0 | Total delivery count |
| `failed_deliveries` | Integer | NOT NULL, DEFAULT 0 | Failed delivery count |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `WebhookEvent`: donation.created, donation.completed, donation.failed, donation.refunded, recurring_payment.processed, recurring_payment.failed

**Events JSON Structure:**
```json
["donation.created", "donation.completed", "recurring_payment.processed"]
```

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `ngo_id`

**Relationships:**
- Many-to-One with `ngos`
- One-to-Many with `webhook_deliveries`

---

### 13. Webhook Deliveries Table

**Table:** `webhook_deliveries`

**Purpose:** Log webhook delivery attempts and responses

**Columns:**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | String(36) | PRIMARY KEY | UUID |
| `webhook_id` | String(36) | FOREIGN KEY, NOT NULL, INDEXED | Reference to webhooks |
| `event_type` | Enum | NOT NULL | Event that triggered webhook |
| `payload` | JSON | NOT NULL | Event payload sent |
| `status` | Enum | NOT NULL, DEFAULT 'pending' | Delivery status |
| `attempt_count` | Integer | NOT NULL, DEFAULT 0 | Number of attempts |
| `response_status_code` | Integer | | HTTP response code |
| `response_body` | String(2000) | | Response body (truncated) |
| `error_message` | String(1000) | | Error message if failed |
| `created_at` | DateTime | NOT NULL | Record creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Enums:**
- `WebhookStatus`: pending, delivered, failed, retrying

**Indexes:**
- PRIMARY KEY on `id`
- INDEX on `webhook_id`

**Relationships:**
- Many-to-One with `webhooks`

---

## Entity Relationships Diagram

```
donors (1) ──────< (M) donations
donors (1) ──────< (M) recurring_donations
donors (1) ──────< (M) scheduled_donations
donors (1) ──────< (M) receipts

ngos (1) ──────< (M) donations
ngos (1) ──────< (M) recurring_donations
ngos (1) ──────< (M) scheduled_donations
ngos (1) ──────< (M) campaigns
ngos (1) ──────< (M) receipts
ngos (1) ──────< (M) api_keys
ngos (1) ──────< (M) webhooks
ngos (1) ──────< (M) rating_history

campaigns (1) ──────< (M) donations
campaigns (1) ──────< (M) recurring_donations
campaigns (1) ──────< (M) scheduled_donations

recurring_donations (1) ──────< (M) donations

donations (1) ────── (1) receipts

webhooks (1) ──────< (M) webhook_deliveries

scheduled_donations (1) ────── (1) donations (after processing)
```

---

## Key Features by Domain

### Security & Privacy
- **Encrypted PII**: Donor PAN, Aadhaar, email, phone encrypted at rest
- **Password Hashing**: Bcrypt for donor and NGO passwords
- **API Key Hashing**: API keys hashed before storage
- **Audit Logging**: Immutable audit trail for all sensitive operations

### Compliance
- **80G Receipts**: Tax-compliant receipt generation
- **Audit Logs**: Complete audit trail for regulatory compliance
- **NGO Verification**: Multi-stage verification workflow
- **Rating System**: Transparent NGO rating with historical tracking

### Scheduling & Calendar
- **Hindu Calendar Support**: Native support for Hindu calendar dates
- **Advanced Scheduling**: Multiple scheduling patterns (day of month, day of week, specific dates)
- **Recurring Donations**: Flexible recurring donation configurations
- **Scheduled Donations**: Future-dated one-time donations

### Fraud Detection
- **QR Code Verification**: Validate QR codes against registered NGOs
- **VPA Verification**: Validate UPI VPAs against registered NGOs
- **Fraud Alerts**: Track and manage fraud detection events
- **Impersonation Detection**: Detect similar identifiers

### Integration
- **API Keys**: Secure API access for NGOs
- **Webhooks**: Real-time event notifications
- **Rate Limiting**: Per-key rate limiting
- **Retry Logic**: Automatic webhook retry with exponential backoff

---

## Indexes Summary

**High-Traffic Queries:**
- Donor login: `donors.phone_number_encrypted`
- NGO search: `ngos.name`, `ngos.city`, `ngos.state`, `ngos.status`
- Donation history: `donations.donor_id`, `donations.ngo_id`, `donations.status`
- Recurring processing: `recurring_donations.next_payment_date`, `recurring_donations.status`
- Scheduled processing: `scheduled_donations.scheduled_date`, `scheduled_donations.status`

**Unique Constraints:**
- `donors.pan_encrypted`, `donors.aadhaar_encrypted`
- `ngos.registration_number`, `ngos.pan`
- `donations.transaction_id`
- `receipts.transaction_id`
- `api_keys.key_hash`

---

## Migration History

Migrations are managed using Alembic. Key migrations:

1. **Initial schema** - Base tables for donors, NGOs, donations
2. **Campaigns** - Campaign management
3. **Receipts** - Tax-compliant receipts
4. **Fraud detection** - Fraud alerts and verification
5. **Rating system** - NGO ratings and history
6. **Audit logs** - Compliance logging
7. **API integration** - API keys and webhooks
8. **Scheduling features** - Recurring and scheduled donations with Hindu calendar support

---

## Database Statistics

**Total Tables:** 13  
**Total Relationships:** 20+  
**Encrypted Fields:** 4 (in donors table)  
**JSON Fields:** 12 (for flexible data storage)  
**Enum Types:** 15  
**Audit Trail:** Yes (audit_logs table)  
**Soft Deletes:** No (hard deletes with audit logging)

---

## Notes

1. **UUID Primary Keys**: All tables use UUID (String(36)) for primary keys
2. **Timestamps**: All tables include `created_at` and `updated_at` via `TimestampMixin`
3. **JSON Storage**: Used for flexible data (scheduling config, metadata, arrays)
4. **Encryption**: PII fields encrypted using Fernet symmetric encryption
5. **Audit Trail**: All sensitive operations logged in `audit_logs`
6. **Soft Deletes**: Not implemented; use status fields and audit logging instead
7. **Cascading**: Configured at application level, not database level
8. **Indexes**: Optimized for common query patterns

---

## Query Examples

### Find active recurring donations due today
```sql
SELECT * FROM recurring_donations 
WHERE status = 'active' 
AND next_payment_date = CURRENT_DATE;
```

### Get donor donation history
```sql
SELECT d.*, n.name as ngo_name 
FROM donations d
JOIN ngos n ON d.ngo_id = n.id
WHERE d.donor_id = ? 
AND d.status = 'completed'
ORDER BY d.created_at DESC;
```

### Search NGOs by cause and location
```sql
SELECT * FROM ngos
WHERE status = 'approved'
AND city = ?
AND JSON_CONTAINS(causes, ?)
ORDER BY rating_overall DESC;
```

### Get fraud alerts for NGO
```sql
SELECT * FROM fraud_alerts
WHERE ngo_id = ?
AND status = 'active'
ORDER BY created_at DESC;
```

---

## Backup & Recovery

- **Backup Strategy**: Daily automated backups
- **Retention**: 30 days for SQLite, continuous for PostgreSQL
- **Encryption**: Backups encrypted at rest
- **Testing**: Monthly restore testing

---

## Performance Considerations

1. **Indexes**: All foreign keys and frequently queried fields indexed
2. **JSON Queries**: Use JSON functions for querying JSON fields
3. **Pagination**: Implement pagination for large result sets
4. **Connection Pooling**: Use SQLAlchemy connection pooling
5. **Query Optimization**: Use EXPLAIN ANALYZE for slow queries
6. **Caching**: Implement Redis caching for frequently accessed data

---

## Security Best Practices

1. **Encryption at Rest**: PII fields encrypted using Fernet
2. **Encryption in Transit**: Use TLS/SSL for database connections
3. **Access Control**: Role-based access control (RBAC)
4. **Audit Logging**: All sensitive operations logged
5. **Password Hashing**: Bcrypt with salt
6. **API Key Security**: Keys hashed, rate limited, expirable
7. **SQL Injection Prevention**: Use parameterized queries (SQLAlchemy ORM)
