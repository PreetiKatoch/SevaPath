# Requirements Document - Vedic Astrology Donation Feature

## Introduction

This feature enables donors to receive personalized donation recommendations based on their Hindu Grah Dasha (planetary periods) calculated using Vedic astrology. The system will use the donor's birth details (date, time, and place of birth) to calculate their current Mahadasha and Antardasha periods, then provide tailored donation suggestions to remedy negative planetary influences and enhance positive ones.

## Glossary

- **Donor**: A registered user who makes donations through the platform
- **Mahadasha**: The major planetary period in Vedic astrology, lasting several years
- **Antardasha**: The sub-period within a Mahadasha, lasting months to years
- **Grah**: Planet in Vedic astrology (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu)
- **Navagraha**: The nine planets in Vedic astrology
- **Dasha System**: The Vimshottari Dasha system used to calculate planetary periods
- **Birth Chart**: Astrological chart calculated from birth date, time, and location
- **Remedy**: Astrological remedy through charitable donations to mitigate negative planetary effects
- **Remedy Item**: Traditional items donated for planetary remedies (e.g., grains, clothing, food items)
- **Equivalent Amount**: Monetary value of traditional remedy items at current market prices
- **Dasha Tags**: Metadata tags on NGOs indicating which planetary remedies they support
- **vedicastro**: Python library for Vedic astrology calculations
- **System**: The NGO Donation Platform backend application

---

## Requirements

### Requirement 1: Birth Details Management

**User Story:** As a donor, I want to provide and update my birth details in my profile, so that the system can calculate my astrological periods and provide personalized donation recommendations.

#### Acceptance Criteria

1. WHEN a donor updates their profile THEN the system SHALL accept date of birth, time of birth, and place of birth as optional fields
2. WHEN a donor provides place of birth THEN the system SHALL convert it to latitude and longitude coordinates for astrological calculations
3. WHEN birth details are incomplete THEN the system SHALL store partial information and indicate that dasha calculations cannot be performed
4. WHEN a donor updates birth details THEN the system SHALL recalculate their current dasha periods within 24 hours
5. WHEN birth details are stored THEN the system SHALL encrypt sensitive birth information (date and time) using the same encryption as PII data

---

### Requirement 2: Dasha Calculation

**User Story:** As a donor, I want the system to automatically calculate my current Mahadasha and Antardasha periods, so that I can receive relevant donation recommendations.

#### Acceptance Criteria

1. WHEN a donor provides complete birth details (date, time, place) THEN the system SHALL calculate their current Mahadasha and Antardasha using the vedicastro library
2. WHEN dasha calculation is performed THEN the system SHALL use the Vimshottari Dasha system with 120-year cycle
3. WHEN dasha periods are calculated THEN the system SHALL store the current Mahadasha planet, Antardasha planet, and calculation timestamp
4. WHEN birth details are updated THEN the system SHALL invalidate previous dasha calculations and recalculate
5. WHEN dasha calculation fails due to invalid birth data THEN the system SHALL log the error and notify the donor that calculations could not be completed

---

### Requirement 3: Donation Recommendations Based on Dasha

**User Story:** As a donor, I want to receive personalized donation recommendations based on my current planetary periods, so that I can make donations that serve as astrological remedies.

#### Acceptance Criteria

1. WHEN a donor has valid dasha calculations THEN the system SHALL generate donation recommendations based on their current Mahadasha and Antardasha
2. WHEN generating recommendations THEN the system SHALL map each planet to specific causes (e.g., Sun → Education, Moon → Healthcare, Mars → Disaster Relief)
3. WHEN generating recommendations THEN the system SHALL specify traditional remedy items with quantities (e.g., "5 kg yellow channa daal for Brihaspati/Jupiter") and their monetary equivalent
4. WHEN displaying remedy items THEN the system SHALL show both the traditional item description and the equivalent donation amount
5. WHEN calculating equivalent amounts THEN the system SHALL use current market prices for traditional remedy items
6. WHEN generating recommendations THEN the system SHALL suggest auspicious days for donations based on planetary transits
7. WHEN multiple recommendations exist THEN the system SHALL prioritize based on current Antardasha over Mahadasha
8. WHEN recommendations are generated THEN the system SHALL provide explanatory text describing the astrological reasoning

---

### Requirement 4: Viewing Dasha Information

**User Story:** As a donor, I want to view my current astrological periods and their meanings, so that I can understand the basis for donation recommendations.

#### Acceptance Criteria

1. WHEN a donor requests their dasha information THEN the system SHALL display their current Mahadasha planet, start date, and end date
2. WHEN a donor requests their dasha information THEN the system SHALL display their current Antardasha planet, start date, and end date
3. WHEN displaying dasha information THEN the system SHALL provide a brief description of each planetary period's general effects
4. WHEN birth details are incomplete THEN the system SHALL display a message indicating that dasha calculations require complete birth information
5. WHEN dasha calculations are outdated (>30 days old) THEN the system SHALL automatically recalculate before displaying

---

### Requirement 5: Dasha-Based Donation Tracking

**User Story:** As a donor, I want the system to track which donations I made for dasha remedies, so that I can see my spiritual giving history.

#### Acceptance Criteria

1. WHEN a donor makes a donation from a dasha recommendation THEN the system SHALL tag the donation with the associated Mahadasha and Antardasha
2. WHEN a donor views their donation history THEN the system SHALL indicate which donations were made for dasha remedies
3. WHEN a donor views dasha recommendations THEN the system SHALL show how many remedy donations they have made for the current period
4. WHEN a dasha period ends THEN the system SHALL archive recommendations for that period but maintain donation history
5. WHEN generating donation receipts THEN the system SHALL optionally include the astrological purpose if the donation was dasha-based

---

### Requirement 6: Privacy and Data Protection

**User Story:** As a donor, I want my birth details to be kept private and secure, so that my sensitive personal information is protected.

#### Acceptance Criteria

1. WHEN birth details are stored THEN the system SHALL encrypt date of birth and time of birth using Fernet encryption
2. WHEN birth details are accessed THEN the system SHALL require donor authentication and authorization
3. WHEN a donor deletes their account THEN the system SHALL permanently delete all birth details and dasha calculations
4. WHEN displaying birth details in logs THEN the system SHALL mask sensitive information
5. WHEN sharing donation information with NGOs THEN the system SHALL NOT include birth details or dasha information unless explicitly consented

---

### Requirement 7: Recommendation Expiry and Refresh

**User Story:** As a donor, I want recommendations to stay current with my changing planetary periods, so that I always receive relevant suggestions.

#### Acceptance Criteria

1. WHEN a dasha period changes (Antardasha or Mahadasha transition) THEN the system SHALL automatically generate new recommendations
2. WHEN recommendations are older than 90 days THEN the system SHALL mark them as expired
3. WHEN a donor views expired recommendations THEN the system SHALL offer to refresh them with current calculations
4. WHEN the system detects a dasha transition THEN the system SHALL notify the donor of new recommendations
5. WHEN generating new recommendations THEN the system SHALL archive previous recommendations for historical reference

---

### Requirement 8: Planetary Remedy Mapping

**User Story:** As a system administrator, I want to configure which causes and NGO types are associated with each planet, so that recommendations align with Vedic astrology principles.

#### Acceptance Criteria

1. WHEN the system initializes THEN the system SHALL load planetary remedy mappings from configuration
2. WHEN mapping planets to causes THEN the system SHALL support multiple causes per planet
3. WHEN a planet has multiple associated causes THEN the system SHALL allow donors to choose their preferred cause
4. WHEN generating recommendations THEN the system SHALL filter NGOs by the causes associated with the current dasha planets
5. WHEN no NGOs match the recommended cause THEN the system SHALL suggest the closest alternative cause

---

### Requirement 9: Auspicious Timing Suggestions

**User Story:** As a donor, I want to know the most auspicious times to make donations based on my dasha, so that I can maximize the spiritual benefit.

#### Acceptance Criteria

1. WHEN generating recommendations THEN the system SHALL calculate auspicious days based on planetary transits
2. WHEN suggesting donation timing THEN the system SHALL consider the donor's current Mahadasha and Antardasha lords
3. WHEN displaying timing suggestions THEN the system SHALL show both Gregorian and Hindu calendar dates
4. WHEN multiple auspicious days exist THEN the system SHALL rank them by astrological favorability
5. WHEN no highly auspicious days exist in the next 30 days THEN the system SHALL suggest moderately favorable days

---

### Requirement 10: NGO Dasha and Remedy Tags

**User Story:** As an NGO administrator, I want to tag my organization with specific dasha planets and remedy types, so that donors searching for dasha-based donation opportunities can find my NGO.

#### Acceptance Criteria

1. WHEN an NGO registers or updates their profile THEN the system SHALL allow them to select applicable dasha planet tags (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu)
2. WHEN an NGO selects dasha tags THEN the system SHALL allow them to specify which remedy types they support (e.g., "food grains", "clothing", "education materials", "medical supplies", "making the roads", "provide donation for cleaning the roads and drains")
3. WHEN an NGO provides remedy tags THEN the system SHALL store these as searchable metadata
4. WHEN donors search for NGOs THEN the system SHALL allow filtering by dasha planet and remedy type
5. WHEN generating dasha recommendations THEN the system SHALL prioritize NGOs with matching dasha tags
6. WHEN an NGO has no dasha tags THEN the system SHALL still include them in general cause-based recommendations

---

### Requirement 11: Custom Dasha Selection and Override

**User Story:** As a donor, I want to choose a specific dasha or remedy to donate for, regardless of my current planetary period, so that I can make donations for specific purposes or on behalf of others.

#### Acceptance Criteria

1. WHEN browsing donation options THEN the system SHALL provide a "Donate by Dasha/Remedy" filter option
2. WHEN a donor selects the dasha filter THEN the system SHALL display all nine planets (Navagraha) as selection options
3. WHEN a donor selects a specific planet THEN the system SHALL show NGOs tagged with that planet and associated remedy items
4. WHEN a donor chooses a remedy item THEN the system SHALL display the traditional item (e.g., "5 kg yellow channa daal") and equivalent amount
5. WHEN a donor makes a donation via custom dasha selection THEN the system SHALL tag the donation with the chosen planet, not their personal dasha
6. WHEN a donor has no birth details THEN the system SHALL still allow them to use the dasha filter for donations
7. WHEN a donor donates for a different dasha than their current period THEN the system SHALL allow them to specify the reason (e.g., "on behalf of family member", "general remedy")

---

### Requirement 12: Error Handling and Validation

**User Story:** As a donor, I want clear feedback when my birth details are invalid or incomplete, so that I can provide correct information.

#### Acceptance Criteria

1. WHEN a donor enters an invalid date of birth THEN the system SHALL reject dates in the future or before 1900
2. WHEN a donor enters an invalid time of birth THEN the system SHALL validate 24-hour time format
3. WHEN a donor enters an invalid place of birth THEN the system SHALL validate that coordinates can be obtained
4. WHEN vedicastro library fails THEN the system SHALL log the error and display a user-friendly message
5. WHEN birth details are incomplete THEN the system SHALL clearly indicate which fields are required for dasha calculations

---

## Non-Functional Requirements

### Performance
- Dasha calculations SHALL complete within 5 seconds
- Recommendation generation SHALL complete within 3 seconds
- Birth detail updates SHALL be processed within 2 seconds

### Scalability
- System SHALL support dasha calculations for 10,000+ donors
- System SHALL handle concurrent dasha calculation requests

### Reliability
- Dasha calculations SHALL have 99% accuracy compared to traditional Vedic astrology methods
- System SHALL gracefully handle vedicastro library failures

### Security
- Birth details SHALL be encrypted at rest
- Birth details SHALL be transmitted over HTTPS only
- Access to birth details SHALL require authentication

### Usability
- Dasha information SHALL be presented in simple, non-technical language
- Recommendations SHALL include explanations accessible to users unfamiliar with Vedic astrology

---

## Dependencies

- **vedicastro library**: Python library for Vedic astrology calculations
- **Geocoding service**: To convert place names to coordinates (can use existing or add new)
- **Existing donor model**: Extends current donor profile functionality
- **Existing donation model**: Tags donations with dasha information

---

## Assumptions

1. Donors are familiar with basic Vedic astrology concepts or willing to learn
2. The vedicastro library provides accurate Vimshottari Dasha calculations
3. Planetary remedy mappings follow traditional Vedic astrology principles
4. Donors will provide accurate birth details
5. The feature is optional - donors can use the platform without providing birth details

---

## Out of Scope

- Full birth chart (Kundali) generation and display
- Detailed astrological reports beyond dasha periods
- Personalized consultations with astrologers
- Compatibility matching between donors and NGOs based on astrology
- Muhurta (auspicious timing) for events other than donations
- Other dasha systems beyond Vimshottari (e.g., Yogini, Ashtottari)
