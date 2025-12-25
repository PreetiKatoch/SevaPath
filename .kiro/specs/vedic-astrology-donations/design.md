# Design Document - Vedic Astrology Donation Feature

## Overview

This document describes the design for integrating Vedic astrology-based donation recommendations into the NGO Donation Platform. The feature calculates donors' current Mahadasha and Antardasha periods using their birth details, then provides personalized donation recommendations including traditional remedy items and their monetary equivalents.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────┐
│  Frontend (React)                        │
│  - Birth details form                    │
│  - Dasha display                         │
│  - Remedy recommendations                │
│  - Dasha filter for NGO search          │
└─────────────────────────────────────────┘
              ↓ HTTPS/REST API
┌─────────────────────────────────────────┐
│  API Layer (FastAPI)                     │
│  - /donors/me/birth-details (PUT)       │
│  - /donors/me/dasha (GET)                │
│  - /dasha/recommendations (GET)          │
│  - /dasha/planets (GET)                  │
│  - /ngos/search?dasha_planet=jupiter    │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Service Layer                           │
│  - VedicAstrologyService                 │
│  - DashaCalculationService               │
│  - RemedyRecommendationService           │
│  - PlanetaryMappingService               │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  External Library                        │
│  - vedicastro (Dasha calculations)       │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Database (PostgreSQL)                   │
│  - donors (extended with birth fields)   │
│  - dasha_recommendations                 │
│  - planetary_remedy_mappings             │
│  - ngo_dasha_tags                        │
└─────────────────────────────────────────┘
```

---

## Components and Interfaces

### 1. Database Schema Extensions

#### Extended Donors Table

```sql
ALTER TABLE donors ADD COLUMN date_of_birth DATE NULL;
ALTER TABLE donors ADD COLUMN time_of_birth TIME NULL;
ALTER TABLE donors ADD COLUMN place_of_birth VARCHAR(200) NULL;
ALTER TABLE donors ADD COLUMN birth_latitude FLOAT NULL;
ALTER TABLE donors ADD COLUMN birth_longitude FLOAT NULL;
ALTER TABLE donors ADD COLUMN current_mahadasha VARCHAR(50) NULL;
ALTER TABLE donors ADD COLUMN current_antardasha VARCHAR(50) NULL;
ALTER TABLE donors ADD COLUMN mahadasha_start_date DATE NULL;
ALTER TABLE donors ADD COLUMN mahadasha_end_date DATE NULL;
ALTER TABLE donors ADD COLUMN antardasha_start_date DATE NULL;
ALTER TABLE donors ADD COLUMN antardasha_end_date DATE NULL;
ALTER TABLE donors ADD COLUMN dasha_last_calculated TIMESTAMP NULL;
```

#### New Table: dasha_recommendations

```sql
CREATE TABLE dasha_recommendations (
    id VARCHAR(36) PRIMARY KEY,
    donor_id VARCHAR(36) REFERENCES donors(id),
    mahadasha_planet VARCHAR(50) NOT NULL,
    antardasha_planet VARCHAR(50),
    remedy_item_name VARCHAR(200) NOT NULL,
    remedy_item_quantity VARCHAR(100),
    remedy_item_unit VARCHAR(50),
    equivalent_amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    recommended_cause VARCHAR(100),
    description TEXT,
    auspicious_dates JSON,
    priority INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL,
    expires_at TIMESTAMP,
    INDEX idx_donor_active (donor_id, is_active),
    INDEX idx_planets (mahadasha_planet, antardasha_planet)
);
```

#### New Table: planetary_remedy_mappings

```sql
CREATE TABLE planetary_remedy_mappings (
    id VARCHAR(36) PRIMARY KEY,
    planet VARCHAR(50) NOT NULL UNIQUE,
    associated_causes JSON NOT NULL,
    remedy_items JSON NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);
```

Example data:
```json
{
  "planet": "Jupiter",
  "associated_causes": ["Education", "Child Welfare", "Religious"],
  "remedy_items": [
    {
      "name": "Yellow Channa Daal",
      "quantity": 5,
      "unit": "kg",
      "base_price_inr": 120
    },
    {
      "name": "Yellow Cloth",
      "quantity": 1,
      "unit": "meter",
      "base_price_inr": 200
    }
  ]
}
```

#### New Table: ngo_dasha_tags

```sql
CREATE TABLE ngo_dasha_tags (
    id VARCHAR(36) PRIMARY KEY,
    ngo_id VARCHAR(36) REFERENCES ngos(id),
    planet VARCHAR(50) NOT NULL,
    remedy_types JSON,
    created_at TIMESTAMP NOT NULL,
    INDEX idx_ngo_planet (ngo_id, planet),
    INDEX idx_planet (planet)
);
```

---

### 2. Service Layer Components

#### VedicAstrologyService

**Responsibilities:**
- Interface with vedicastro library
- Calculate birth chart from birth details
- Extract Mahadasha and Antardasha periods
- Handle vedicastro errors gracefully

**Key Methods:**
```python
class VedicAstrologyService:
    def calculate_dasha_periods(
        self, 
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> DashaPeriods:
        """Calculate current Mahadasha and Antardasha"""
        
    def get_all_dasha_periods(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> List[DashaPeriod]:
        """Get complete 120-year dasha sequence"""
        
    def validate_birth_details(
        self,
        date_of_birth: date,
        time_of_birth: time,
        place: str
    ) -> ValidationResult:
        """Validate birth details before calculation"""
```

#### DashaCalculationService

**Responsibilities:**
- Orchestrate dasha calculations for donors
- Store and retrieve dasha information
- Handle calculation scheduling and refresh
- Encrypt/decrypt birth details

**Key Methods:**
```python
class DashaCalculationService:
    def update_donor_birth_details(
        self,
        donor_id: str,
        birth_details: BirthDetails
    ) -> Donor:
        """Update and encrypt birth details"""
        
    def calculate_and_store_dasha(
        self,
        donor_id: str
    ) -> DashaPeriods:
        """Calculate and store current dasha"""
        
    def get_donor_dasha(
        self,
        donor_id: str,
        force_recalculate: bool = False
    ) -> DashaPeriods:
        """Get donor's current dasha"""
        
    def is_dasha_outdated(
        self,
        last_calculated: datetime
    ) -> bool:
        """Check if dasha needs recalculation"""
```

#### RemedyRecommendationService

**Responsibilities:**
- Generate donation recommendations based on dasha
- Calculate equivalent amounts for remedy items
- Rank and prioritize recommendations
- Generate auspicious timing suggestions

**Key Methods:**
```python
class RemedyRecommendationService:
    def generate_recommendations(
        self,
        donor_id: str
    ) -> List[DashaRecommendation]:
        """Generate personalized recommendations"""
        
    def get_remedy_items_for_planet(
        self,
        planet: str
    ) -> List[RemedyItem]:
        """Get traditional remedy items for planet"""
        
    def calculate_equivalent_amount(
        self,
        remedy_item: RemedyItem
    ) -> Decimal:
        """Calculate current market equivalent"""
        
    def find_matching_ngos(
        self,
        planet: str,
        causes: List[str]
    ) -> List[NGO]:
        """Find NGOs matching dasha requirements"""
```

#### PlanetaryMappingService

**Responsibilities:**
- Manage planet-to-cause mappings
- Handle NGO dasha tags
- Provide planetary information

**Key Methods:**
```python
class PlanetaryMappingService:
    def get_causes_for_planet(
        self,
        planet: str
    ) -> List[str]:
        """Get associated causes for planet"""
        
    def get_all_planets(self) -> List[Planet]:
        """Get all nine planets with descriptions"""
        
    def tag_ngo_with_dasha(
        self,
        ngo_id: str,
        planet: str,
        remedy_types: List[str]
    ) -> NGODashaTag:
        """Tag NGO with dasha planet"""
        
    def search_ngos_by_dasha(
        self,
        planet: str,
        remedy_type: Optional[str] = None
    ) -> List[NGO]:
        """Search NGOs by dasha tags"""
```

---

## Data Models

### Python Models (Pydantic Schemas)

```python
from pydantic import BaseModel, Field
from datetime import date, time, datetime
from decimal import Decimal
from typing import List, Optional

class BirthDetails(BaseModel):
    date_of_birth: date
    time_of_birth: time
    place_of_birth: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class DashaPeriod(BaseModel):
    planet: str
    start_date: date
    end_date: date
    is_current: bool = False

class DashaPeriods(BaseModel):
    mahadasha: DashaPeriod
    antardasha: DashaPeriod
    calculated_at: datetime

class RemedyItem(BaseModel):
    name: str
    quantity: float
    unit: str
    base_price_inr: Decimal
    equivalent_amount: Decimal

class DashaRecommendation(BaseModel):
    id: str
    mahadasha_planet: str
    antardasha_planet: Optional[str]
    remedy_item: RemedyItem
    recommended_cause: str
    description: str
    auspicious_dates: List[date]
    priority: int
    matching_ngos: List[str]  # NGO IDs

class Planet(BaseModel):
    name: str
    sanskrit_name: str
    description: str
    associated_causes: List[str]
    remedy_items: List[RemedyItem]

class NGODashaTag(BaseModel):
    ngo_id: str
    planet: str
    remedy_types: List[str]
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Birth Detail Encryption Consistency
*For any* donor with birth details, encrypting then decrypting the date of birth and time of birth should return the original values.
**Validates: Requirements 1.5, 6.1**

### Property 2: Dasha Calculation Determinism
*For any* set of valid birth details (date, time, location), calculating the dasha twice should produce identical Mahadasha and Antardasha results.
**Validates: Requirements 2.1, 2.2**

### Property 3: Dasha Period Continuity
*For any* complete dasha sequence, the end date of one period should equal the start date of the next period with no gaps or overlaps.
**Validates: Requirements 2.2**

### Property 4: Recommendation Expiry Consistency
*For any* recommendation with an expiry date, if the current date is after the expiry date, the recommendation should be marked as inactive.
**Validates: Requirements 7.2**

### Property 5: Equivalent Amount Positivity
*For any* remedy item with a positive base price and positive quantity, the calculated equivalent amount should be positive.
**Validates: Requirements 3.3, 3.4**

### Property 6: NGO Dasha Tag Uniqueness
*For any* NGO and planet combination, there should be at most one active dasha tag record.
**Validates: Requirements 10.1, 10.3**

### Property 7: Recommendation Planet Matching
*For any* generated recommendation, the recommended causes should be in the set of causes associated with either the Mahadasha or Antardasha planet.
**Validates: Requirements 3.2, 8.2**

### Property 8: Birth Detail Validation
*For any* date of birth, if it is in the future or before 1900, validation should reject it.
**Validates: Requirements 12.1**

### Property 9: Dasha Recalculation Trigger
*For any* donor whose birth details are updated, the dasha_last_calculated timestamp should be set to null or the dasha should be recalculated.
**Validates: Requirements 2.4**

### Property 10: Custom Dasha Donation Tagging
*For any* donation made via custom dasha selection, the donation's dasha tag should match the selected planet, not the donor's current dasha.
**Validates: Requirements 11.5**

---

## Error Handling

### vedicastro Library Errors
- **Error**: Invalid birth data format
- **Handling**: Validate inputs before calling library, return user-friendly error
- **Fallback**: Store partial birth details, mark dasha as uncalculable

### Geocoding Failures
- **Error**: Cannot convert place name to coordinates
- **Handling**: Suggest alternative place names, allow manual coordinate entry
- **Fallback**: Store place name, mark coordinates as pending

### Calculation Timeouts
- **Error**: Dasha calculation takes >5 seconds
- **Handling**: Queue calculation as background task, notify donor when complete
- **Fallback**: Show "Calculating..." status in UI

### Missing Planetary Mappings
- **Error**: No remedy items defined for a planet
- **Handling**: Use default general charity recommendation
- **Fallback**: Allow donation without specific remedy item

---

## Testing Strategy

### Unit Tests
- Test birth detail encryption/decryption
- Test date validation logic
- Test equivalent amount calculations
- Test planetary mapping lookups
- Test recommendation filtering logic

### Property-Based Tests
- Property 1: Birth detail round-trip (Hypothesis)
- Property 2: Dasha calculation determinism (Hypothesis)
- Property 5: Equivalent amount positivity (Hypothesis)
- Property 8: Birth date validation (Hypothesis)

### Integration Tests
- Test vedicastro library integration
- Test complete dasha calculation flow
- Test recommendation generation end-to-end
- Test NGO search with dasha filters

### Manual Testing
- Verify dasha calculations against known birth charts
- Test UI flow for entering birth details
- Verify remedy item displays correctly
- Test custom dasha selection

---

## Security Considerations

### Data Encryption
- Birth date and time encrypted using Fernet (same as PAN/Aadhaar)
- Encryption key stored securely in environment variables
- Decryption only when needed for calculations

### Access Control
- Birth details accessible only to authenticated donor
- Dasha information not shared with NGOs without consent
- Admin access logged for audit

### Privacy
- Birth details optional - feature is opt-in
- Clear privacy policy for astrological data
- Donor can delete birth details anytime

---

## Performance Considerations

### Caching
- Cache planetary mappings (rarely change)
- Cache dasha calculations for 30 days
- Cache remedy item prices for 24 hours

### Async Processing
- Queue dasha calculations as background tasks
- Batch process dasha updates for multiple donors
- Pre-calculate recommendations during off-peak hours

### Database Indexing
- Index on donor_id for quick dasha lookup
- Index on planet for NGO dasha tag searches
- Index on is_active for filtering active recommendations

---

## Deployment Considerations

### Library Installation
```bash
pip install vedicastro
```

### Database Migrations
- Migration 011: Add birth detail columns to donors
- Migration 012: Create dasha_recommendations table
- Migration 013: Create planetary_remedy_mappings table
- Migration 014: Create ngo_dasha_tags table

### Configuration
```env
# .env
ENABLE_VEDIC_ASTROLOGY=True
DASHA_CACHE_DURATION_DAYS=30
REMEDY_PRICE_UPDATE_HOURS=24
```

### Monitoring
- Track dasha calculation success rate
- Monitor vedicastro library errors
- Alert on calculation timeouts
- Track recommendation acceptance rate

---

## Future Enhancements

1. **Full Birth Chart Display**: Show complete Kundali visualization
2. **Transit Alerts**: Notify donors of significant planetary transits
3. **Personalized Timing**: Calculate donor-specific muhurta for donations
4. **Multiple Dasha Systems**: Support Yogini, Ashtottari dasha systems
5. **Astrologer Consultation**: Connect donors with astrologers for detailed readings
6. **Remedy Tracking**: Track completion of multi-part remedies
7. **Family Dashas**: Calculate and track dashas for family members

---

## Dependencies

- **vedicastro**: ^0.1.0 (Vedic astrology calculations)
- **geopy**: ^2.3.0 (Geocoding for place names)
- **python-dateutil**: ^2.8.2 (Date calculations)
- **cryptography**: ^44.0.0 (Birth detail encryption - already installed)

---

## Integration with Existing Flows

### 1. Donor Registration/Profile Flow

**Existing Flow:**
```
Donor Registration → Enter basic details → Create account → Profile page
```

**Enhanced Flow:**
```
Donor Registration → Enter basic details → Create account → Profile page
                                                              ↓
                                                    [Optional] Add Birth Details
                                                              ↓
                                                    System calculates Dasha
                                                              ↓
                                                    Show personalized recommendations
```

**Changes:**
- Add optional "Birth Details" section to donor profile
- Fields: Date of Birth, Time of Birth, Place of Birth
- Show "Enable Vedic Astrology Recommendations" toggle
- If enabled and details complete → auto-calculate dasha
- Display current Mahadasha/Antardasha on profile

---

### 2. One-Time Donation Flow

**Existing Flow:**
```
Browse NGOs → Select NGO → Choose amount → Select payment method → Donate
```

**Enhanced Flow (Option A - Personal Dasha):**
```
Browse NGOs → [See Dasha Recommendation Badge] → Select NGO → 
Choose amount [Pre-filled with remedy equivalent] → 
[Optional] Mark as "Dasha Remedy Donation" → 
Select payment method → Donate
```

**Enhanced Flow (Option B - Custom Dasha):**
```
Filter by Dasha → Select Planet (e.g., Jupiter) → 
See remedy items (e.g., "5kg yellow channa daal = ₹600") →
Browse matching NGOs → Select NGO → 
Amount pre-filled → Mark as remedy for selected planet → Donate
```

**Changes to Donation Model:**
```python
# Add to donations table
dasha_planet VARCHAR(50) NULL  # Planet this donation is for
is_dasha_remedy BOOLEAN DEFAULT FALSE
remedy_item_name VARCHAR(200) NULL
```

**Changes to Donation API:**
```python
# POST /api/donations/one-time
{
  "ngo_id": "...",
  "amount": 600,
  "payment_method": "UPI_VPA",
  "is_dasha_remedy": true,  # NEW
  "dasha_planet": "Jupiter",  # NEW
  "remedy_item_name": "5kg Yellow Channa Daal"  # NEW (optional)
}
```

---

### 3. Recurring Donation Flow

**Existing Flow:**
```
Select NGO → Choose amount → Select frequency → Configure schedule → Create recurring
```

**Enhanced Flow:**
```
[Optional] Start from Dasha Recommendation →
Select NGO → 
Choose amount [Can use remedy equivalent] →
Select frequency → 
Configure schedule [Can align with auspicious days] →
[Optional] Mark as ongoing dasha remedy →
Create recurring
```

**Changes:**
- Add "Dasha Remedy" checkbox to recurring donation form
- If checked, store dasha_planet with recurring donation
- Each execution of recurring donation tagged with same dasha info
- Show "Remedy Progress" - how many remedy donations completed

**Changes to Recurring Donations:**
```python
# Add to recurring_donations table
dasha_planet VARCHAR(50) NULL
is_dasha_remedy BOOLEAN DEFAULT FALSE
```

---

### 4. Scheduled Donation Flow

**Existing Flow:**
```
Select NGO → Choose amount → Pick future date → Schedule donation
```

**Enhanced Flow:**
```
[Optional] Start from Dasha Recommendation with auspicious dates →
Select NGO →
Choose amount [Can use remedy equivalent] →
Pick date [Auspicious dates highlighted] →
[Optional] Mark as dasha remedy →
Schedule donation
```

**Changes:**
- Highlight auspicious dates in date picker if donor has dasha info
- Add "Dasha Remedy" checkbox
- Store dasha info with scheduled donation

**Changes to Scheduled Donations:**
```python
# Add to scheduled_donations table
dasha_planet VARCHAR(50) NULL
is_dasha_remedy BOOLEAN DEFAULT FALSE
is_auspicious_date BOOLEAN DEFAULT FALSE
```

---

### 5. NGO Onboarding Flow

**Existing Flow:**
```
NGO Registration → Enter details → Select causes → Upload documents → Submit for approval
```

**Enhanced Flow:**
```
NGO Registration → Enter details → Select causes → 
[NEW] Select Dasha Tags (optional) →
  - Which planets do you support? (checkboxes for 9 planets)
  - What remedy types? (food grains, clothing, education, medical, etc.)
Upload documents → Submit for approval
```

**Changes to NGO Model:**
- No changes to ngos table itself
- New ngo_dasha_tags table (already in design)
- NGO can add/edit dasha tags anytime from profile

**NGO Profile Enhancement:**
```
NGO Profile Page:
├── Basic Info
├── Causes
├── Documents
└── [NEW] Dasha & Remedy Tags
    ├── Supported Planets: [Jupiter] [Venus] [Moon]
    └── Remedy Types: [Food Grains] [Education Materials]
```

---

### 6. NGO Search/Browse Flow

**Existing Flow:**
```
Search page → Enter text/filters → Select causes → View results → Select NGO
```

**Enhanced Flow (Option A - With Personal Dasha):**
```
Search page → [See "Recommended for Your Dasha" section at top] →
Enter text/filters → Select causes → 
[NEW] Filter by Dasha Planet →
View results [Dasha-matched NGOs highlighted] →
Select NGO
```

**Enhanced Flow (Option B - Custom Dasha):**
```
Search page → [NEW] "Donate by Dasha/Remedy" tab →
Select Planet → See remedy items →
View matching NGOs → Select NGO
```

**Changes to Search API:**
```python
# GET /search/ngos
# Add new query parameters:
?dasha_planet=Jupiter  # Filter by planet
?has_dasha_tags=true   # Only NGOs with dasha tags
?sort_by=dasha_match   # Sort by dasha relevance
```

---

### 7. Donor Dashboard Flow

**Existing Flow:**
```
Dashboard → View donation history → View receipts → View recurring donations
```

**Enhanced Flow:**
```
Dashboard → 
[NEW] Dasha Overview Card (if birth details provided):
  - Current Mahadasha: Jupiter (2020-2036)
  - Current Antardasha: Venus (2023-2026)
  - Recommended Remedies: [View]
  - Remedy Donations Made: 3 of 5 recommended
→ View donation history [Dasha donations marked with icon] →
→ View receipts [Can filter by dasha remedies] →
→ View recurring donations [Shows dasha tags]
```

**New Dashboard Widgets:**
1. **Dasha Overview** - Current periods and quick stats
2. **Remedy Recommendations** - Top 3 personalized suggestions
3. **Remedy Progress** - Visual progress of completed remedies

---

## Data Flow Diagrams

### Flow 1: Donor Adds Birth Details

```
Donor Profile Page
      ↓
Enter Birth Details (date, time, place)
      ↓
Submit → API: PUT /donors/me/birth-details
      ↓
DashaCalculationService.update_donor_birth_details()
      ↓
Encrypt birth details → Store in donors table
      ↓
Trigger background job: Calculate Dasha
      ↓
VedicAstrologyService.calculate_dasha_periods()
      ↓
Store Mahadasha/Antardasha in donors table
      ↓
RemedyRecommendationService.generate_recommendations()
      ↓
Store recommendations in dasha_recommendations table
      ↓
Return success → Show "Dasha calculated!" message
```

### Flow 2: Donor Makes Dasha-Based Donation

```
Dashboard → See Recommendation: "Jupiter remedy: 5kg yellow daal = ₹600"
      ↓
Click "Donate" → Pre-filled form:
  - Amount: ₹600
  - Suggested NGOs: [Child education NGOs with Jupiter tag]
      ↓
Select NGO → Confirm donation
      ↓
API: POST /api/donations/one-time
{
  "amount": 600,
  "ngo_id": "...",
  "is_dasha_remedy": true,
  "dasha_planet": "Jupiter",
  "remedy_item_name": "5kg Yellow Channa Daal"
}
      ↓
DonationService.create_donation()
      ↓
Store donation with dasha tags
      ↓
Update recommendation: increment donation_count
      ↓
Initiate payment → Complete donation
      ↓
Generate receipt (includes remedy info)
```

### Flow 3: NGO Adds Dasha Tags

```
NGO Profile Page → Edit Profile
      ↓
Navigate to "Dasha & Remedy Tags" section
      ↓
Select planets: [✓] Jupiter [✓] Venus [ ] Mars
Select remedy types: [✓] Food Grains [✓] Education
      ↓
Submit → API: POST /ngos/{ngo_id}/dasha-tags
      ↓
PlanetaryMappingService.tag_ngo_with_dasha()
      ↓
Store in ngo_dasha_tags table
      ↓
NGO now appears in dasha-filtered searches
```

---

## API Endpoints Summary

| Endpoint | Method | Purpose | Integration Point |
|----------|--------|---------|-------------------|
| `/donors/me/birth-details` | PUT | Update birth details | Donor profile page |
| `/donors/me/birth-details` | GET | Get birth details | Donor profile page |
| `/donors/me/dasha` | GET | Get current dasha | Dashboard, profile |
| `/dasha/recommendations` | GET | Get personalized recommendations | Dashboard, donation flow |
| `/dasha/planets` | GET | Get all planets with info | Dasha filter page |
| `/dasha/planets/{planet}/remedies` | GET | Get remedy items for planet | Dasha filter page |
| `/ngos/search?dasha_planet={planet}` | GET | Search NGOs by dasha tag | NGO search (enhanced) |
| `/ngos/{ngo_id}/dasha-tags` | POST | Add dasha tag to NGO | NGO profile (enhanced) |
| `/ngos/{ngo_id}/dasha-tags` | GET | Get NGO's dasha tags | NGO detail page |
| `/donations` | POST | Create donation (extended) | All donation flows |

---

## Conclusion

This design provides a comprehensive solution for integrating Vedic astrology-based donation recommendations while maintaining security, performance, and user privacy. The modular architecture allows for future enhancements while keeping the core functionality focused and testable.
