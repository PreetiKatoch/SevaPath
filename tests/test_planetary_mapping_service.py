"""Tests for PlanetaryMappingService"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from decimal import Decimal
import uuid

from src.services.planetary_mapping_service import PlanetaryMappingService
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from src.models.ngo_dasha_tag import NGODashaTag
from src.models.ngo import NGO, NGOStatus
from datetime import date


# ============================================================================
# Hypothesis Strategies
# ============================================================================

# Strategy for valid planet names
valid_planets = st.sampled_from([
    'Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'
])

# Strategy for remedy types
remedy_types_strategy = st.lists(
    st.sampled_from([
        'food_grains', 'clothing', 'education_materials', 
        'medical_supplies', 'religious_items', 'general'
    ]),
    min_size=1,
    max_size=5,
    unique=True
)


# ============================================================================
# Property-Based Tests
# ============================================================================

@pytest.mark.property
@given(
    planet=valid_planets,
    remedy_types1=remedy_types_strategy,
    remedy_types2=remedy_types_strategy
)
@settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_ngo_dasha_tag_uniqueness(db_session, planet, remedy_types1, remedy_types2):
    """
    **Feature: vedic-astrology-donations, Property 6: NGO Dasha Tag Uniqueness**
    **Validates: Requirements 10.1, 10.3**
    
    Property: For any NGO and planet combination, there should be at most one active dasha tag record.
    
    Test: When tagging an NGO with the same planet twice, the second tag should update the first
    rather than creating a duplicate.
    """
    # Create a test NGO
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TEST{uuid.uuid4().hex[:8]}",
        pan=f"TEST{uuid.uuid4().hex[:6].upper()}",
        name="Test NGO for Dasha Tags",
        description="Test NGO",
        causes=["Education"],
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email=f"test{uuid.uuid4().hex[:8]}@example.com",
        address="Test Address",
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today(),
        compliance_certificates=[],
        legal_disputes=[],
        official_qr_codes=[],
        official_vpas=[]
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    
    # Create service
    service = PlanetaryMappingService(db_session)
    
    # Tag the NGO with a planet and first set of remedy types
    tag1 = service.tag_ngo_with_dasha(ngo.id, planet, remedy_types1)
    
    # Count tags for this NGO and planet
    count_after_first = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id,
        NGODashaTag.planet == planet
    ).count()
    
    # Should have exactly one tag
    assert count_after_first == 1, f"Expected 1 tag after first tagging, got {count_after_first}"
    
    # Tag the same NGO with the same planet but different remedy types
    tag2 = service.tag_ngo_with_dasha(ngo.id, planet, remedy_types2)
    
    # Count tags again
    count_after_second = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id,
        NGODashaTag.planet == planet
    ).count()
    
    # Should still have exactly one tag (updated, not duplicated)
    assert count_after_second == 1, f"Expected 1 tag after second tagging, got {count_after_second}"
    
    # The tag IDs should be the same (same record updated)
    assert tag1.id == tag2.id, "Tag ID should remain the same when updating"
    
    # The remedy types should be updated to the second set
    assert tag2.remedy_types == remedy_types2, "Remedy types should be updated"
    
    # Verify in database
    final_tag = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id,
        NGODashaTag.planet == planet
    ).first()
    
    assert final_tag is not None, "Tag should exist in database"
    assert final_tag.remedy_types == remedy_types2, "Database should have updated remedy types"


# ============================================================================
# Unit Tests
# ============================================================================

def test_get_causes_for_planet_with_mapping(db_session):
    """Test getting causes for a planet that has a mapping"""
    # Create a planetary mapping
    mapping = PlanetaryRemedyMapping(
        id=str(uuid.uuid4()),
        planet='Jupiter',
        associated_causes=['Education', 'Child Welfare', 'Religious'],
        remedy_items=[
            {
                'name': 'Yellow Channa Daal',
                'quantity': 5,
                'unit': 'kg',
                'base_price_inr': 120
            }
        ],
        description='Jupiter (Brihaspati) - Planet of wisdom and expansion'
    )
    db_session.add(mapping)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    causes = service.get_causes_for_planet('Jupiter')
    
    assert causes == ['Education', 'Child Welfare', 'Religious']


def test_get_causes_for_planet_without_mapping(db_session):
    """Test getting causes for a planet without a mapping returns empty list"""
    service = PlanetaryMappingService(db_session)
    causes = service.get_causes_for_planet('Mars')
    
    assert causes == []


def test_get_causes_for_invalid_planet(db_session):
    """Test that invalid planet raises ValueError"""
    service = PlanetaryMappingService(db_session)
    
    with pytest.raises(ValueError, match="Invalid planet"):
        service.get_causes_for_planet('InvalidPlanet')


def test_get_remedy_items_for_planet(db_session):
    """Test getting remedy items for a planet"""
    # Create a planetary mapping
    mapping = PlanetaryRemedyMapping(
        id=str(uuid.uuid4()),
        planet='Jupiter',
        associated_causes=['Education'],
        remedy_items=[
            {
                'name': 'Yellow Channa Daal',
                'quantity': 5,
                'unit': 'kg',
                'base_price_inr': 120
            },
            {
                'name': 'Yellow Cloth',
                'quantity': 1,
                'unit': 'meter',
                'base_price_inr': 200
            }
        ],
        description='Jupiter'
    )
    db_session.add(mapping)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    items = service.get_remedy_items_for_planet('Jupiter')
    
    assert len(items) == 2
    assert items[0].name == 'Yellow Channa Daal'
    assert items[0].quantity == 5
    assert items[0].unit == 'kg'
    assert items[0].base_price_inr == Decimal('120')
    assert items[0].equivalent_amount == Decimal('600')  # 5 * 120
    
    assert items[1].name == 'Yellow Cloth'
    assert items[1].equivalent_amount == Decimal('200')  # 1 * 200


def test_get_all_planets(db_session):
    """Test getting all nine planets"""
    # Create a mapping for Jupiter
    mapping = PlanetaryRemedyMapping(
        id=str(uuid.uuid4()),
        planet='Jupiter',
        associated_causes=['Education', 'Child Welfare'],
        remedy_items=[
            {
                'name': 'Yellow Channa Daal',
                'quantity': 5,
                'unit': 'kg',
                'base_price_inr': 120
            }
        ],
        description='Jupiter (Brihaspati) - Planet of wisdom'
    )
    db_session.add(mapping)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    planets = service.get_all_planets()
    
    # Should return all 9 planets
    assert len(planets) == 9
    
    # Check planet names
    planet_names = [p.name for p in planets]
    expected_names = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
    assert set(planet_names) == set(expected_names)
    
    # Check Jupiter has data
    jupiter = next(p for p in planets if p.name == 'Jupiter')
    assert jupiter.sanskrit_name == 'Brihaspati'
    assert jupiter.associated_causes == ['Education', 'Child Welfare']
    assert len(jupiter.remedy_items) == 1
    
    # Check other planets have default data
    mars = next(p for p in planets if p.name == 'Mars')
    assert mars.sanskrit_name == 'Mangala'
    assert mars.associated_causes == []


def test_tag_ngo_with_dasha_creates_new_tag(db_session, ngo):
    """Test creating a new dasha tag for an NGO"""
    service = PlanetaryMappingService(db_session)
    
    tag = service.tag_ngo_with_dasha(
        ngo.id,
        'Jupiter',
        ['food_grains', 'education_materials']
    )
    
    assert tag.ngo_id == ngo.id
    assert tag.planet == 'Jupiter'
    assert tag.remedy_types == ['food_grains', 'education_materials']
    
    # Verify in database
    db_tag = db_session.query(NGODashaTag).filter(NGODashaTag.id == tag.id).first()
    assert db_tag is not None
    assert db_tag.planet == 'Jupiter'


def test_tag_ngo_with_dasha_updates_existing_tag(db_session, ngo):
    """Test updating an existing dasha tag"""
    service = PlanetaryMappingService(db_session)
    
    # Create first tag
    tag1 = service.tag_ngo_with_dasha(
        ngo.id,
        'Jupiter',
        ['food_grains']
    )
    
    # Update with different remedy types
    tag2 = service.tag_ngo_with_dasha(
        ngo.id,
        'Jupiter',
        ['food_grains', 'education_materials', 'clothing']
    )
    
    # Should be the same tag ID
    assert tag1.id == tag2.id
    
    # Remedy types should be updated
    assert tag2.remedy_types == ['food_grains', 'education_materials', 'clothing']
    
    # Should only be one tag in database
    count = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id,
        NGODashaTag.planet == 'Jupiter'
    ).count()
    assert count == 1


def test_tag_ngo_with_invalid_planet(db_session, ngo):
    """Test that tagging with invalid planet raises ValueError"""
    service = PlanetaryMappingService(db_session)
    
    with pytest.raises(ValueError, match="Invalid planet"):
        service.tag_ngo_with_dasha(ngo.id, 'InvalidPlanet', ['food_grains'])


def test_tag_ngo_with_nonexistent_ngo(db_session):
    """Test that tagging nonexistent NGO raises ValueError"""
    service = PlanetaryMappingService(db_session)
    
    with pytest.raises(ValueError, match="NGO with id .* not found"):
        service.tag_ngo_with_dasha('nonexistent-id', 'Jupiter', ['food_grains'])


def test_search_ngos_by_dasha(db_session):
    """Test searching NGOs by dasha planet"""
    # Create NGOs
    ngo1 = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO001",
        pan="NGOA1234A",
        name="Education NGO",
        description="Education focused",
        causes=["Education"],
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="ngo1@example.com",
        address="Address 1",
        bank_account={"account_number": "123", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        is_active=True,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today()
    )
    
    ngo2 = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO002",
        pan="NGOA1234B",
        name="Healthcare NGO",
        description="Healthcare focused",
        causes=["Healthcare"],
        city="Delhi",
        state="Delhi",
        phone_number="9876543211",
        email="ngo2@example.com",
        address="Address 2",
        bank_account={"account_number": "456", "ifsc": "HDFC0001234", "bank_name": "HDFC"},
        status=NGOStatus.APPROVED,
        is_active=True,
        rating_overall=4.0,
        rating_compliance=4.0,
        rating_efficiency=4.0,
        rating_transparency=4.0,
        rating_legal_history=4.0,
        rating_last_updated=date.today()
    )
    
    db_session.add(ngo1)
    db_session.add(ngo2)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    
    # Tag NGOs
    service.tag_ngo_with_dasha(ngo1.id, 'Jupiter', ['food_grains', 'education_materials'])
    service.tag_ngo_with_dasha(ngo2.id, 'Moon', ['medical_supplies'])
    
    # Search for Jupiter NGOs
    jupiter_ngos = service.search_ngos_by_dasha('Jupiter')
    assert len(jupiter_ngos) == 1
    assert jupiter_ngos[0].id == ngo1.id
    
    # Search for Moon NGOs
    moon_ngos = service.search_ngos_by_dasha('Moon')
    assert len(moon_ngos) == 1
    assert moon_ngos[0].id == ngo2.id
    
    # Search for Mars NGOs (none tagged)
    mars_ngos = service.search_ngos_by_dasha('Mars')
    assert len(mars_ngos) == 0


def test_search_ngos_by_dasha_with_remedy_type(db_session):
    """Test searching NGOs by dasha planet and remedy type"""
    # Create NGO
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO001",
        pan="NGOA1234A",
        name="Multi-purpose NGO",
        description="Supports multiple remedies",
        causes=["Education", "Healthcare"],
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="ngo@example.com",
        address="Address",
        bank_account={"account_number": "123", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        is_active=True,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today()
    )
    
    db_session.add(ngo)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    
    # Tag with multiple remedy types
    service.tag_ngo_with_dasha(ngo.id, 'Jupiter', ['food_grains', 'education_materials'])
    
    # Search with matching remedy type
    ngos = service.search_ngos_by_dasha('Jupiter', 'food_grains')
    assert len(ngos) == 1
    assert ngos[0].id == ngo.id
    
    # Search with non-matching remedy type
    ngos = service.search_ngos_by_dasha('Jupiter', 'medical_supplies')
    assert len(ngos) == 0


def test_search_ngos_excludes_inactive_and_unapproved(db_session):
    """Test that search only returns approved and active NGOs"""
    # Create inactive NGO
    ngo_inactive = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO001",
        pan="NGOA1234A",
        name="Inactive NGO",
        description="Inactive",
        causes=["Education"],
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="ngo1@example.com",
        address="Address",
        bank_account={"account_number": "123", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        is_active=False,  # Inactive
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today()
    )
    
    # Create pending NGO
    ngo_pending = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO002",
        pan="NGOA1234B",
        name="Pending NGO",
        description="Pending",
        causes=["Education"],
        city="Delhi",
        state="Delhi",
        phone_number="9876543211",
        email="ngo2@example.com",
        address="Address",
        bank_account={"account_number": "456", "ifsc": "HDFC0001234", "bank_name": "HDFC"},
        status=NGOStatus.PENDING,  # Not approved
        is_active=True,
        rating_overall=4.0,
        rating_compliance=4.0,
        rating_efficiency=4.0,
        rating_transparency=4.0,
        rating_legal_history=4.0,
        rating_last_updated=date.today()
    )
    
    db_session.add(ngo_inactive)
    db_session.add(ngo_pending)
    db_session.commit()
    
    service = PlanetaryMappingService(db_session)
    
    # Tag both NGOs
    service.tag_ngo_with_dasha(ngo_inactive.id, 'Jupiter', ['food_grains'])
    service.tag_ngo_with_dasha(ngo_pending.id, 'Jupiter', ['food_grains'])
    
    # Search should return neither
    ngos = service.search_ngos_by_dasha('Jupiter')
    assert len(ngos) == 0


# ============================================================================
# Tests for Causes-Based Methods (Remedy to Causes Rollback)
# ============================================================================

def test_get_ngo_causes_for_remedy_books(db_session):
    """Test converting 'books' remedy to causes"""
    service = PlanetaryMappingService(db_session)
    causes = service.get_ngo_causes_for_remedy("Books")
    assert causes == ["Children_education"]


def test_get_ngo_causes_for_remedy_wheelchair(db_session):
    """Test converting 'wheelchair' remedy to causes"""
    service = PlanetaryMappingService(db_session)
    causes = service.get_ngo_causes_for_remedy("Wheelchair")
    assert causes == ["Disability"]


def test_get_ngo_causes_for_remedy_channa_dal(db_session):
    """Test converting 'channa dal' remedy to multiple causes"""
    service = PlanetaryMappingService(db_session)
    causes = service.get_ngo_causes_for_remedy("channa dal")
    assert "Children_education" in causes
    assert "Children_nutrition" in causes


def test_get_ngo_causes_for_remedy_case_insensitive(db_session):
    """Test case-insensitive matching"""
    service = PlanetaryMappingService(db_session)
    causes1 = service.get_ngo_causes_for_remedy("BOOKS")
    causes2 = service.get_ngo_causes_for_remedy("books")
    causes3 = service.get_ngo_causes_for_remedy("Books")
    assert causes1 == causes2 == causes3


def test_get_ngo_causes_for_remedy_partial_match(db_session):
    """Test partial matching"""
    service = PlanetaryMappingService(db_session)
    # "yellow chana dal" should match "chana dal" mapping
    causes = service.get_ngo_causes_for_remedy("yellow chana dal")
    assert "Children_education" in causes
    assert "Children_nutrition" in causes


def test_get_ngo_causes_for_remedy_not_found(db_session):
    """Test unknown remedy returns empty list"""
    service = PlanetaryMappingService(db_session)
    causes = service.get_ngo_causes_for_remedy("unknown_remedy_item_xyz")
    assert causes == []


def test_get_ngo_tags_for_remedy_deprecated_warning(db_session, caplog):
    """Test that old method logs deprecation warning"""
    import logging
    caplog.set_level(logging.WARNING)
    
    service = PlanetaryMappingService(db_session)
    causes = service.get_ngo_tags_for_remedy("Books")
    
    # Should still work (backward compatibility)
    assert causes == ["Children_education"]
    
    # Should log deprecation warning
    assert any("deprecated" in record.message.lower() for record in caplog.records)


def test_get_ngo_tags_for_remedy_calls_new_method(db_session):
    """Test that old method calls new method internally"""
    service = PlanetaryMappingService(db_session)
    
    # Both methods should return the same result
    old_result = service.get_ngo_tags_for_remedy("wheelchair")
    new_result = service.get_ngo_causes_for_remedy("wheelchair")
    
    assert old_result == new_result
