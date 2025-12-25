# Implementation Plan - Vedic Astrology Donation Feature

## Task List

- [x] 1. Set up project dependencies and configuration











  - Install vedicastro library
  - Install geopy for geocoding
  - Add configuration variables to .env
  - Update requirements.txt
  - _Requirements: All_




- [x] 2. Create database migrations






- [x] 2.1 Create migration for donor birth details

  - Add date_of_birth, time_of_birth, place_of_birth columns to donors table
  - Add birth_latitude, birth_longitude columns
  - Add current_mahadasha, current_antardasha columns
  - Add mahadasha_start_date, mahadasha_end_date columns
  - Add antardasha_start_date, antardasha_end_date columns
  - Add dasha_last_calculated column
  - _Requirements: 1.1, 1.5_



- [x] 2.2 Create dasha_recommendations table

  - Create table with all required columns
  - Add indexes for performance
  - Add foreign key constraints
  - _Requirements: 3.1, 7.1_

- [x] 2.3 Create planetary_remedy_mappings table


  - Create table for storing planet-cause-remedy mappings
  - Add seed data for all 9 planets
  - Include remedy items with quantities and base prices
  - _Requirements: 3.2, 3.3, 8.1_

- [x] 2.4 Create ngo_dasha_tags table


  - Create table for NGO dasha tags
  - Add indexes for planet searches
  - Add foreign key to ngos table
  - _Requirements: 10.1, 10.3_

- [x] 2.5 Extend donations tables with dasha fields


  - Add dasha_planet, is_dasha_remedy, remedy_item_name to donations table
  - Add dasha_planet, is_dasha_remedy to recurring_donations table
  - Add dasha_planet, is_dasha_remedy, is_auspicious_date to scheduled_donations table
  - _Requirements: 5.1, 5.2_

- [x] 3. Update data models




- [x] 3.1 Update Donor model


  - Add birth detail fields to Donor SQLAlchemy model
  - Add properties for encrypted birth details
  - Add method to check if dasha calculation is possible
  - _Requirements: 1.1, 1.5_

- [x] 3.2 Create DashaRecommendation model


  - Create SQLAlchemy model for dasha_recommendations table
  - Add relationships to Donor model
  - _Requirements: 3.1_

- [x] 3.3 Create PlanetaryRemedyMapping model


  - Create SQLAlchemy model for planetary_remedy_mappings table
  - Add JSON field handling for causes and remedy items
  - _Requirements: 8.1, 8.2_

- [x] 3.4 Create NGODashaTag model


  - Create SQLAlchemy model for ngo_dasha_tags table
  - Add relationship to NGO model
  - _Requirements: 10.1_

- [x] 3.5 Update Donation models


  - Add dasha fields to Donation model
  - Add dasha fields to RecurringDonation model
  - Add dasha fields to ScheduledDonation model
  - _Requirements: 5.1_


- [x] 4. Create Pydantic schemas




- [x] 4.1 Create birth details schemas


  - BirthDetailsRequest schema
  - BirthDetailsResponse schema
  - Add validation for date/time formats
  - _Requirements: 1.1, 12.1, 12.2_

- [x] 4.2 Create dasha period schemas

  - DashaPeriod schema
  - DashaPeriods schema (Mahadasha + Antardasha)
  - DashaInfo schema for display
  - _Requirements: 2.1, 4.1_

- [x] 4.3 Create remedy and recommendation schemas

  - RemedyItem schema
  - DashaRecommendation schema
  - RecommendationList schema
  - _Requirements: 3.3, 3.4, 3.6_

- [x] 4.4 Create planet schemas

  - Planet schema with descriptions
  - PlanetList schema
  - _Requirements: 8.1, 11.2_

- [x] 4.5 Create NGO dasha tag schemas

  - NGODashaTagRequest schema
  - NGODashaTagResponse schema
  - _Requirements: 10.1, 10.2_

- [x] 4.6 Update donation schemas


  - Add optional dasha fields to DonationRequest
  - Add dasha fields to DonationResponse
  - Update recurring and scheduled donation schemas
  - _Requirements: 5.1, 11.5_

- [x] 5. Implement VedicAstrologyService





- [x] 5.1 Create service class and basic structure


  - Create src/services/vedic_astrology_service.py
  - Initialize vedicastro library
  - Add error handling wrapper
  - _Requirements: 2.1, 2.5_

- [x] 5.2 Implement dasha calculation method


  - Implement calculate_dasha_periods() method
  - Use vedicastro to get Vimshottari dasha
  - Extract current Mahadasha and Antardasha
  - Handle calculation errors gracefully
  - _Requirements: 2.1, 2.2, 2.5_

- [x] 5.3 Write property test for dasha calculation determinism


  - **Property 2: Dasha Calculation Determinism**
  - **Validates: Requirements 2.1, 2.2**

- [x] 5.4 Implement birth detail validation


  - Validate date of birth range (1900-present)
  - Validate time format
  - Validate coordinates if provided
  - _Requirements: 12.1, 12.2, 12.3_

- [x] 5.5 Write property test for birth detail validation

  - **Property 8: Birth Detail Validation**
  - **Validates: Requirements 12.1**

- [x] 5.6 Implement get_all_dasha_periods method


  - Get complete 120-year dasha sequence
  - Return list of all periods with dates
  - _Requirements: 2.2_

- [x] 5.7 Write property test for dasha period continuity

  - **Property 3: Dasha Period Continuity**
  - **Validates: Requirements 2.2**

- [-] 6. Implement DashaCalculationService




- [x] 6.1 Create service class


  - Create src/services/dasha_calculation_service.py
  - Inject VedicAstrologyService dependency
  - Add database session handling
  - _Requirements: 2.1_

- [x] 6.2 Implement update_donor_birth_details method


  - Accept birth details from API
  - Encrypt date_of_birth and time_of_birth
  - Geocode place_of_birth to coordinates
  - Store in donors table
  - Trigger dasha calculation
  - _Requirements: 1.1, 1.2, 1.5, 6.1_

- [x] 6.3 Write property test for birth detail encryption


  - **Property 1: Birth Detail Encryption Consistency**
  - **Validates: Requirements 1.5, 6.1**

- [x] 6.4 Implement calculate_and_store_dasha method


  - Get donor's birth details
  - Decrypt birth details
  - Call VedicAstrologyService
  - Store Mahadasha and Antardasha in donors table
  - Update dasha_last_calculated timestamp
  - _Requirements: 2.1, 2.3, 2.4_

- [x] 6.5 Write property test for dasha recalculation trigger


  - **Property 9: Dasha Recalculation Trigger**
  - **Validates: Requirements 2.4**

- [x] 6.6 Implement get_donor_dasha method


  - Check if dasha exists and is current
  - Recalculate if outdated (>30 days)
  - Return DashaPeriods object
  - _Requirements: 4.1, 4.5_

- [x] 6.7 Implement is_dasha_outdated method


  - Check if last_calculated > 30 days ago
  - Check if dasha period has transitioned
  - _Requirements: 7.2, 7.3_

- [x] 7. Implement PlanetaryMappingService






- [x] 7.1 Create service class

  - Create src/services/planetary_mapping_service.py
  - Load planetary mappings from database
  - Cache mappings for performance
  - _Requirements: 8.1, 8.2_


- [x] 7.2 Implement get_causes_for_planet method
  - Query planetary_remedy_mappings table
  - Return list of associated causes
  - _Requirements: 3.2, 8.2_


- [x] 7.3 Implement get_remedy_items_for_planet method
  - Query planetary_remedy_mappings table
  - Return list of RemedyItem objects

  - _Requirements: 3.3, 3.4_

- [x] 7.4 Implement get_all_planets method
  - Return all 9 planets with descriptions
  - Include Sanskrit names

  - Include associated causes
  - _Requirements: 11.2_

- [x] 7.5 Implement tag_ngo_with_dasha method
  - Create NGODashaTag record

  - Validate planet name
  - Store remedy types
  - _Requirements: 10.1, 10.2_


- [x] 7.6 Write property test for NGO dasha tag uniqueness

  - **Property 6: NGO Dasha Tag Uniqueness**
  - **Validates: Requirements 10.1, 10.3**

- [x] 7.7 Implement search_ngos_by_dasha method
  - Query ngo_dasha_tags table
  - Join with ngos table
  - Filter by planet and optional remedy type
  - _Requirements: 10.4, 11.3_

- [-] 8. Implement RemedyRecommendationService



- [x] 8.1 Create service class


  - Create src/services/remedy_recommendation_service.py
  - Inject dependencies (DashaCalculationService, PlanetaryMappingService)
  - _Requirements: 3.1_

- [x] 8.2 Implement generate_recommendations method


  - Get donor's current dasha
  - Get remedy items for Mahadasha and Antardasha
  - Calculate equivalent amounts
  - Find matching NGOs
  - Create DashaRecommendation records
  - Prioritize Antardasha over Mahadasha
  - _Requirements: 3.1, 3.2, 3.3, 3.5, 3.6_

- [x] 8.3 Write property test for recommendation planet matching


  - **Property 7: Recommendation Planet Matching**
  - **Validates: Requirements 3.2, 8.2**

- [x] 8.4 Implement calculate_equivalent_amount method


  - Get base price from remedy item
  - Multiply by quantity
  - Apply any price adjustments
  - Return Decimal amount
  - _Requirements: 3.3, 3.4_

- [x] 8.5 Write property test for equivalent amount positivity


  - **Property 5: Equivalent Amount Positivity**
  - **Validates: Requirements 3.3, 3.4**


- [x] 8.6 Implement find_matching_ngos method

  - Get causes for planet
  - Search NGOs by causes
  - Prioritize NGOs with matching dasha tags
  - Return ranked list
  - _Requirements: 3.2, 10.5_

- [x] 8.7 Implement calculate_auspicious_dates method


  - Calculate favorable dates based on planetary transits
  - Return next 5 auspicious dates
  - Include both Gregorian and Hindu calendar dates
  - _Requirements: 9.1, 9.2, 9.3, 9.4_

- [x] 8.8 Implement expire_old_recommendations method


  - Mark recommendations older than 90 days as inactive
  - Archive expired recommendations
  - _Requirements: 7.2_

- [x] 8.9 Write property test for recommendation expiry





  - **Property 4: Recommendation Expiry Consistency**
  - **Validates: Requirements 7.2**

- [x] 9. Create API endpoints for birth details







- [x] 9.1 Create vedic_astrology.py router

  - Create src/api/vedic_astrology.py
  - Set up FastAPI router
  - Add authentication dependency
  - _Requirements: All_

- [x] 9.2 Implement PUT /donors/me/birth-details

  - Accept BirthDetailsRequest
  - Call DashaCalculationService.update_donor_birth_details()
  - Return success response
  - _Requirements: 1.1, 1.2, 1.4_


- [x] 9.3 Implement GET /donors/me/birth-details

  - Get donor's birth details
  - Decrypt sensitive fields
  - Return BirthDetailsResponse
  - _Requirements: 1.1, 6.2_


- [x] 9.4 Implement GET /donors/me/dasha


  - Call DashaCalculationService.get_donor_dasha()
  - Return DashaPeriods with descriptions
  - Handle case where birth details incomplete
  - _Requirements: 4.1, 4.2, 4.4_

- [x] 10. Create API endpoints for recommendations





- [x] 10.1 Implement GET /dasha/recommendations


  - Get donor's active recommendations
  - Call RemedyRecommendationService if none exist
  - Return sorted list by priority
  - _Requirements: 3.1, 3.5, 3.6_

- [x] 10.2 Implement POST /dasha/recommendations/refresh


  - Force regenerate recommendations
  - Expire old recommendations
  - Generate new ones
  - _Requirements: 7.3_

- [x] 10.3 Implement GET /dasha/planets


  - Call PlanetaryMappingService.get_all_planets()
  - Return list of all planets with info
  - _Requirements: 11.2_

- [x] 10.4 Implement GET /dasha/planets/{planet}/remedies


  - Get remedy items for specific planet
  - Return with current equivalent amounts
  - _Requirements: 11.3, 11.4_

- [x] 11. Update NGO API endpoints





- [x] 11.1 Implement POST /ngos/{ngo_id}/dasha-tags


  - Accept planet and remedy types
  - Call PlanetaryMappingService.tag_ngo_with_dasha()
  - Require NGO authentication
  - _Requirements: 10.1, 10.2_

- [x] 11.2 Implement GET /ngos/{ngo_id}/dasha-tags


  - Get all dasha tags for NGO
  - Return list of planets and remedy types
  - _Requirements: 10.3_

- [x] 11.3 Update GET /ngos/search endpoint


  - Add dasha_planet query parameter
  - Add has_dasha_tags filter
  - Add sort_by=dasha_match option
  - _Requirements: 10.4, 11.3_

- [x] 12. Update donation API endpoints




- [x] 12.1 Update POST /api/donations/one-time


  - Add optional dasha fields to request schema
  - Store dasha_planet, is_dasha_remedy, remedy_item_name
  - Update recommendation donation count if applicable
  - _Requirements: 5.1, 11.5_

- [x] 12.2 Write property test for custom dasha donation tagging


  - **Property 10: Custom Dasha Donation Tagging**
  - **Validates: Requirements 11.5**

- [x] 12.3 Update POST /api/donations/recurring


  - Add optional dasha fields
  - Store with recurring donation
  - _Requirements: 5.1_


- [x] 12.4 Update POST /api/donations/scheduled

  - Add optional dasha fields
  - Add is_auspicious_date flag
  - _Requirements: 5.1_


- [x] 12.5 Update GET /api/donations

  - Add filter for dasha remedy donations
  - Include dasha info in response
  - _Requirements: 5.2_

- [x] 13. Update receipt generation





- [x] 13.1 Extend receipt template


  - Add optional section for dasha remedy info
  - Include planet name and remedy item
  - _Requirements: 5.5_

- [x] 13.2 Update receipt service


  - Include dasha info if donation is remedy
  - Format remedy item description
  - _Requirements: 5.5_

- [x] 14. Create background jobs






- [x] 14.1 Create dasha calculation job

  - Job to calculate dasha for donors with birth details
  - Run daily to check for outdated calculations
  - _Requirements: 1.4, 4.5_


- [x] 14.2 Create recommendation refresh job

  - Job to expire old recommendations
  - Generate new recommendations for dasha transitions
  - Run daily
  - _Requirements: 7.1, 7.2_


- [x] 14.3 Create remedy price update job

  - Job to update remedy item base prices
  - Run weekly or monthly
  - _Requirements: 3.4_

- [x] 15. Seed planetary data








- [x] 15.1 Create seed script for planetary mappings

  - Create script to populate planetary_remedy_mappings table
  - Include all 9 planets (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu)
  - Map each planet to causes and remedy items
  - _Requirements: 8.1, 8.2_

- [x] 15.2 Define remedy items for each planet

  - Sun: wheat, copper items, school bags, stationary, heaters for winters or roof from rain in schools → Education, Leadership causes
  - Moon: White rice, milk products, silver items → Healthcare for children including winter ware clothing and nutrition like cerelac, Women causes like new mother health including nutrition, women sanitary pads
  - Mars: Red lentils, jaggery → Disaster Relief, Emergency causes - red clothes or jackets or red blankets
  - Mercury: Green gram, emerald → Education, Communication causes, green blankets, food at temple langar or community centers
  - Jupiter: Yellow channa daal, turmeric, gold → Education, Child Welfare, Religious causes
  - Venus: White items, sugar, diamond → Arts, Culture, Women Empowerment causes
  - Saturn: Black gram, iron items → Labor Welfare, Elderly Care causes including hospital treatment, new dentures or walking sticks
  - Rahu: Blue/black items → Technology, Innovation causes, donate for roads, eye surgery expense for poor and old
  - Ketu: Multi-colored items → Spiritual, Meditation causes, help the disabled people by donating a wheelchair or clutches or walking sticks
  - _Requirements: 3.3, 8.2_

- [x] 16. Testing and validation






- [x] 16.1 Write unit tests for VedicAstrologyService



  - Test dasha calculation with known birth data
  - Test error handling for invalid inputs
  - Test birth detail validation
  - _Requirements: 2.1, 2.5, 12.1-12.3_


- [x] 16.2 Write unit tests for DashaCalculationService


  - Test birth detail encryption/decryption
  - Test dasha storage and retrieval
  - Test outdated dasha detection
  - _Requirements: 1.5, 2.3, 4.5_

- [x] 16.3 Write unit tests for RemedyRecommendationService



  - Test recommendation generation
  - Test equivalent amount calculation
  - Test NGO matching logic
  - _Requirements: 3.1, 3.3, 3.5_

- [x] 16.4 Write unit tests for PlanetaryMappingService



  - Test cause retrieval
  - Test remedy item retrieval
  - Test NGO tagging
  - _Requirements: 8.2, 10.1_

- [x] 16.5 Write integration tests for API endpoints


  - Test complete birth details flow
  - Test dasha calculation flow
  - Test recommendation generation flow
  - Test dasha-based donation flow
  - _Requirements: All_


- [x] 16.6 Write integration tests for NGO dasha tagging



  - Test NGO can add dasha tags
  - Test search by dasha tags
  - Test recommendation matching
  - _Requirements: 10.1-10.5_

- [x] 17. Documentation






- [x] 17.1 Update API documentation

  - Document all new endpoints
  - Add examples for dasha-based donations
  - Document planetary mappings
  - _Requirements: All_


- [x] 17.2 Create user guide for donors

  - How to add birth details
  - Understanding dasha periods
  - How to use recommendations
  - How to donate by custom dasha
  - _Requirements: 1.1, 4.1, 11.1-11.7_


- [x] 17.3 Create user guide for NGOs

  - How to add dasha tags
  - Benefits of dasha tagging
  - How donors find dasha-tagged NGOs
  - _Requirements: 10.1-10.5_

- [x] 18. Frontend integration (if applicable)









- [x] 18.1 Create birth details form component





  - Date picker for date of birth
  - Time picker for time of birth
  - Place autocomplete for place of birth
  - _Requirements: 1.1_


- [x] 18.2 Create dasha display component

  - Show current Mahadasha and Antardasha
  - Show period dates
  - Show descriptions
  - _Requirements: 4.1, 4.2_


- [x] 18.3 Create recommendation cards component

  - Display remedy item and equivalent amount
  - Show matching NGOs
  - Show auspicious dates
  - "Donate Now" button
  - _Requirements: 3.3, 3.4, 3.6_

- [x] 18.4 Create dasha filter component


  - Planet selector (9 planets)
  - Remedy type filter
  - Integrate with NGO search
  - _Requirements: 11.2, 11.3_


- [x] 18.5 Update donation forms

  - Add "Dasha Remedy" checkbox
  - Show remedy item if applicable
  - Pre-fill amount from recommendation
  - _Requirements: 5.1, 11.5_

- [x] 18.6 Update donor dashboard
  - Add dasha overview card
  - Add remedy recommendations widget
  - Add remedy progress tracker
  - _Requirements: 4.1, 5.3_

- [x] 18.7 Update NGO profile page
  - Add dasha tags section
  - Allow NGO to add/edit tags
  - Display tags on NGO detail page
  - _Requirements: 10.1, 10.2_

- [x] 19. Final checkpoint
  - Ensure all tests pass
  - Verify vedicastro integration works correctly
  - Test complete user flows (donor and NGO)
  - Verify data encryption
  - Check performance of dasha calculations
  - Ask the user if questions arise
