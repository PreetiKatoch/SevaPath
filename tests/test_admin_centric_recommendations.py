"""
Tests for admin-centric recommendation generation

These tests validate that the recommendation service uses admin-controlled
remedy mappings instead of hardcoded logic.

Requirements: BR-2.1, BR-2.2
"""
import pytest
import uuid
from datetime import datetime, date, time
from decimal import Decimal
from sqlalchemy.orm import Session

from src.models.donor import Donor, LanguageEnum
from src.models.remedy import Remedy
from src.models.ngo import NGO
from src.models.ngo_remedy_mapping import NGORemedyMapping
from src.models.admin_user import AdminUser
from src.services.remedy_recommendation_service import RemedyRecommendationService
from src.services.dasha_calculation_service import DashaCalculationService


@pytest.fixture
def admin_user(db_session: Session):
    """Create a test admin user"""
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin",
        password_hash="dummy_hash",
        email="admin@test.com",
        role="super_admin",
        is_active=True
    )
    db_session.add(admin)
    db_session.commit()
    return admin


@pytest.fixture
def test_donor(db_session: Session):
    """Create a test donor with dasha information"""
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
    # Set encrypted fields
    donor.phone_number = "9999999999"
    donor.email = "test@example.com"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.date_of_birth = date(1990, 5, 15)
    donor.time_of_birth = time(14, 30, 0)
    
    db_session.add(donor)
    db_session.commit()
    return donor


@pytest.fixture
def jupiter_remedy(db_session: Session, admin_user: AdminUser):
    """Create a Jupiter remedy"""
    remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        item="Yellow Channa Dal",
        quantity="5",
        unit="kg",
        recipient_type="children",
        base_price_inr=Decimal("150.00"),
        priority=1,
        is_active=True,
        created_by=admin_user.id
    )
    db_session.add(remedy)
    db_session.commit()
    return remedy


@pytest.fixture
def venus_remedy(db_session: Session, admin_user: AdminUser):
    """Create a Venus remedy"""
    remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Venus",
        item="White Rice",
        quantity="10",
        unit="kg",
        recipient_type="women",
        base_price_inr=Decimal("50.00"),
        priority=1,
        is_active=True,
        created_by=admin_user.id
    )
    db_session.add(remedy)
    db_session.commit()
    return remedy


@pytest.fixture
def test_ngo(db_session: Session):
    """Create a test NGO"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        name="Test NGO",
        registration_number="REG123",
        status="approved",
        is_active=True,
        causes=["Education", "Child Welfare"],
        rating_overall=4.5,
        city="Mumbai",
        state="Maharashtra",
        address="Test Address",
        phone_number="9876543210"
    )
    # Set encrypted fields
    ngo.email = "ngo@test.com"
    ngo.pan = "NGOAB1234C"
    
    db_session.add(ngo)
    db_session.commit()
    return ngo


def test_admin_centric_recommendation_generation(
    db_session: Session,
    test_donor: Donor,
    jupiter_remedy: Remedy,
    venus_remedy: Remedy,
    test_ngo: NGO,
    admin_user: AdminUser
):
    """
    Test that recommendations are generated using admin-controlled mappings
    
    Requirements: BR-2.1, BR-2.2
    """
    # Create admin mappings
    jupiter_mapping = NGORemedyMapping(
        id=str(uuid.uuid4()),
        ngo_id=test_ngo.id,
        remedy_id=jupiter_remedy.id,
        status="approved",
        mapped_by=admin_user.id,
        mapping_reason="NGO specializes in child education programs",
        is_active=True
    )
    
    venus_mapping = NGORemedyMapping(
        id=str(uuid.uuid4()),
        ngo_id=test_ngo.id,
        remedy_id=venus_remedy.id,
        status="approved",
        mapped_by=admin_user.id,
        mapping_reason="NGO supports women empowerment",
        is_active=True
    )
    
    db_session.add(jupiter_mapping)
    db_session.add(venus_mapping)
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Verify recommendations were generated
    assert len(recommendations) > 0, "Should generate recommendations"
    
    # Verify recommendations use admin-controlled remedies
    remedy_names = [rec.remedy_item.name for rec in recommendations]
    assert "Yellow Channa Dal" in remedy_names or "White Rice" in remedy_names
    
    # Verify NGOs are from admin mappings
    for rec in recommendations:
        assert test_ngo.id in rec.matching_ngos, \
            f"Recommendation should include admin-mapped NGO"


def test_no_recommendations_without_mappings(
    db_session: Session,
    test_donor: Donor,
    jupiter_remedy: Remedy,
    venus_remedy: Remedy
):
    """
    Test that no NGOs are returned if there are no admin mappings
    
    Requirements: BR-2.1, BR-2.2
    """
    # Don't create any mappings
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Recommendations should be generated but with no matching NGOs
    for rec in recommendations:
        assert len(rec.matching_ngos) == 0, \
            "Should have no matching NGOs without admin mappings"


def test_only_approved_mappings_used(
    db_session: Session,
    test_donor: Donor,
    jupiter_remedy: Remedy,
    test_ngo: NGO,
    admin_user: AdminUser
):
    """
    Test that only approved mappings are used in recommendations
    
    Requirements: BR-2.1, BR-2.2
    """
    # Create pending mapping (should not be used)
    pending_mapping = NGORemedyMapping(
        id=str(uuid.uuid4()),
        ngo_id=test_ngo.id,
        remedy_id=jupiter_remedy.id,
        status="pending",
        mapped_by=admin_user.id,
        mapping_reason="Pending approval",
        is_active=True
    )
    
    db_session.add(pending_mapping)
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Verify NGO is not included (mapping is pending)
    for rec in recommendations:
        if rec.remedy_item.name == "Yellow Channa Dal":
            assert test_ngo.id not in rec.matching_ngos, \
                "Should not include NGOs with pending mappings"


def test_inactive_mappings_not_used(
    db_session: Session,
    test_donor: Donor,
    jupiter_remedy: Remedy,
    test_ngo: NGO,
    admin_user: AdminUser
):
    """
    Test that inactive mappings are not used in recommendations
    
    Requirements: BR-2.1, BR-2.2
    """
    # Create inactive mapping
    inactive_mapping = NGORemedyMapping(
        id=str(uuid.uuid4()),
        ngo_id=test_ngo.id,
        remedy_id=jupiter_remedy.id,
        status="approved",
        mapped_by=admin_user.id,
        mapping_reason="Test mapping",
        is_active=False  # Inactive
    )
    
    db_session.add(inactive_mapping)
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Verify NGO is not included (mapping is inactive)
    for rec in recommendations:
        if rec.remedy_item.name == "Yellow Channa Dal":
            assert test_ngo.id not in rec.matching_ngos, \
                "Should not include NGOs with inactive mappings"


def test_ngos_ordered_by_rating(
    db_session: Session,
    test_donor: Donor,
    jupiter_remedy: Remedy,
    admin_user: AdminUser
):
    """
    Test that NGOs are ordered by rating in recommendations
    
    Requirements: BR-2.2
    """
    # Create multiple NGOs with different ratings
    ngo1 = NGO(
        id=str(uuid.uuid4()),
        name="Low Rating NGO",
        registration_number="REG001",
        status="approved",
        is_active=True,
        causes=["Education"],
        rating_overall=3.0,
        city="Mumbai",
        state="Maharashtra",
        address="Address 1",
        phone_number="9876543211"
    )
    ngo1.email = "ngo1@test.com"
    ngo1.pan = "NGO1A1234C"
    
    ngo2 = NGO(
        id=str(uuid.uuid4()),
        name="High Rating NGO",
        registration_number="REG002",
        status="approved",
        is_active=True,
        causes=["Education"],
        rating_overall=4.8,
        city="Delhi",
        state="Delhi",
        address="Address 2",
        phone_number="9876543212"
    )
    ngo2.email = "ngo2@test.com"
    ngo2.pan = "NGO2B5678D"
    
    ngo3 = NGO(
        id=str(uuid.uuid4()),
        name="Medium Rating NGO",
        registration_number="REG003",
        status="approved",
        is_active=True,
        causes=["Education"],
        rating_overall=4.0,
        city="Bangalore",
        state="Karnataka",
        address="Address 3",
        phone_number="9876543213"
    )
    ngo3.email = "ngo3@test.com"
    ngo3.pan = "NGO3C9012E"
    
    db_session.add_all([ngo1, ngo2, ngo3])
    db_session.commit()
    
    # Create mappings for all NGOs
    for ngo in [ngo1, ngo2, ngo3]:
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=ngo.id,
            remedy_id=jupiter_remedy.id,
            status="approved",
            mapped_by=admin_user.id,
            mapping_reason="Test mapping",
            is_active=True
        )
        db_session.add(mapping)
    
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Find Jupiter recommendation
    jupiter_rec = None
    for rec in recommendations:
        if rec.remedy_item.name == "Yellow Channa Dal":
            jupiter_rec = rec
            break
    
    assert jupiter_rec is not None, "Should have Jupiter recommendation"
    assert len(jupiter_rec.matching_ngos) == 3, "Should have 3 NGOs"
    
    # Verify NGOs are ordered by rating (highest first)
    assert jupiter_rec.matching_ngos[0] == ngo2.id, "Highest rated NGO should be first"
    assert jupiter_rec.matching_ngos[1] == ngo3.id, "Medium rated NGO should be second"
    assert jupiter_rec.matching_ngos[2] == ngo1.id, "Lowest rated NGO should be last"


def test_inactive_remedies_not_used(
    db_session: Session,
    test_donor: Donor,
    admin_user: AdminUser
):
    """
    Test that inactive remedies are not used in recommendations
    
    Requirements: BR-2.1
    """
    # Create inactive remedy
    inactive_remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        item="Inactive Item",
        quantity="5",
        unit="kg",
        base_price_inr=Decimal("100.00"),
        priority=1,
        is_active=False,  # Inactive
        created_by=admin_user.id
    )
    db_session.add(inactive_remedy)
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id)
    
    # Verify inactive remedy is not in recommendations
    remedy_names = [rec.remedy_item.name for rec in recommendations]
    assert "Inactive Item" not in remedy_names, \
        "Should not include inactive remedies"


def test_remedy_priority_ordering(
    db_session: Session,
    test_donor: Donor,
    admin_user: AdminUser
):
    """
    Test that remedies are ordered by priority
    
    Requirements: BR-2.1
    """
    # Update donor's dasha to Jupiter to match our remedies
    test_donor.current_mahadasha = "Jupiter"
    test_donor.current_antardasha = "Jupiter"
    test_donor.dasha_last_calculated = datetime.utcnow()  # Prevent recalculation
    db_session.commit()
    
    # Create multiple Jupiter remedies with different priorities
    remedy1 = Remedy(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        item="Low Priority Item",
        quantity="5",
        unit="kg",
        base_price_inr=Decimal("100.00"),
        priority=10,  # Lower priority
        is_active=True,
        created_by=admin_user.id
    )
    
    remedy2 = Remedy(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        item="High Priority Item",
        quantity="3",
        unit="kg",
        base_price_inr=Decimal("150.00"),
        priority=1,  # Higher priority
        is_active=True,
        created_by=admin_user.id
    )
    
    db_session.add_all([remedy1, remedy2])
    db_session.commit()
    
    # Generate recommendations
    dasha_service = DashaCalculationService(db_session)
    service = RemedyRecommendationService(db_session, dasha_calculation_service=dasha_service)
    recommendations = service.generate_recommendations(test_donor.id, force_regenerate=True)
    
    # Find Jupiter recommendations
    jupiter_recs = [rec for rec in recommendations if rec.mahadasha_planet == "Jupiter"]
    
    # Verify high priority remedy comes first
    assert len(jupiter_recs) >= 2, f"Should have at least 2 Jupiter recommendations, got {len(jupiter_recs)}"
    assert jupiter_recs[0].remedy_item.name == "High Priority Item", \
        "High priority remedy should come first"
    assert jupiter_recs[1].remedy_item.name == "Low Priority Item", \
        "Low priority remedy should come second"
