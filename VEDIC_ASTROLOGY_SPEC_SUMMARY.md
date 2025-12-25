# Vedic Astrology Donation Feature - Spec Summary

## Overview

Complete specification for integrating Vedic astrology-based donation recommendations into the NGO Donation Platform.

## Spec Location

`.kiro/specs/vedic-astrology-donations/`

## Documents Created

1. **requirements.md** - 12 requirements with 60+ acceptance criteria
2. **design.md** - Complete architecture and design
3. **tasks.md** - 19 major tasks with 95+ sub-tasks

---

## Feature Summary

**What it does:**
- Donors provide birth details (date, time, place)
- System calculates current Mahadasha and Antardasha using vedicastro
- Generates personalized donation recommendations with traditional remedy items
- Example: "Jupiter remedy: Donate 5kg yellow channa daal (₹600) to child education NGO"
- NGOs can tag themselves with dasha planets for better discovery
- Donors can donate by custom dasha (not just their own)

**Key Innovations:**
- Traditional remedy items with monetary equivalents
- NGO dasha tagging for targeted matching
- Custom dasha selection for donating on behalf of others
- Integration with existing donation flows (one-time, recurring, scheduled)

---

## Technical Architecture

### New Database Tables

1. **Extended donors table** - Birth details (encrypted), current dasha
2. **dasha_recommendations** - Personalized recommendations
3. **planetary_remedy_mappings** - Planet → Causes → Remedy items
4. **ngo_dasha_tags** - NGO planet tags for discovery

### New Services

1. **VedicAstrologyService** - vedicastro library interface
2. **DashaCalculationService** - Orchestration and storage
3. **RemedyRecommendationService** - Generate recommendations
4. **PlanetaryMappingService** - Planet-cause-NGO mappings

### New API Endpoints (9)

- PUT/GET `/donors/me/birth-details`
- GET `/donors/me/dasha`
- GET `/dasha/recommendations`
- GET `/dasha/planets`
- GET `/dasha/planets/{planet}/remedies`
- POST/GET `/ngos/{ngo_id}/dasha-tags`
- GET `/ngos/search?dasha_planet=jupiter`

### Extended Endpoints

- POST `/api/donations/*` - Add dasha fields
- GET `/api/donations` - Filter by dasha remedies

---

## Implementation Plan

### Phase 1: Database & Models (Tasks 1-4)
- Install dependencies (vedicastro, geopy)
- Create 5 database migrations
- Update SQLAlchemy models
- Create Pydantic schemas
- **Duration:** 3-4 days

### Phase 2: Core Services (Tasks 5-8)
- Implement VedicAstrologyService
- Implement DashaCalculationService
- Implement PlanetaryMappingService
- Implement RemedyRecommendationService
- **Duration:** 5-7 days

### Phase 3: API Layer (Tasks 9-12)
- Create vedic_astrology.py router
- Implement 9 new endpoints
- Update existing donation endpoints
- Update NGO endpoints
- **Duration:** 3-4 days

### Phase 4: Integration (Tasks 13-15)
- Update receipt generation
- Create background jobs
- Seed planetary data (9 planets)
- **Duration:** 2-3 days

### Phase 5: Testing (Task 16)
- 10 property-based tests
- Unit tests for all services
- Integration tests for complete flows
- **Duration:** 3-4 days

### Phase 6: Documentation & Frontend (Tasks 17-18)
- API documentation
- User guides (donor & NGO)
- Frontend components (if applicable)
- **Duration:** 3-5 days

**Total Estimated Duration: 3-4 weeks**

---

## Correctness Properties (10)

All properties will be tested using property-based testing (Hypothesis):

1. Birth Detail Encryption Consistency
2. Dasha Calculation Determinism
3. Dasha Period Continuity
4. Recommendation Expiry Consistency
5. Equivalent Amount Positivity
6. NGO Dasha Tag Uniqueness
7. Recommendation Planet Matching
8. Birth Detail Validation
9. Dasha Recalculation Trigger
10. Custom Dasha Donation Tagging

---

## Integration with Existing Flows

### Donor Flows
- **Registration:** Optional birth details section
- **Profile:** View/edit birth details, see current dasha
- **Dashboard:** Dasha overview card, remedy recommendations
- **Donations:** Pre-filled amounts, dasha tagging, auspicious dates

### NGO Flows
- **Onboarding:** Add dasha tags (planets + remedy types)
- **Profile:** Manage dasha tags
- **Discovery:** Appear in dasha-filtered searches

### Donation Flows
- **One-Time:** Can start from recommendation or custom dasha
- **Recurring:** Can mark as ongoing remedy
- **Scheduled:** Highlights auspicious dates

---

## Planetary Mappings (Seed Data)

| Planet | Remedy Items | Causes | Example |
|--------|-------------|--------|---------|
| Sun | Red lentils, wheat | Education, Leadership | 2kg red lentils = ₹200 |
| Moon | White rice, milk | Healthcare, Women | 5kg white rice = ₹300 |
| Mars | Red lentils, jaggery | Disaster Relief | 3kg jaggery = ₹250 |
| Mercury | Green gram | Education, Communication | 2kg green gram = ₹180 |
| Jupiter | Yellow channa daal | Education, Child Welfare | 5kg yellow daal = ₹600 |
| Venus | White items, sugar | Arts, Women Empowerment | 5kg sugar = ₹250 |
| Saturn | Black gram | Labor, Elderly Care | 3kg black gram = ₹200 |
| Rahu | Blue/black items | Technology, Innovation | Varies |
| Ketu | Multi-colored items | Spiritual, Meditation | Varies |

---

## Security & Privacy

- Birth details encrypted using Fernet (same as PAN/Aadhaar)
- Birth date and time encrypted at rest
- Access controlled - only authenticated donor can view
- Dasha info not shared with NGOs without consent
- Donor can delete birth details anytime
- Feature is completely optional

---

## Dependencies

```
vedicastro==0.1.0  # Vedic astrology calculations
geopy==2.3.0       # Geocoding for place names
```

Existing dependencies (already installed):
- cryptography (for encryption)
- python-dateutil (for date calculations)

---

## Next Steps

1. **Review and approve** this spec
2. **Start with Task 1** - Install dependencies
3. **Follow task list sequentially**
4. **Test thoroughly** - All tests are required
5. **Deploy incrementally** - Can deploy without frontend initially

---

## Success Criteria

Feature is complete when:
- [ ] All 95+ tasks completed
- [ ] All 10 property-based tests passing
- [ ] All unit and integration tests passing
- [ ] Donor can add birth details and see dasha
- [ ] Donor receives personalized recommendations
- [ ] Donor can donate via recommendations
- [ ] Donor can filter NGOs by dasha
- [ ] NGO can add dasha tags
- [ ] Donations tagged with dasha info
- [ ] Receipts include remedy information
- [ ] Documentation complete

---

## Questions?

- **Spec location:** `.kiro/specs/vedic-astrology-donations/`
- **Start implementation:** Open `tasks.md` and click "Start task" on Task 1
- **Need clarification:** Review `requirements.md` and `design.md`

**Ready to build a unique spiritual feature for your donation platform!** 🕉️
