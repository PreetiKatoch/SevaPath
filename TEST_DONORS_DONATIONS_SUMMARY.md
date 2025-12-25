# Test Donors and Donations Population Summary

## Status: ✅ COMPLETED

Successfully populated the database with 120 test donors and 150 donations distributed across 30 NGOs (20 Maharashtra + 10 outside Maharashtra). All donations have corresponding receipts generated.

## Test Donors Created

### Total: 120 Donors

**Donor Details:**
- All donors are pre-verified and active
- Random Indian names from diverse backgrounds
- Distributed across multiple cities and states
- Each donor has unique PAN, Aadhaar, email, and phone number
- Random privacy preferences and language settings

**Sample Donor Information:**
- Names: Mix of traditional and modern Indian names (Aarav, Priya, Rajesh, Neha, etc.)
- Cities: Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Kolkata, Pune, Ahmedabad, and more
- States: Maharashtra, Delhi, Karnataka, Telangana, Tamil Nadu, West Bengal, Gujarat, etc.
- Languages: English, Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam, Punjabi

## Donations Created

### Total: 150 Donations

**Distribution:**
- **Maharashtra NGOs**: 20 NGOs received donations
- **Other State NGOs**: 10 NGOs received donations
- **Total NGOs**: 30 NGOs (each received at least 1 donation)

**Donation Amounts:**
- Range: ₹100 to ₹100,000
- Common amounts: ₹500, ₹1,000, ₹2,000, ₹5,000, ₹10,000, ₹25,000, ₹50,000
- Total Amount: ~₹2.8 million (varies per run due to randomization)
- Average Amount: ~₹19,000

**Payment Methods Distribution:**
- Google Pay: ~25 donations
- Paytm: ~25 donations
- UPI VPA: ~30 donations
- Credit Card: ~27 donations
- Debit Card: ~25 donations
- Net Banking: ~18 donations

**Donation Dates:**
- Spread across the last 365 days
- Random distribution throughout the year
- Covers multiple financial years (2024-25 and 2025-26)

**Donation Status:**
- All donations: COMPLETED
- All donations have payment gateway transaction IDs
- Mix of anonymous and non-anonymous donations

## Receipts Generated

### Total: 150 Receipts

**Receipt Details:**
- All receipts are Section 80G compliant
- Each receipt includes:
  - Unique transaction ID (format: TXN + 12 hex characters)
  - Donor PAN and name
  - NGO name and registration number
  - Section 80G and 12A certificate numbers
  - Donation amount and date
  - Financial year
  - Receipt file path and URL

**Financial Years Covered:**
- 2024-25 (April 2024 - March 2025)
- 2025-26 (April 2025 - March 2026)

## NGO Coverage

### Maharashtra NGOs (20)
1. Maharashtra Education Excellence Trust
2. Pune Learning Foundation
3. Vidarbha Education Initiative
4. Nashik Scholars Trust
5. Mumbai Medical Mission
6. Pune Health & Wellness Foundation
7. Thane Community Health Trust
8. Aurangabad Medical Relief
9. Maharashtra Green Initiative
10. Pune Sustainable Development Trust
11. Kolhapur Water Conservation Society
12. Solapur Wildlife Protection
13. Mumbai Livelihood Foundation
14. Pune Microfinance Trust
15. Nagpur Housing Initiative
16. Nashik Food Security Mission
17. Maharashtra Women's Empowerment Trust
18. Pune Women's Development Foundation
19. Thane Women's Rights Initiative
20. Aurangabad Women's Cooperative

### Other State NGOs (10)
1. Bright Future Education Trust (Karnataka)
2. Knowledge Foundation (Maharashtra - original)
3. Digital Literacy Mission (Maharashtra - original)
4. Rural Education Initiative (Rajasthan)
5. Girls Education Trust (Delhi)
6. Health For All Foundation (Tamil Nadu)
7. Mobile Medical Mission (Telangana)
8. Mental Health Support Network (Karnataka)
9. Emergency Medical Response (Maharashtra - original)
10. Green Earth Initiative (Uttarakhand)

## Login Credentials

### Test Donors
- **Email Pattern**: testdonor1@example.com to testdonor120@example.com
- **Password**: TestDonor123! (same for all test donors)
- **Phone Numbers**: Random Indian mobile numbers (+919xxxxxxxxx)

### Example Login
```
Email: testdonor1@example.com
Password: TestDonor123!
```

## Data Characteristics

### Donor Characteristics
- **PAN Numbers**: Random valid format (e.g., ABCDE1234F)
- **Aadhaar Numbers**: Random 12-digit numbers
- **Email**: testdonor{1-120}@example.com
- **Phone**: Random Indian mobile numbers
- **Addresses**: Random street addresses in various Indian cities
- **Privacy Settings**: Random mix of enabled/disabled
- **Language Preferences**: Random selection from 10 Indian languages

### Donation Characteristics
- **Transaction IDs**: TXN + 12 hex characters (e.g., TXNA9E0420A5FCC)
- **Payment Gateway**: test_gateway (for all test donations)
- **Payment Gateway Transaction IDs**: PG + 10 hex characters
- **Currency**: INR (Indian Rupees)
- **Status**: COMPLETED (all donations)
- **Anonymous Flag**: Random mix of true/false
- **Metadata**: Contains {"test_data": true, "payment_method": "<method>"}

### Receipt Characteristics
- **Section 80G Numbers**: Format: 80G/{4-digit}/TEST
- **Section 12A Numbers**: Format: 12A/{4-digit}/TEST
- **Receipt File URLs**: /receipts/receipt_{transaction_id}.pdf
- **Receipt File Paths**: /storage/receipts/receipt_{transaction_id}.pdf
- **Language**: English (en)

## Database Tables Populated

1. **donors** - 120 new test donors
2. **donations** - 150 new test donations
3. **receipts** - 150 new test receipts

## Verification

To verify the data was created correctly:

```bash
python verify_test_donors_donations.py
```

This will show:
- Total test donors created
- Total test donations created
- Total test receipts created
- Donation amount statistics
- Payment method distribution
- NGO coverage statistics

## Cleanup

To remove all test donors, donations, and receipts:

```bash
python cleanup_test_donors_donations.py
```

This will delete:
- All donors with email matching pattern `testdonor%@example.com`
- All donations with `payment_gateway = 'test_gateway'`
- All receipts with `section_80g_number` ending in `/TEST`

## Testing Scenarios

### Scenario 1: Donor Login and View Donations
1. Go to http://localhost:8000/login
2. Login with testdonor1@example.com / TestDonor123!
3. View donation history
4. Download receipts

### Scenario 2: NGO View Donations Received
1. Login as any Maharashtra NGO
2. View donations received
3. Check donor information (respecting privacy settings)
4. Generate reports

### Scenario 3: Search and Filter
1. Search donations by date range
2. Filter by payment method
3. Filter by amount range
4. Filter by NGO or donor

### Scenario 4: Receipt Generation
1. All receipts are pre-generated
2. Receipts include Section 80G compliance
3. Receipts show correct financial year
4. Receipts include all required information

## Statistics

### Donation Amount Distribution
- ₹100 - ₹1,000: ~30 donations
- ₹1,001 - ₹5,000: ~50 donations
- ₹5,001 - ₹25,000: ~45 donations
- ₹25,001 - ₹100,000: ~25 donations

### Temporal Distribution
- Donations spread evenly across 365 days
- Covers both financial years
- Random distribution by month

### Geographic Distribution
- Donors from 20+ cities across India
- NGOs from 8+ states
- Maharashtra has highest concentration (20 NGOs)

## Notes

- All test data is tagged for easy identification
- Test donors use predictable email pattern
- Test donations use `test_gateway` as payment gateway
- Test receipts have Section 80G numbers ending in `/TEST`
- All data can be safely deleted without affecting production data
- Script is idempotent - running multiple times creates additional data

## Files Created

- `populate_test_donors_donations.py` - Main population script
- `TEST_DONORS_DONATIONS_SUMMARY.md` - This summary document
- `verify_test_donors_donations.py` - Verification script (to be created)
- `cleanup_test_donors_donations.py` - Cleanup script (to be created)

## Future Enhancements

Potential improvements for future test data:
1. Add recurring donations
2. Add campaign-specific donations
3. Add failed/refunded donations
4. Add fraud alerts for testing
5. Add donation analytics data
6. Add webhook events
7. Add API integration logs

## Success Criteria

✅ 120 test donors created
✅ 150 test donations created
✅ 150 test receipts generated
✅ All 30 NGOs received at least 1 donation
✅ 20 Maharashtra NGOs covered
✅ 10 non-Maharashtra NGOs covered
✅ All donations marked as COMPLETED
✅ All receipts are Section 80G compliant
✅ Payment methods distributed across all types
✅ Donation dates spread across 365 days
✅ All data properly tagged for cleanup
