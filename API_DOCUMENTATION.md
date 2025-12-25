# NGO Donation Platform - API Documentation

## Overview

This document provides a comprehensive list of all APIs used by the UI, including their endpoints, methods, request/response formats, and usage flow.

---

## Authentication APIs

### 1. Register Donor
**Endpoint:** `POST /donors/register`  
**Backend:** `src/api/donor.py::register_donor()` → `src/services/donor_service.py::create_donor()`  
**Used By:** Registration page  
**Flow:** User fills registration form → API creates donor account → Returns success  
**Request:**
```json
{
  "name": "string",
  "email": "string",
  "phone_number": "string",
  "password": "string"
}
```
**Response:** Donor object with ID

---

### 2. Login
**Endpoint:** `POST /auth/donor/login`  
**Backend:** `src/api/auth.py::donor_login()` → `src/services/auth_service.py::authenticate_donor()`  
**Used By:** Login page  
**Flow:** User enters credentials → API validates → Returns JWT token → Stored in localStorage  
**Request:**
```json
{
  "phone_number": "string",
  "password": "string"
}
```
**Response:**
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "role": "DONOR"
}
```

---

### 3. Get Current User
**Endpoint:** `GET /donors/me`  
**Backend:** `src/api/donor.py::get_current_donor()` → `src/services/donor_service.py::get_donor_by_id()`  
**Used By:** All authenticated pages (header, dashboard)  
**Flow:** On page load → Fetch user info → Display in header  
**Headers:** `Authorization: Bearer {token}`  
**Response:** Donor profile object

---

## NGO Search & Discovery APIs

### 4. Search NGOs
**Endpoint:** `GET /search/ngos`  
**Backend:** `src/api/search.py::search_ngos()` → `src/services/search_service.py::search_ngos()`  
**Used By:** Search page, home page  
**Flow:** User enters search criteria → API returns matching NGOs → Display results  
**Query Parameters:**
- `text` (optional): Search text
- `causes` (optional, array): Filter by causes
- `location` (optional): Filter by location
- `min_rating` (optional): Minimum rating filter
- `sort_by` (optional): Sort field
- `sort_order` (optional): asc/desc
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Response:**
```json
{
  "results": [NGO objects],
  "total": number,
  "page": number,
  "page_size": number
}
```

---

### 5. Get NGO Details
**Endpoint:** `GET /ngo/{ngo_id}`  
**Backend:** `src/api/ngo.py::get_ngo_by_id()` → `src/services/ngo_service.py::get_ngo_by_id()`  
**Used By:** NGO detail page, donation flow  
**Flow:** User clicks NGO → Fetch details → Display profile  
**Response:** Complete NGO object with all details

---

### 6. Get NGO Rating
**Endpoint:** `GET /api/ratings/ngo/{ngo_id}`  
**Backend:** `src/api/rating.py::get_ngo_rating()` → `src/services/rating_service.py::get_ngo_rating()`  
**Used By:** NGO detail page, search results  
**Flow:** Display NGO → Fetch rating → Show rating badge  
**Response:**
```json
{
  "ngo_id": "string",
  "overall_rating": number,
  "transparency_score": number,
  "impact_score": number,
  "financial_health_score": number,
  "last_updated": "datetime"
}
```

---

## Donation APIs

### 7. Create One-Time Donation
**Endpoint:** `POST /api/donations/one-time`  
**Backend:** `src/api/donation.py::create_one_time_donation()` → `src/services/donation_service.py::create_donation()`  
**Used By:** Donate page  
**Flow:** User fills form → Submit → Create donation → Redirect to payment  
**Request:**
```json
{
  "ngo_id": "string",
  "amount": number,
  "currency": "INR",
  "payment_method": "UPI_VPA|GOOGLE_PAY|PHONE_PE|PAYTM|CREDIT_CARD|DEBIT_CARD",
  "campaign_id": "string (optional)",
  "is_anonymous": boolean
}
```
**Response:** Donation object with ID

---

### 8. Create Scheduled Donation
**Endpoint:** `POST /api/donations/scheduled`  
**Backend:** `src/api/donation.py::create_scheduled_donation()` → `src/services/donation_service.py::create_scheduled_donation()`  
**Used By:** Donate page (Schedule for Later option)  
**Flow:** User selects future date → Submit → Create scheduled donation  
**Request:**
```json
{
  "ngo_id": "string",
  "amount": number,
  "currency": "INR",
  "payment_method": "string",
  "scheduled_date": "YYYY-MM-DD",
  "calendar_system": "gregorian|hindu"
}
```
**Response:** Scheduled donation object

---

### 9. Get Scheduled Donations
**Endpoint:** `GET /api/donations/scheduled`  
**Backend:** `src/api/donation.py::get_scheduled_donations()` → `src/services/donation_service.py::get_scheduled_donations()`  
**Used By:** Scheduled donations page  
**Flow:** Page load → Fetch all scheduled donations → Display list  
**Query Parameters:**
- `status` (optional): Filter by status (scheduled, processed, cancelled)

**Response:** Array of scheduled donation objects

---

### 10. Cancel Scheduled Donation
**Endpoint:** `DELETE /api/donations/scheduled/{scheduled_donation_id}`  
**Backend:** `src/api/donation.py::cancel_scheduled_donation()` → `src/services/donation_service.py::cancel_scheduled_donation()`  
**Used By:** Scheduled donations page  
**Flow:** User clicks cancel → Confirm → Delete scheduled donation  
**Response:** Updated scheduled donation object with cancelled status

---

### 11. Create Recurring Donation
**Endpoint:** `POST /api/donations/recurring`  
**Backend:** `src/api/donation.py::setup_recurring_donation()` → `src/services/donation_service.py::setup_recurring_donation()`  
**Used By:** Donate page (recurring option)  
**Flow:** User sets up recurring schedule → Submit → Create recurring donation  
**Request:**
```json
{
  "ngo_id": "string",
  "amount": number,
  "currency": "INR",
  "frequency": "monthly|quarterly|yearly",
  "payment_method": "string",
  "scheduling_type": "simple|day_of_month|day_of_week|specific_dates",
  "calendar_system": "gregorian|hindu",
  "scheduling_config": {
    "days_of_month": [1, 15],
    "days_of_week": [1, 5],
    "specific_dates": [{"month": 1, "day": 1}],
    "hindu_dates": [{"month": 1, "day": 15}]
  }
}
```
**Response:** Recurring donation object

---

### 12. Get Recurring Donations
**Endpoint:** `GET /api/donations/recurring`  
**Backend:** `src/api/donation.py::get_recurring_donations()` → `src/services/donation_service.py::get_recurring_donations()`  
**Used By:** Recurring donations page  
**Flow:** Page load → Fetch all recurring donations → Display list  
**Query Parameters:**
- `status` (optional): Filter by status (active, paused, cancelled)

**Response:** Array of recurring donation objects

---

### 13. Update Recurring Donation
**Endpoint:** `PUT /api/donations/recurring/{recurring_donation_id}`  
**Backend:** `src/api/donation.py::update_recurring_donation()` → `src/services/donation_service.py::update_recurring_donation()`  
**Used By:** Recurring donations page (edit modal)  
**Flow:** User clicks edit → Modify settings → Submit → Update recurring donation  
**Request:**
```json
{
  "amount": number,
  "frequency": "string",
  "status": "active|paused",
  "scheduling_type": "string",
  "calendar_system": "string",
  "scheduling_config": object
}
```
**Response:** Updated recurring donation object

---

### 14. Cancel Recurring Donation
**Endpoint:** `DELETE /api/donations/recurring/{recurring_donation_id}`  
**Backend:** `src/api/donation.py::cancel_recurring_donation()` → `src/services/donation_service.py::cancel_recurring_donation()`  
**Used By:** Recurring donations page  
**Flow:** User clicks cancel → Confirm → Cancel recurring donation  
**Response:** Updated recurring donation object with cancelled status

---

### 15. Get Donation History
**Endpoint:** `GET /api/donations` or `GET /api/donations/history`  
**Backend:** `src/api/donation.py::get_donation_history()` → `src/services/donation_service.py::get_donation_history()`  
**Used By:** Dashboard, donation history page  
**Flow:** Page load → Fetch donation history → Display list  
**Query Parameters:**
- `ngo_id` (optional): Filter by NGO
- `start_date` (optional): Filter from date
- `end_date` (optional): Filter to date
- `status` (optional): Filter by status
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Response:**
```json
{
  "donations": [donation objects],
  "total": number,
  "page": number,
  "page_size": number
}
```

---

### 16. Get Single Donation
**Endpoint:** `GET /api/donations/{donation_id}`  
**Backend:** `src/api/donation.py::get_donation()` → `src/services/donation_service.py::get_donation_by_id()`  
**Used By:** Donation detail view  
**Flow:** User clicks donation → Fetch details → Display  
**Response:** Complete donation object

---

## Calendar Conversion APIs

### 17. Convert Hindu to Gregorian
**Endpoint:** `POST /api/calendar/hindu-to-gregorian`  
**Backend:** `src/api/calendar.py::hindu_to_gregorian()` → `src/services/calendar_converter.py::CalendarConverter.hindu_to_gregorian()`  
**Used By:** Donate page (Hindu calendar date picker)  
**Flow:** User selects Hindu date → Convert to Gregorian → Show preview  
**Request:**
```json
{
  "month": number (1-12),
  "day": number (1-31),
  "year": number (optional)
}
```
**Response:**
```json
{
  "gregorian_date": "YYYY-MM-DD",
  "hindu_month_name": "string"
}
```

---

### 18. Convert Gregorian to Hindu
**Endpoint:** `POST /api/calendar/gregorian-to-hindu`  
**Backend:** `src/api/calendar.py::gregorian_to_hindu()` → `src/services/calendar_converter.py::CalendarConverter.gregorian_to_hindu()`  
**Used By:** Donate page (calendar conversion display)  
**Flow:** Show Gregorian date → Convert to Hindu → Display both  
**Request:**
```json
{
  "date": "YYYY-MM-DD"
}
```
**Response:**
```json
{
  "year": number,
  "month": number,
  "day": number,
  "month_name": "string"
}
```

---

## Payment APIs

### 19. Initiate Payment
**Endpoint:** `POST /api/payments/initiate/{donation_id}`  
**Backend:** `src/api/payment.py::initiate_payment()` → `src/services/payment_service.py::initiate_payment()`  
**Used By:** Payment flow  
**Flow:** Donation created → Initiate payment → Redirect to payment gateway  
**Response:**
```json
{
  "session_id": "string",
  "payment_url": "string",
  "expires_at": "datetime"
}
```

---

### 20. Get Payment Session
**Endpoint:** `GET /api/payments/session/{donation_id}`  
**Backend:** `src/api/payment.py::get_payment_session()` → `src/services/payment_service.py::get_payment_session()`  
**Used By:** Payment status page  
**Flow:** Check payment status → Display result  
**Response:** Payment session object with status

---

## Receipt APIs

### 21. Get Receipts
**Endpoint:** `GET /api/receipts`  
**Backend:** `src/api/receipt.py::get_receipts()` → `src/services/receipt_service.py::get_receipts()`  
**Used By:** Receipts page  
**Flow:** Page load → Fetch all receipts → Display list  
**Query Parameters:**
- `ngo_id` (optional): Filter by NGO
- `start_date` (optional): Filter from date
- `end_date` (optional): Filter to date
- `page` (optional): Page number
- `page_size` (optional): Results per page

**Response:** Array of receipt objects

---

### 22. Download Receipt
**Endpoint:** `GET /api/receipts/{receipt_id}/download`  
**Backend:** `src/api/receipt.py::download_receipt()` → `src/services/receipt_service.py::generate_receipt_pdf()`  
**Used By:** Receipts page  
**Flow:** User clicks download → Fetch PDF → Download file  
**Response:** PDF file (binary)

---

### 23. Bulk Download Receipts
**Endpoint:** `POST /api/receipts/bulk-download`  
**Backend:** `src/api/receipt.py::bulk_download_receipts()` → `src/services/receipt_service.py::generate_bulk_receipts()`  
**Used By:** Receipts page (bulk download)  
**Flow:** User selects multiple receipts → Download as ZIP  
**Request:**
```json
{
  "receipt_ids": ["string"]
}
```
**Response:** ZIP file (binary)

---

## Fraud Detection APIs

### 24. Verify QR Code
**Endpoint:** `POST /fraud/verify-qr`  
**Backend:** `src/api/fraud.py::verify_qr_code()` → `src/services/fraud_detection_service.py::verify_qr_code()`  
**Used By:** Donation flow (QR code verification)  
**Flow:** User scans QR → Verify authenticity → Show result  
**Request:**
```json
{
  "qr_data": "string"
}
```
**Response:**
```json
{
  "is_valid": boolean,
  "ngo_id": "string",
  "message": "string"
}
```

---

### 25. Verify VPA
**Endpoint:** `POST /fraud/verify-vpa`  
**Backend:** `src/api/fraud.py::verify_vpa()` → `src/services/fraud_detection_service.py::verify_vpa()`  
**Used By:** Donation flow (UPI verification)  
**Flow:** User enters VPA → Verify → Show result  
**Request:**
```json
{
  "vpa": "string"
}
```
**Response:**
```json
{
  "is_valid": boolean,
  "ngo_id": "string",
  "message": "string"
}
```

---

## Vedic Astrology APIs

### 26. Update Birth Details
**Endpoint:** `PUT /donors/me/birth-details`  
**Backend:** `src/api/vedic_astrology.py::update_birth_details()` → `src/services/dasha_calculation_service.py::update_donor_birth_details()`  
**Used By:** Donor profile page (birth details section)  
**Flow:** User enters birth details → Submit → Calculate dasha → Show recommendations  
**Request:**
```json
{
  "date_of_birth": "YYYY-MM-DD",
  "time_of_birth": "HH:MM:SS",
  "place_of_birth": "City, State, Country"
}
```
**Response:**
```json
{
  "date_of_birth": "YYYY-MM-DD",
  "time_of_birth": "HH:MM:SS",
  "place_of_birth": "string",
  "birth_latitude": number,
  "birth_longitude": number,
  "dasha_calculated": boolean
}
```

---

### 27. Get Birth Details
**Endpoint:** `GET /donors/me/birth-details`  
**Backend:** `src/api/vedic_astrology.py::get_birth_details()` → `src/services/dasha_calculation_service.py::get_donor_birth_details()`  
**Used By:** Donor profile page  
**Flow:** Page load → Fetch birth details → Display form  
**Response:**
```json
{
  "date_of_birth": "YYYY-MM-DD",
  "time_of_birth": "HH:MM:SS",
  "place_of_birth": "string",
  "birth_latitude": number,
  "birth_longitude": number,
  "has_complete_details": boolean
}
```

---

### 28. Get Current Dasha
**Endpoint:** `GET /donors/me/dasha`  
**Backend:** `src/api/vedic_astrology.py::get_current_dasha()` → `src/services/dasha_calculation_service.py::get_donor_dasha()`  
**Used By:** Dashboard, donor profile page  
**Flow:** Page load → Fetch dasha info → Display current periods  
**Response:**
```json
{
  "mahadasha": {
    "planet": "Jupiter",
    "sanskrit_name": "Brihaspati",
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD",
    "description": "Period of wisdom, growth, and expansion..."
  },
  "antardasha": {
    "planet": "Venus",
    "sanskrit_name": "Shukra",
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD",
    "description": "Sub-period of beauty, harmony, and relationships..."
  },
  "calculated_at": "datetime"
}
```

---

### 29. Get Dasha Recommendations
**Endpoint:** `GET /dasha/recommendations`  
**Backend:** `src/api/vedic_astrology.py::get_recommendations()` → `src/services/remedy_recommendation_service.py::generate_recommendations()`  
**Used By:** Dashboard, recommendations page  
**Flow:** Page load → Fetch personalized recommendations → Display cards  
**Response:**
```json
{
  "recommendations": [
    {
      "id": "string",
      "mahadasha_planet": "Jupiter",
      "antardasha_planet": "Venus",
      "remedy_item": {
        "name": "Yellow Channa Daal",
        "quantity": 5,
        "unit": "kg",
        "base_price_inr": 120,
        "equivalent_amount": 600
      },
      "recommended_cause": "Education",
      "description": "Donate yellow channa daal to strengthen Jupiter's positive influence...",
      "auspicious_dates": ["YYYY-MM-DD", "YYYY-MM-DD"],
      "priority": 1,
      "matching_ngos": ["ngo_id_1", "ngo_id_2"],
      "created_at": "datetime",
      "expires_at": "datetime"
    }
  ]
}
```

---

### 30. Refresh Recommendations
**Endpoint:** `POST /dasha/recommendations/refresh`  
**Backend:** `src/api/vedic_astrology.py::refresh_recommendations()` → `src/services/remedy_recommendation_service.py::generate_recommendations()`  
**Used By:** Recommendations page (refresh button)  
**Flow:** User clicks refresh → Expire old recommendations → Generate new ones → Display  
**Response:** Same as Get Dasha Recommendations

---

### 31. Get All Planets
**Endpoint:** `GET /dasha/planets`  
**Backend:** `src/api/vedic_astrology.py::get_all_planets()` → `src/services/planetary_mapping_service.py::get_all_planets()`  
**Used By:** Dasha filter page, custom dasha selection  
**Flow:** Page load → Fetch all planets → Display selection grid  
**Response:**
```json
{
  "planets": [
    {
      "name": "Sun",
      "sanskrit_name": "Surya",
      "description": "The Sun represents soul, vitality, and leadership...",
      "associated_causes": ["Education", "Leadership"],
      "remedy_items": [
        {
          "name": "Wheat",
          "quantity": 5,
          "unit": "kg",
          "base_price_inr": 150
        }
      ]
    }
  ]
}
```

---

### 32. Get Remedies for Planet
**Endpoint:** `GET /dasha/planets/{planet}/remedies`  
**Backend:** `src/api/vedic_astrology.py::get_planet_remedies()` → `src/services/planetary_mapping_service.py::get_remedy_items_for_planet()`  
**Used By:** Custom dasha donation page  
**Flow:** User selects planet → Fetch remedies → Display options  
**Path Parameters:**
- `planet`: Planet name (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu)

**Response:**
```json
{
  "planet": "Jupiter",
  "remedy_items": [
    {
      "name": "Yellow Channa Daal",
      "quantity": 5,
      "unit": "kg",
      "base_price_inr": 120,
      "equivalent_amount": 600
    },
    {
      "name": "Yellow Cloth",
      "quantity": 1,
      "unit": "meter",
      "base_price_inr": 200,
      "equivalent_amount": 200
    }
  ],
  "associated_causes": ["Education", "Child Welfare", "Religious"]
}
```

---

### 33. Add NGO Dasha Tags
**Endpoint:** `POST /ngos/{ngo_id}/dasha-tags`  
**Backend:** `src/api/ngo.py::add_dasha_tags()` → `src/services/planetary_mapping_service.py::tag_ngo_with_dasha()`  
**Used By:** NGO profile page (admin section)  
**Flow:** NGO admin selects planets and remedy types → Submit → Store tags  
**Path Parameters:**
- `ngo_id`: NGO ID

**Request:**
```json
{
  "planet": "Jupiter",
  "remedy_types": ["Food Grains", "Education Materials"]
}
```
**Response:**
```json
{
  "id": "string",
  "ngo_id": "string",
  "planet": "Jupiter",
  "remedy_types": ["Food Grains", "Education Materials"],
  "created_at": "datetime"
}
```

---

### 34. Get NGO Dasha Tags
**Endpoint:** `GET /ngos/{ngo_id}/dasha-tags`  
**Backend:** `src/api/ngo.py::get_dasha_tags()` → `src/services/planetary_mapping_service.py::get_ngo_dasha_tags()`  
**Used By:** NGO profile page, NGO detail page  
**Flow:** Page load → Fetch dasha tags → Display badges  
**Path Parameters:**
- `ngo_id`: NGO ID

**Response:**
```json
{
  "tags": [
    {
      "id": "string",
      "planet": "Jupiter",
      "remedy_types": ["Food Grains", "Education Materials"],
      "created_at": "datetime"
    }
  ]
}
```

---

### 35. Search NGOs by Dasha (Enhanced)
**Endpoint:** `GET /search/ngos`  
**Backend:** `src/api/search.py::search_ngos()` → `src/services/search_service.py::search_ngos()`  
**Used By:** Search page with dasha filter  
**Flow:** User selects dasha planet → Filter NGOs → Display results  
**Query Parameters (in addition to existing):**
- `dasha_planet` (optional): Filter by planet (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu)
- `has_dasha_tags` (optional): Boolean to filter only NGOs with dasha tags
- `remedy_type` (optional): Filter by remedy type

**Response:** Same as regular search, but results prioritized by dasha match

---

### 36. Create Dasha-Based Donation (Enhanced)
**Endpoint:** `POST /api/donations/one-time`  
**Backend:** `src/api/donation.py::create_one_time_donation()` → `src/services/donation_service.py::create_donation()`  
**Used By:** Donate page with dasha remedy option  
**Flow:** User donates from recommendation or custom dasha → Tag donation → Process  
**Request (extended):**
```json
{
  "ngo_id": "string",
  "amount": number,
  "currency": "INR",
  "payment_method": "string",
  "is_dasha_remedy": boolean,
  "dasha_planet": "Jupiter",
  "remedy_item_name": "5kg Yellow Channa Daal",
  "recommendation_id": "string (optional)"
}
```
**Response:** Donation object with dasha fields included

---

### 37. Get Donation History with Dasha Filter (Enhanced)
**Endpoint:** `GET /api/donations`  
**Backend:** `src/api/donation.py::get_donation_history()` → `src/services/donation_service.py::get_donation_history()`  
**Used By:** Dashboard, donation history page  
**Flow:** Page load → Fetch donations → Filter by dasha remedies  
**Query Parameters (in addition to existing):**
- `is_dasha_remedy` (optional): Boolean to filter dasha remedy donations
- `dasha_planet` (optional): Filter by specific planet

**Response:** Donation objects with dasha fields included

---

## Privacy & Settings APIs

### 38. Update Privacy Settings
**Endpoint:** `PUT /donors/me/privacy`  
**Backend:** `src/api/donor.py::update_privacy_settings()` → `src/services/donor_service.py::update_privacy_settings()`  
**Used By:** Privacy settings page  
**Flow:** User updates settings → Submit → Save preferences  
**Request:**
```json
{
  "show_name_on_donations": boolean,
  "allow_ngo_contact": boolean,
  "share_email_with_ngos": boolean
}
```
**Response:** Updated privacy settings object

---

### 39. Get Privacy Settings
**Endpoint:** `GET /donors/me/privacy`  
**Backend:** `src/api/donor.py::get_privacy_settings()` → `src/services/donor_service.py::get_donor_by_id()`  
**Used By:** Privacy settings page  
**Flow:** Page load → Fetch current settings → Display form  
**Response:** Privacy settings object

---

## Vedic Astrology Feature - Complete Flow Examples

### Flow 1: Donor Adds Birth Details and Gets Recommendations

1. **User navigates to profile page**
   - `GET /donors/me` - Fetch current profile

2. **User enters birth details**
   - Date of birth: 1990-05-15
   - Time of birth: 14:30:00
   - Place of birth: Mumbai, Maharashtra, India

3. **User submits birth details**
   - `PUT /donors/me/birth-details` - Store and geocode location
   - System encrypts sensitive data
   - System calculates coordinates (19.0760°N, 72.8777°E)

4. **System calculates dasha (background job)**
   - Uses vedicastro library
   - Calculates current Mahadasha: Jupiter (2020-2036)
   - Calculates current Antardasha: Venus (2023-2026)
   - Stores in database

5. **System generates recommendations**
   - Maps Jupiter → Education, Child Welfare causes
   - Maps Venus → Arts, Women Empowerment causes
   - Creates remedy items:
     - 5kg Yellow Channa Daal = ₹600
     - 1m White Cloth = ₹200
   - Finds matching NGOs with Jupiter/Venus tags
   - Calculates auspicious dates

6. **User views dashboard**
   - `GET /donors/me/dasha` - Display current periods
   - `GET /dasha/recommendations` - Show personalized recommendations

---

### Flow 2: Donor Makes Dasha-Based Donation

1. **User sees recommendation on dashboard**
   - Recommendation: "Jupiter remedy: 5kg yellow channa daal = ₹600"
   - Suggested NGOs: Child education NGOs with Jupiter tag
   - Auspicious dates: [2024-01-15, 2024-01-22]

2. **User clicks "Donate" on recommendation**
   - Pre-filled amount: ₹600
   - Pre-selected cause: Education
   - `GET /search/ngos?dasha_planet=Jupiter&causes=Education` - Fetch matching NGOs

3. **User selects NGO and confirms**
   - `POST /api/donations/one-time`
   ```json
   {
     "ngo_id": "ngo_123",
     "amount": 600,
     "payment_method": "UPI_VPA",
     "is_dasha_remedy": true,
     "dasha_planet": "Jupiter",
     "remedy_item_name": "5kg Yellow Channa Daal",
     "recommendation_id": "rec_456"
   }
   ```

4. **System processes donation**
   - Creates donation with dasha tags
   - Updates recommendation (increments donation count)
   - Initiates payment

5. **User completes payment**
   - Payment processed
   - Receipt generated (includes dasha remedy info)

6. **User views donation history**
   - `GET /api/donations?is_dasha_remedy=true` - Filter dasha donations
   - Donations marked with planet icon/badge

---

### Flow 3: Custom Dasha Selection (Without Birth Details)

1. **User navigates to "Donate by Dasha" page**
   - `GET /dasha/planets` - Fetch all 9 planets

2. **User selects planet (e.g., Saturn)**
   - `GET /dasha/planets/Saturn/remedies` - Fetch remedy items
   - Display:
     - Black Gram (5kg) = ₹180
     - Iron Items = ₹500
   - Associated causes: Labor Welfare, Elderly Care

3. **User selects remedy item**
   - `GET /search/ngos?dasha_planet=Saturn&causes=Elderly Care` - Find NGOs

4. **User donates**
   - `POST /api/donations/one-time`
   ```json
   {
     "ngo_id": "ngo_789",
     "amount": 180,
     "payment_method": "UPI_VPA",
     "is_dasha_remedy": true,
     "dasha_planet": "Saturn",
     "remedy_item_name": "5kg Black Gram"
   }
   ```
   - Note: No recommendation_id (custom selection)

---

### Flow 4: NGO Adds Dasha Tags

1. **NGO admin logs in**
   - `POST /auth/ngo/login` - Authenticate

2. **NGO admin navigates to profile**
   - `GET /ngo/{ngo_id}` - Fetch NGO details

3. **NGO admin clicks "Add Dasha Tags"**
   - `GET /dasha/planets` - Show planet selection

4. **NGO admin selects planets and remedy types**
   - Selected: Jupiter, Venus
   - Remedy types for Jupiter: Food Grains, Education Materials
   - Remedy types for Venus: Arts Materials, Women's Items

5. **NGO admin submits**
   - `POST /ngos/{ngo_id}/dasha-tags` (for Jupiter)
   ```json
   {
     "planet": "Jupiter",
     "remedy_types": ["Food Grains", "Education Materials"]
   }
   ```
   - `POST /ngos/{ngo_id}/dasha-tags` (for Venus)
   ```json
   {
     "planet": "Venus",
     "remedy_types": ["Arts Materials", "Women's Items"]
   }
   ```

6. **NGO profile updated**
   - `GET /ngos/{ngo_id}/dasha-tags` - Display tags on profile
   - NGO now appears in dasha-filtered searches

---

### Flow 5: Recurring Dasha Remedy Donation

1. **User sets up recurring donation from recommendation**
   - Recommendation: Jupiter remedy, ₹600/month

2. **User clicks "Set up Recurring"**
   - `POST /api/donations/recurring`
   ```json
   {
     "ngo_id": "ngo_123",
     "amount": 600,
     "frequency": "monthly",
     "payment_method": "UPI_VPA",
     "scheduling_type": "day_of_month",
     "scheduling_config": {
       "days_of_month": [1]
     },
     "is_dasha_remedy": true,
     "dasha_planet": "Jupiter"
   }
   ```

3. **System processes recurring donation**
   - Each execution tagged with Jupiter
   - Tracks remedy progress over time

4. **User views recurring donations**
   - `GET /api/donations/recurring` - Show all recurring
   - Dasha donations marked with planet badge

---

## Vedic Astrology Data Models

### Planetary Mappings

The system maintains mappings between planets and causes/remedies:

| Planet | Sanskrit | Causes | Remedy Items |
|--------|----------|--------|--------------|
| Sun | Surya | Education, Leadership | Wheat, Copper items, School supplies |
| Moon | Chandra | Healthcare, Women's health | White rice, Milk products, Silver items |
| Mars | Mangal | Disaster Relief, Emergency | Red lentils, Jaggery, Red clothing |
| Mercury | Budha | Education, Communication | Green gram, Green blankets, Food at temples |
| Jupiter | Brihaspati | Education, Child Welfare, Religious | Yellow channa daal, Turmeric, Gold |
| Venus | Shukra | Arts, Culture, Women Empowerment | White items, Sugar, Diamond |
| Saturn | Shani | Labor Welfare, Elderly Care | Black gram, Iron items, Medical supplies |
| Rahu | - | Technology, Innovation | Blue/black items, Road infrastructure, Eye surgery |
| Ketu | - | Spiritual, Meditation | Multi-colored items, Disability aids |

### Dasha Calculation

- **System:** Vimshottari Dasha (120-year cycle)
- **Mahadasha:** Major planetary period (6-20 years)
- **Antardasha:** Sub-period within Mahadasha (months to years)
- **Recalculation:** Every 30 days or when birth details updated
- **Library:** vedicastro Python library

### Recommendation Logic

1. Get donor's current Mahadasha and Antardasha
2. Map planets to causes and remedy items
3. Calculate equivalent amounts (base price × quantity)
4. Find NGOs matching causes with dasha tags
5. Prioritize Antardasha over Mahadasha
6. Calculate auspicious dates based on transits
7. Store recommendations with 90-day expiry

---

## Privacy & Security for Vedic Astrology

### Encrypted Data
- Date of birth (encrypted using Fernet)
- Time of birth (encrypted using Fernet)
- Encryption key stored in environment variables

### Non-Encrypted Data
- Place of birth (stored as text)
- Birth coordinates (latitude/longitude)
- Current dasha periods
- Dasha calculation timestamp

### Access Control
- Birth details accessible only to authenticated donor
- Dasha information not shared with NGOs
- Recommendations visible only to donor
- NGO sees only: donation amount, cause, anonymous flag

### Data Deletion
- Donor can delete birth details anytime
- Deleting birth details removes dasha calculations
- Deleting account removes all birth and dasha data
- Donation history preserved (dasha tags remain)

---

## Common UI Flow Patterns

### Donation Flow
1. User searches/browses NGOs (`GET /search/ngos`)
2. User selects NGO (`GET /ngo/{ngo_id}`)
3. User fills donation form
4. User submits donation (`POST /api/donations/one-time` or `/scheduled` or `/recurring`)
5. System initiates payment (`POST /api/payments/initiate/{donation_id}`)
6. User completes payment
7. System generates receipt (automatic)
8. User can view receipt (`GET /api/receipts`)

### Recurring Donation Management Flow
1. User views recurring donations (`GET /api/donations/recurring`)
2. User clicks edit on a donation
3. Modal opens with current settings
4. User modifies settings (amount, frequency, schedule)
5. User submits changes (`PUT /api/donations/recurring/{id}`)
6. System recalculates next payment date
7. Updated donation displayed in list

### Scheduled Donation Flow
1. User selects "Schedule for Later" option
2. User picks future date (Gregorian or Hindu calendar)
3. If Hindu calendar: Convert to Gregorian (`POST /api/calendar/hindu-to-gregorian`)
4. User submits (`POST /api/donations/scheduled`)
5. Donation stored with scheduled status
6. On scheduled date: System processes automatically
7. User can view/cancel before processing (`GET /api/donations/scheduled`, `DELETE /api/donations/scheduled/{id}`)

---

## Authentication Flow

All authenticated APIs require:
- **Header:** `Authorization: Bearer {token}`
- Token obtained from login API
- Token stored in localStorage
- Token sent with every authenticated request

### Token Management
- **Set Token:** After successful login
- **Get Token:** From localStorage on page load
- **Clear Token:** On logout
- **Refresh:** Token expires after configured time (typically 24 hours)

---

## Error Handling

All APIs return errors in consistent format:
```json
{
  "detail": "Error message",
  "error": "ERROR_CODE",
  "message": "User-friendly message"
}
```

Common HTTP Status Codes:
- **200:** Success
- **201:** Created
- **400:** Bad Request (validation error)
- **401:** Unauthorized (invalid/missing token)
- **403:** Forbidden (insufficient permissions)
- **404:** Not Found
- **500:** Internal Server Error

---

## API Client Implementation

The UI uses a centralized API client (`src/static/js/api.js`) that:
1. Manages authentication tokens
2. Adds authorization headers automatically
3. Handles JSON serialization/deserialization
4. Provides consistent error handling
5. Exposes typed methods for each endpoint

Example usage:
```javascript
// Login
await api.login(phoneNumber, password);

// Create donation
const donation = await api.createDonation(donationData);

// Get receipts
const receipts = await api.getReceipts({ ngo_id: ngoId });
```

---

## Backend Implementation Reference

### File Structure

```
src/
├── api/                    # API route handlers (FastAPI endpoints)
│   ├── auth.py            # Authentication endpoints
│   ├── donor.py           # Donor management endpoints
│   ├── ngo.py             # NGO management endpoints
│   ├── donation.py        # Donation endpoints (one-time, scheduled, recurring)
│   ├── calendar.py        # Calendar conversion endpoints
│   ├── payment.py         # Payment processing endpoints
│   ├── receipt.py         # Receipt generation endpoints
│   ├── search.py          # NGO search endpoints
│   ├── rating.py          # NGO rating endpoints
│   └── fraud.py           # Fraud detection endpoints
│
├── services/              # Business logic layer
│   ├── auth_service.py           # Authentication & token management
│   ├── donor_service.py          # Donor operations
│   ├── ngo_service.py            # NGO operations
│   ├── donation_service.py       # Donation processing
│   ├── scheduling_engine.py      # Next payment date calculation
│   ├── calendar_converter.py     # Hindu-Gregorian conversion
│   ├── payment_service.py        # Payment gateway integration
│   ├── receipt_service.py        # Receipt generation
│   ├── search_service.py         # Search & filtering
│   ├── rating_service.py         # Rating calculation
│   └── fraud_detection_service.py # Fraud detection
│
├── models/                # Database models (SQLAlchemy)
│   ├── donor.py
│   ├── ngo.py
│   ├── donation.py
│   ├── receipt.py
│   └── ...
│
└── schemas/               # Request/Response schemas (Pydantic)
    ├── auth.py
    ├── donor.py
    ├── donation.py
    └── ...
```

### Common Implementation Pattern

Each API endpoint follows this pattern:

1. **API Route Handler** (`src/api/*.py`)
   - Receives HTTP request
   - Validates request data (Pydantic schemas)
   - Authenticates user (middleware)
   - Calls service layer
   - Returns response

2. **Service Layer** (`src/services/*.py`)
   - Contains business logic
   - Interacts with database (via models)
   - Performs calculations
   - Handles errors
   - Returns data

3. **Database Models** (`src/models/*.py`)
   - SQLAlchemy ORM models
   - Define table structure
   - Relationships between entities

4. **Schemas** (`src/schemas/*.py`)
   - Pydantic models for validation
   - Request/Response formats
   - Data transformation

### Key Service Functions

#### Donation Service (`src/services/donation_service.py`)
- `create_donation()` - Create one-time donation
- `create_scheduled_donation()` - Create scheduled donation
- `setup_recurring_donation()` - Create recurring donation
- `update_recurring_donation()` - Update recurring settings
- `cancel_recurring_donation()` - Cancel recurring donation
- `get_donation_history()` - Fetch donation history

#### Scheduling Engine (`src/services/scheduling_engine.py`)
- `calculate_next_date()` - Calculate next payment date
- `_calculate_specific_dates()` - Handle specific dates pattern
- `_calculate_hindu_specific_dates()` - Handle Hindu calendar dates
- `_find_next_hindu_specific_date()` - Find next Hindu date occurrence

#### Calendar Converter (`src/services/calendar_converter.py`)
- `hindu_to_gregorian()` - Convert Hindu to Gregorian date
- `gregorian_to_hindu()` - Convert Gregorian to Hindu date
- `get_hindu_months()` - Get list of Hindu months

#### Auth Service (`src/services/auth_service.py`)
- `authenticate_donor()` - Validate credentials
- `create_tokens_and_session()` - Generate JWT tokens
- `refresh_access_token()` - Refresh expired token

### Authentication Middleware

**File:** `src/middleware/auth.py`

Functions:
- `get_current_active_user()` - Verify JWT token and return user
- `require_role()` - Check user has required role
- `AuthenticatedUser` - User object with ID, role, session

All authenticated endpoints use:
```python
current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))]
```

---

## Notes

- All dates are in ISO 8601 format (YYYY-MM-DD)
- All amounts are in INR (Indian Rupees)
- All timestamps are in UTC
- Array parameters in query strings are sent as multiple parameters with same key
- File downloads return binary data with appropriate Content-Type headers
