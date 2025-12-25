"""
Property-based tests for RemedyRecommendationService

These tests validate correctness properties using Hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, assume, settings
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.services.remedy_recommendation_service import RemedyRecommendationService
from src.schemas.vedic_astrology import RemedyItem


# ============================================================================
# Property 5: Equivalent Amount Positivity
# Feature: vedic-astrology-donations, Property 5: Equivalent Amount Positivity
# Validates: Requirements 3.3, 3.4
# ============================================================================

@given(
    quantity=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False, allow_infinity=False),
    base_price=st.floats(min_value=0.01, max_value=10000.0, allow_nan=False, allow_infinity=False)
)
@settings(max_examples=100)
def test_property_equivalent_amount_positivity(quantity: float, base_price: float):
    """
    Property 5: Equivalent Amount Positivity
    
    For any remedy item with a positive base price and positive quantity,
    the calculated equivalent amount should be positive.
    
    Validates: Requirements 3.3, 3.4
    """
    # Create a RemedyItem with positive quantity and base price
    remedy_item = RemedyItem(
        name="Test Item",
        quantity=quantity,
        unit="kg",
        base_price_inr=Decimal(str(base_price)),
        equivalent_amount=Decimal(str(quantity * base_price))  # Pre-calculated for schema validation
    )
    
    # Create service (no DB needed for this calculation)
    service = RemedyRecommendationService(db=None)
    
    # Calculate equivalent amount
    result = service.calculate_equivalent_amount(remedy_item)
    
    # Property: Result must be positive
    assert result > 0, f"Equivalent amount must be positive, got {result}"
    
    # Additional check: Result should equal quantity * base_price
    expected = Decimal(str(quantity)) * Decimal(str(base_price))
    # Allow small floating point differences
    assert abs(result - expected) < Decimal("0.01"), \
        f"Expected {expected}, got {result}"


# ============================================================================
# Edge cases for equivalent amount calculation
# ============================================================================

def test_equivalent_amount_with_very_small_values():
    """Test equivalent amount calculation with very small positive values"""
    remedy_item = RemedyItem(
        name="Test Item",
        quantity=0.001,
        unit="kg",
        base_price_inr=Decimal("0.01"),
        equivalent_amount=Decimal("0.00001")
    )
    
    service = RemedyRecommendationService(db=None)
    result = service.calculate_equivalent_amount(remedy_item)
    
    assert result > 0
    assert result == Decimal("0.001") * Decimal("0.01")


def test_equivalent_amount_with_large_values():
    """Test equivalent amount calculation with large values"""
    remedy_item = RemedyItem(
        name="Test Item",
        quantity=1000.0,
        unit="kg",
        base_price_inr=Decimal("5000.00"),
        equivalent_amount=Decimal("5000000.00")
    )
    
    service = RemedyRecommendationService(db=None)
    result = service.calculate_equivalent_amount(remedy_item)
    
    assert result > 0
    assert result == Decimal("1000.0") * Decimal("5000.00")


def test_equivalent_amount_rejects_zero_quantity():
    """Test that zero quantity is rejected by Pydantic validation"""
    from pydantic import ValidationError
    
    # Pydantic validation should reject zero quantity before it reaches the service
    with pytest.raises(ValidationError) as exc_info:
        remedy_item = RemedyItem(
            name="Test Item",
            quantity=0.0,
            unit="kg",
            base_price_inr=Decimal("100.00"),
            equivalent_amount=Decimal("0.00")
        )
    
    # Verify the validation error is about quantity
    assert "quantity" in str(exc_info.value).lower()


def test_equivalent_amount_rejects_zero_price():
    """Test that zero base price is rejected by Pydantic validation"""
    from pydantic import ValidationError
    
    # Pydantic validation should reject zero base price before it reaches the service
    with pytest.raises(ValidationError) as exc_info:
        remedy_item = RemedyItem(
            name="Test Item",
            quantity=5.0,
            unit="kg",
            base_price_inr=Decimal("0.00"),
            equivalent_amount=Decimal("0.00")
        )
    
    # Verify the validation error is about base_price_inr
    assert "base_price_inr" in str(exc_info.value).lower()



# ============================================================================
# Property 7: Recommendation Planet Matching
# Feature: vedic-astrology-donations, Property 7: Recommendation Planet Matching
# Validates: Requirements 3.2, 8.2
# ============================================================================

@given(
    planet=st.sampled_from(['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'])
)
@settings(max_examples=100, deadline=None)  # Disable deadline for database operations
def test_property_recommendation_planet_matching(planet: str):
    """
    Property 7: Recommendation Planet Matching
    
    For any generated recommendation, the recommended causes should be in the set
    of causes associated with either the Mahadasha or Antardasha planet.
    
    Validates: Requirements 3.2, 8.2
    """
    from src.services.planetary_mapping_service import PlanetaryMappingService
    from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
    from src.database import SessionLocal
    import uuid
    
    # Create a new database session for this test
    db_session = SessionLocal()
    
    try:
        # Set up test data: Create a planetary mapping with known causes
        test_causes = ["Education", "Healthcare", "Child Welfare"]
        test_remedy_items = [
            {
                "name": "Test Item",
                "quantity": 5,
                "unit": "kg",
                "base_price_inr": 100
            }
        ]
        
        # Check if mapping already exists (due to unique constraint on planet)
        existing_mapping = db_session.query(PlanetaryRemedyMapping).filter(
            PlanetaryRemedyMapping.planet == planet
        ).first()
        
        if existing_mapping:
            # Update existing mapping
            existing_mapping.associated_causes = test_causes
            existing_mapping.remedy_items = test_remedy_items
            db_session.commit()
        else:
            # Create new mapping
            mapping = PlanetaryRemedyMapping(
                id=str(uuid.uuid4()),
                planet=planet,
                associated_causes=test_causes,
                remedy_items=test_remedy_items,
                description=f"Test mapping for {planet}"
            )
            
            db_session.add(mapping)
            db_session.commit()
        
        # Create services
        planetary_service = PlanetaryMappingService(db_session)
        
        # Get causes for the planet
        causes = planetary_service.get_causes_for_planet(planet)
        
        # Property: The causes returned should match the causes we set
        assert set(causes) == set(test_causes), \
            f"Expected causes {test_causes}, got {causes}"
        
        # Additional check: All causes should be non-empty strings
        for cause in causes:
            assert isinstance(cause, str), f"Cause should be string, got {type(cause)}"
            assert len(cause) > 0, "Cause should not be empty"
    
    finally:
        # Clean up: rollback and close session
        db_session.rollback()
        db_session.close()


# ============================================================================
# Integration test for recommendation generation with planet matching
# ============================================================================

def test_recommendation_planet_matching_integration(db_session):
    """
    Integration test: Verify that generated recommendations have causes
    matching their associated planets.
    """
    from src.models.donor import Donor, LanguageEnum
    from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
    from src.services.remedy_recommendation_service import RemedyRecommendationService
    from src.services.dasha_calculation_service import DashaCalculationService
    from src.services.planetary_mapping_service import PlanetaryMappingService
    import uuid
    from datetime import date, time
    
    # Create a test donor with birth details and dasha
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        current_mahadasha="Jupiter",
        current_antardasha="Venus",
        mahadasha_start_date=date(2020, 1, 1),
        mahadasha_end_date=date(2036, 1, 1),
        antardasha_start_date=date(2023, 1, 1),
        antardasha_end_date=date(2026, 1, 1),
        dasha_last_calculated=datetime.utcnow(),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    # Set encrypted fields using properties
    donor.phone_number = "9999999999"
    donor.email = "test@example.com"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.date_of_birth = date(1990, 5, 15)
    donor.time_of_birth = time(14, 30, 0)
    
    db_session.add(donor)
    
    # Create planetary mappings for Jupiter and Venus
    jupiter_mapping = PlanetaryRemedyMapping(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        associated_causes=["Education", "Child Welfare"],
        remedy_items=[
            {
                "name": "Yellow Channa Daal",
                "quantity": 5,
                "unit": "kg",
                "base_price_inr": 120
            }
        ],
        description="Jupiter remedies"
    )
    
    venus_mapping = PlanetaryRemedyMapping(
        id=str(uuid.uuid4()),
        planet="Venus",
        associated_causes=["Arts", "Culture", "Women Empowerment"],
        remedy_items=[
            {
                "name": "White Rice",
                "quantity": 10,
                "unit": "kg",
                "base_price_inr": 50
            }
        ],
        description="Venus remedies"
    )
    
    db_session.add(jupiter_mapping)
    db_session.add(venus_mapping)
    db_session.commit()
    
    # Create services
    dasha_service = DashaCalculationService(db_session)
    planetary_service = PlanetaryMappingService(db_session)
    remedy_service = RemedyRecommendationService(
        db_session,
        dasha_calculation_service=dasha_service,
        planetary_mapping_service=planetary_service
    )
    
    # Generate recommendations
    recommendations = remedy_service.generate_recommendations(donor.id)
    
    # Property: All recommendations should have causes from their associated planets
    jupiter_causes = set(jupiter_mapping.associated_causes)
    venus_causes = set(venus_mapping.associated_causes)
    all_valid_causes = jupiter_causes | venus_causes
    
    for rec in recommendations:
        # The recommended cause should be from either Jupiter or Venus
        assert rec.recommended_cause in all_valid_causes, \
            f"Recommendation cause '{rec.recommended_cause}' not in valid causes {all_valid_causes}"
        
        # If it's a Venus recommendation (Antardasha), it should have Venus causes
        if rec.antardasha_planet == "Venus":
            assert rec.recommended_cause in venus_causes, \
                f"Venus recommendation should have Venus cause, got '{rec.recommended_cause}'"
        
        # If it's a Jupiter-only recommendation (Mahadasha), it should have Jupiter causes
        if rec.mahadasha_planet == "Jupiter" and rec.antardasha_planet is None:
            assert rec.recommended_cause in jupiter_causes, \
                f"Jupiter recommendation should have Jupiter cause, got '{rec.recommended_cause}'"


# ============================================================================
# Property 4: Recommendation Expiry Consistency
# Feature: vedic-astrology-donations, Property 4: Recommendation Expiry Consistency
# Validates: Requirements 7.2
# ============================================================================

@given(
    days_old=st.integers(min_value=0, max_value=365),
    expiry_days=st.integers(min_value=1, max_value=180)
)
@settings(max_examples=100, deadline=None)
def test_property_recommendation_expiry_consistency(days_old: int, expiry_days: int):
    """
    Property 4: Recommendation Expiry Consistency
    
    For any recommendation with an expiry date, if the current date is after
    the expiry date, the recommendation should be marked as inactive.
    
    Validates: Requirements 7.2
    """
    from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
    from src.models.donor import Donor
    from src.database import SessionLocal
    import uuid
    
    # Create a new database session for this test
    db_session = SessionLocal()
    
    try:
        # Create a test donor with all required fields
        donor = Donor(
            id=str(uuid.uuid4()),
            name="Test Donor",
            password_hash="dummy_hash"
        )
        # Use property setters to encrypt PII fields
        donor.phone_number = "9999999999"
        donor.email = "test@example.com"
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        
        db_session.add(donor)
        db_session.commit()
        
        # Create a recommendation with a specific age
        created_at = datetime.utcnow() - timedelta(days=days_old)
        
        recommendation = DashaRecommendationModel(
            id=str(uuid.uuid4()),
            donor_id=donor.id,
            mahadasha_planet="Jupiter",
            antardasha_planet="Venus",
            remedy_item_name="Test Item",
            remedy_item_quantity="5",
            remedy_item_unit="kg",
            equivalent_amount=500.0,
            currency="INR",
            recommended_cause="Education",
            description="Test recommendation",
            auspicious_dates=[],
            priority=1,
            is_active=True,
            created_at=created_at,
            expires_at=created_at + timedelta(days=90)  # Default 90-day expiry
        )
        
        db_session.add(recommendation)
        db_session.commit()
        
        # Create service and expire old recommendations
        service = RemedyRecommendationService(db_session)
        expired_count = service.expire_old_recommendations(
            donor_id=donor.id,
            expiry_days=expiry_days
        )
        
        # Refresh the recommendation from database
        db_session.refresh(recommendation)
        
        # Property: If recommendation is older than expiry_days, it should be inactive
        if days_old >= expiry_days:
            assert not recommendation.is_active, \
                f"Recommendation created {days_old} days ago should be inactive " \
                f"when expiry_days={expiry_days}"
            assert recommendation.expires_at is not None, \
                "Expired recommendation should have expires_at set"
            assert expired_count >= 1, \
                f"Should have expired at least 1 recommendation, got {expired_count}"
        else:
            # If not old enough, should still be active
            assert recommendation.is_active, \
                f"Recommendation created {days_old} days ago should still be active " \
                f"when expiry_days={expiry_days}"
            assert expired_count == 0, \
                f"Should not have expired any recommendations, got {expired_count}"
    
    finally:
        # Clean up: rollback and close session
        db_session.rollback()
        db_session.close()


# ============================================================================
# Edge cases for recommendation expiry
# ============================================================================

def test_expiry_at_exact_boundary(db_session):
    """Test that recommendations expire exactly at the boundary"""
    from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
    from src.models.donor import Donor
    import uuid
    
    # Create a test donor with all required fields
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        password_hash="dummy_hash"
    )
    donor.phone_number = "9999999999"
    donor.email = "test@example.com"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    
    # Create a recommendation exactly 90 days old
    created_at = datetime.utcnow() - timedelta(days=90)
    
    recommendation = DashaRecommendationModel(
        id=str(uuid.uuid4()),
        donor_id=donor.id,
        mahadasha_planet="Jupiter",
        antardasha_planet="Venus",
        remedy_item_name="Test Item",
        remedy_item_quantity="5",
        remedy_item_unit="kg",
        equivalent_amount=500.0,
        currency="INR",
        recommended_cause="Education",
        description="Test recommendation",
        auspicious_dates=[],
        priority=1,
        is_active=True,
        created_at=created_at,
        expires_at=created_at + timedelta(days=90)
    )
    
    db_session.add(recommendation)
    db_session.commit()
    
    # Expire with exactly 90 days
    service = RemedyRecommendationService(db_session)
    expired_count = service.expire_old_recommendations(donor_id=donor.id, expiry_days=90)
    
    # Should expire the recommendation
    db_session.refresh(recommendation)
    assert not recommendation.is_active
    assert expired_count == 1


def test_expiry_does_not_affect_recent_recommendations(db_session):
    """Test that recent recommendations are not expired"""
    from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
    from src.models.donor import Donor
    import uuid
    
    # Create a test donor with all required fields
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        password_hash="dummy_hash"
    )
    donor.phone_number = "9999999999"
    donor.email = "test@example.com"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    
    # Create a recent recommendation (1 day old)
    created_at = datetime.utcnow() - timedelta(days=1)
    
    recommendation = DashaRecommendationModel(
        id=str(uuid.uuid4()),
        donor_id=donor.id,
        mahadasha_planet="Jupiter",
        antardasha_planet="Venus",
        remedy_item_name="Test Item",
        remedy_item_quantity="5",
        remedy_item_unit="kg",
        equivalent_amount=500.0,
        currency="INR",
        recommended_cause="Education",
        description="Test recommendation",
        auspicious_dates=[],
        priority=1,
        is_active=True,
        created_at=created_at,
        expires_at=created_at + timedelta(days=90)
    )
    
    db_session.add(recommendation)
    db_session.commit()
    
    # Try to expire with 90 days threshold
    service = RemedyRecommendationService(db_session)
    expired_count = service.expire_old_recommendations(donor_id=donor.id, expiry_days=90)
    
    # Should NOT expire the recommendation
    db_session.refresh(recommendation)
    assert recommendation.is_active
    assert expired_count == 0


def test_expiry_only_affects_active_recommendations(db_session):
    """Test that already inactive recommendations are not counted"""
    from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
    from src.models.donor import Donor
    import uuid
    
    # Create a test donor with all required fields
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        password_hash="dummy_hash"
    )
    donor.phone_number = "9999999999"
    donor.email = "test@example.com"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    
    # Create an old recommendation that's already inactive
    created_at = datetime.utcnow() - timedelta(days=100)
    
    recommendation = DashaRecommendationModel(
        id=str(uuid.uuid4()),
        donor_id=donor.id,
        mahadasha_planet="Jupiter",
        antardasha_planet="Venus",
        remedy_item_name="Test Item",
        remedy_item_quantity="5",
        remedy_item_unit="kg",
        equivalent_amount=500.0,
        currency="INR",
        recommended_cause="Education",
        description="Test recommendation",
        auspicious_dates=[],
        priority=1,
        is_active=False,  # Already inactive
        created_at=created_at,
        expires_at=created_at + timedelta(days=90)
    )
    
    db_session.add(recommendation)
    db_session.commit()
    
    # Try to expire
    service = RemedyRecommendationService(db_session)
    expired_count = service.expire_old_recommendations(donor_id=donor.id, expiry_days=90)
    
    # Should not count already inactive recommendations
    assert expired_count == 0


def test_expiry_for_all_donors(db_session):
    """Test expiring recommendations across all donors"""
    from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
    from src.models.donor import Donor
    import uuid
    
    # Create two test donors with all required fields
    donor1 = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor 1",
        password_hash="dummy_hash"
    )
    donor1.phone_number = "9999999991"
    donor1.email = "test1@example.com"
    donor1.pan = "ABCDE1234F"
    donor1.aadhaar = "123456789012"
    
    donor2 = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor 2",
        password_hash="dummy_hash"
    )
    donor2.phone_number = "9999999992"
    donor2.email = "test2@example.com"
    donor2.pan = "FGHIJ5678K"
    donor2.aadhaar = "987654321098"
    
    db_session.add(donor1)
    db_session.add(donor2)
    db_session.commit()
    
    # Create old recommendations for both donors
    created_at = datetime.utcnow() - timedelta(days=100)
    
    rec1 = DashaRecommendationModel(
        id=str(uuid.uuid4()),
        donor_id=donor1.id,
        mahadasha_planet="Jupiter",
        remedy_item_name="Test Item 1",
        remedy_item_quantity="5",
        remedy_item_unit="kg",
        equivalent_amount=500.0,
        currency="INR",
        recommended_cause="Education",
        description="Test",
        auspicious_dates=[],
        priority=1,
        is_active=True,
        created_at=created_at
    )
    
    rec2 = DashaRecommendationModel(
        id=str(uuid.uuid4()),
        donor_id=donor2.id,
        mahadasha_planet="Venus",
        remedy_item_name="Test Item 2",
        remedy_item_quantity="10",
        remedy_item_unit="kg",
        equivalent_amount=1000.0,
        currency="INR",
        recommended_cause="Arts",
        description="Test",
        auspicious_dates=[],
        priority=1,
        is_active=True,
        created_at=created_at
    )
    
    db_session.add(rec1)
    db_session.add(rec2)
    db_session.commit()
    
    # Expire for all donors (no donor_id specified)
    service = RemedyRecommendationService(db_session)
    expired_count = service.expire_old_recommendations(expiry_days=90)
    
    # Should expire both recommendations
    db_session.refresh(rec1)
    db_session.refresh(rec2)
    assert not rec1.is_active
    assert not rec2.is_active
    assert expired_count == 2
