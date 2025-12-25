"""
Property-based tests for DashaCalculationService

These tests validate correctness properties from the design document.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date, time, datetime, timedelta
from unittest.mock import Mock, patch
import uuid

from src.services.dasha_calculation_service import DashaCalculationService, DashaCalculationError
from src.services.vedic_astrology_service import VedicAstrologyService
from src.models.donor import Donor, LanguageEnum
from src.schemas.vedic_astrology import BirthDetailsRequest, DashaPeriod, DashaPeriods


# ============================================================================
# Hypothesis Strategies
# ============================================================================

@st.composite
def valid_birth_dates(draw):
    """Generate valid birth dates between 1900 and today"""
    start_date = date(1900, 1, 1)
    end_date = date.today()
    days_between = (end_date - start_date).days
    random_days = draw(st.integers(min_value=0, max_value=days_between))
    return start_date + timedelta(days=random_days)


@st.composite
def valid_birth_times(draw):
    """Generate valid birth times"""
    hour = draw(st.integers(min_value=0, max_value=23))
    minute = draw(st.integers(min_value=0, max_value=59))
    second = draw(st.integers(min_value=0, max_value=59))
    return time(hour, minute, second)


@st.composite
def valid_place_names(draw):
    """Generate valid place names for testing"""
    places = [
        "Mumbai, India",
        "Delhi, India",
        "Bangalore, India",
        "Chennai, India",
        "Kolkata, India",
        "Hyderabad, India",
        "Pune, India",
        "Ahmedabad, India"
    ]
    return draw(st.sampled_from(places))


# ============================================================================
# Property 1: Birth Detail Encryption Consistency
# **Feature: vedic-astrology-donations, Property 1: Birth Detail Encryption Consistency**
# **Validates: Requirements 1.5, 6.1**
# ============================================================================

@pytest.mark.property
@settings(max_examples=100)
@given(
    birth_date=valid_birth_dates(),
    birth_time=valid_birth_times()
)
def test_birth_detail_encryption_consistency(birth_date, birth_time):
    """
    Property 1: Birth Detail Encryption Consistency
    
    For any donor with birth details, encrypting then decrypting the date of birth 
    and time of birth should return the original values.
    
    **Feature: vedic-astrology-donations, Property 1: Birth Detail Encryption Consistency**
    **Validates: Requirements 1.5, 6.1**
    """
    # Create database session for this test
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from src.database import Base
    
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db_session = SessionLocal()
    
    try:
        # Create a test donor
        donor = Donor(
            id=str(uuid.uuid4()),
            name="Test Donor",
            address="123 Test Street",
            password_hash="hashed_password",
            is_active=True,
            share_contact_with_ngos=False,
            share_contact_with_third_parties=False,
            allow_marketing_communications=False,
            preferred_language=LanguageEnum.ENGLISH
        )
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.email = "test@example.com"
        donor.phone_number = "+919876543210"
        
        db_session.add(donor)
        db_session.commit()
        db_session.refresh(donor)
        
        # Set birth details (encryption happens automatically via properties)
        donor.date_of_birth = birth_date
        donor.time_of_birth = birth_time
        
        db_session.commit()
        db_session.refresh(donor)
        
        # Retrieve and decrypt (decryption happens automatically via properties)
        retrieved_date = donor.date_of_birth
        retrieved_time = donor.time_of_birth
        
        # Round-trip should preserve the original values
        assert retrieved_date == birth_date, \
            f"Date of birth round-trip failed: {birth_date} != {retrieved_date}"
        assert retrieved_time == birth_time, \
            f"Time of birth round-trip failed: {birth_time} != {retrieved_time}"
    finally:
        db_session.close()


# ============================================================================
# Property 9: Dasha Recalculation Trigger
# **Feature: vedic-astrology-donations, Property 9: Dasha Recalculation Trigger**
# **Validates: Requirements 2.4**
# ============================================================================

@pytest.mark.property
@settings(max_examples=100, deadline=5000)
@given(
    initial_birth_date=valid_birth_dates(),
    initial_birth_time=valid_birth_times(),
    initial_place=valid_place_names(),
    updated_birth_date=valid_birth_dates(),
    updated_birth_time=valid_birth_times(),
    updated_place=valid_place_names()
)
def test_dasha_recalculation_trigger(
    initial_birth_date,
    initial_birth_time,
    initial_place,
    updated_birth_date,
    updated_birth_time,
    updated_place
):
    """
    Property 9: Dasha Recalculation Trigger
    
    For any donor whose birth details are updated, the dasha_last_calculated timestamp 
    should be set to null or the dasha should be recalculated.
    
    **Feature: vedic-astrology-donations, Property 9: Dasha Recalculation Trigger**
    **Validates: Requirements 2.4**
    """
    # Create database session for this test
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from src.database import Base
    
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db_session = SessionLocal()
    
    try:
        # Create a test donor with initial birth details
        donor = Donor(
            id=str(uuid.uuid4()),
            name="Test Donor",
            address="123 Test Street",
            password_hash="hashed_password",
            is_active=True,
            share_contact_with_ngos=False,
            share_contact_with_third_parties=False,
            allow_marketing_communications=False,
            preferred_language=LanguageEnum.ENGLISH
        )
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.email = "test@example.com"
        donor.phone_number = "+919876543210"
        
        # Set initial birth details
        donor.date_of_birth = initial_birth_date
        donor.time_of_birth = initial_birth_time
        donor.place_of_birth = initial_place
        donor.birth_latitude = 19.0760
        donor.birth_longitude = 72.8777
        
        # Simulate that dasha was previously calculated
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        donor.mahadasha_start_date = date(2020, 1, 1)
        donor.mahadasha_end_date = date(2036, 1, 1)
        donor.antardasha_start_date = date(2023, 1, 1)
        donor.antardasha_end_date = date(2026, 1, 1)
        donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=5)
        
        db_session.add(donor)
        db_session.commit()
        db_session.refresh(donor)
        
        # Store the previous calculation timestamp
        previous_calculation_time = donor.dasha_last_calculated
        
        # Create service with mocked VedicAstrologyService to avoid actual calculations
        mock_vedic_service = Mock(spec=VedicAstrologyService)
        mock_vedic_service.validate_birth_details.return_value = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Mock geocoding to return coordinates
        with patch.object(DashaCalculationService, '_geocode_place', return_value=(19.0760, 72.8777)):
            service = DashaCalculationService(db_session, mock_vedic_service)
            
            # Update birth details
            birth_details_request = BirthDetailsRequest(
                date_of_birth=updated_birth_date,
                time_of_birth=updated_birth_time,
                place_of_birth=updated_place
            )
            
            try:
                updated_donor = service.update_donor_birth_details(donor.id, birth_details_request)
                
                # Property: After updating birth details, dasha_last_calculated should be None
                # This invalidates the previous calculation and triggers recalculation
                assert updated_donor.dasha_last_calculated is None, \
                    "dasha_last_calculated should be set to None after birth details update"
                
                # Additionally, the dasha fields should be cleared
                assert updated_donor.current_mahadasha is None, \
                    "current_mahadasha should be cleared after birth details update"
                assert updated_donor.current_antardasha is None, \
                    "current_antardasha should be cleared after birth details update"
                
            except DashaCalculationError as e:
                # If validation fails, that's acceptable for this property test
                # The property is about what happens when update succeeds
                pass
    finally:
        db_session.close()


# ============================================================================
# Unit Tests (Non-Property)
# ============================================================================

def test_update_donor_birth_details_invalidates_dasha(db_session):
    """Test that updating birth details invalidates previous dasha calculations"""
    # Create a donor with existing dasha calculation
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.email = "test@example.com"
    donor.phone_number = "+919876543210"
    
    # Set existing dasha data
    donor.current_mahadasha = "Jupiter"
    donor.current_antardasha = "Venus"
    donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=5)
    
    db_session.add(donor)
    db_session.commit()
    
    # Create service with mocked dependencies
    mock_vedic_service = Mock(spec=VedicAstrologyService)
    mock_vedic_service.validate_birth_details.return_value = {
        "valid": True,
        "errors": [],
        "warnings": []
    }
    
    with patch.object(DashaCalculationService, '_geocode_place', return_value=(19.0760, 72.8777)):
        service = DashaCalculationService(db_session, mock_vedic_service)
        
        # Update birth details
        birth_details = BirthDetailsRequest(
            date_of_birth=date(1990, 5, 15),
            time_of_birth=time(14, 30, 0),
            place_of_birth="Mumbai, India"
        )
        
        updated_donor = service.update_donor_birth_details(donor.id, birth_details)
        
        # Verify dasha was invalidated
        assert updated_donor.dasha_last_calculated is None
        assert updated_donor.current_mahadasha is None
        assert updated_donor.current_antardasha is None


def test_calculate_and_store_dasha_updates_timestamp(db_session):
    """Test that calculating dasha updates the timestamp"""
    # Create a donor with birth details
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.email = "test@example.com"
    donor.phone_number = "+919876543210"
    donor.date_of_birth = date(1990, 5, 15)
    donor.time_of_birth = time(14, 30, 0)
    donor.place_of_birth = "Mumbai, India"
    donor.birth_latitude = 19.0760
    donor.birth_longitude = 72.8777
    
    db_session.add(donor)
    db_session.commit()
    
    # Create service with mocked VedicAstrologyService
    mock_vedic_service = Mock(spec=VedicAstrologyService)
    mock_dasha_periods = DashaPeriods(
        mahadasha=DashaPeriod(
            planet="Jupiter",
            start_date=date(2020, 1, 1),
            end_date=date(2036, 1, 1),
            is_current=True
        ),
        antardasha=DashaPeriod(
            planet="Venus",
            start_date=date(2023, 1, 1),
            end_date=date(2026, 1, 1),
            is_current=True
        ),
        calculated_at=datetime.utcnow()
    )
    mock_vedic_service.calculate_dasha_periods.return_value = mock_dasha_periods
    
    service = DashaCalculationService(db_session, mock_vedic_service)
    
    # Calculate dasha
    before_calculation = datetime.utcnow()
    result = service.calculate_and_store_dasha(donor.id)
    after_calculation = datetime.utcnow()
    
    # Refresh donor to get updated values
    db_session.refresh(donor)
    
    # Verify timestamp was updated
    assert donor.dasha_last_calculated is not None
    assert before_calculation <= donor.dasha_last_calculated <= after_calculation
    assert donor.current_mahadasha == "Jupiter"
    assert donor.current_antardasha == "Venus"


def test_is_dasha_outdated_never_calculated(db_session):
    """Test that dasha is outdated if never calculated"""
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.dasha_last_calculated = None
    
    service = DashaCalculationService(db_session)
    
    assert service.is_dasha_outdated(donor) is True


def test_is_dasha_outdated_old_calculation(db_session):
    """Test that dasha is outdated if calculated more than 30 days ago"""
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=31)
    donor.mahadasha_end_date = date.today() + timedelta(days=365)
    donor.antardasha_end_date = date.today() + timedelta(days=180)
    
    service = DashaCalculationService(db_session)
    
    assert service.is_dasha_outdated(donor) is True


def test_is_dasha_outdated_period_ended(db_session):
    """Test that dasha is outdated if period has ended"""
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=5)
    donor.mahadasha_end_date = date.today() + timedelta(days=365)
    donor.antardasha_end_date = date.today() - timedelta(days=1)  # Ended yesterday
    
    service = DashaCalculationService(db_session)
    
    assert service.is_dasha_outdated(donor) is True


def test_is_dasha_current(db_session):
    """Test that dasha is current if recently calculated and period is active"""
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=5)
    donor.mahadasha_start_date = date.today() - timedelta(days=365)
    donor.mahadasha_end_date = date.today() + timedelta(days=365)
    donor.antardasha_start_date = date.today() - timedelta(days=30)
    donor.antardasha_end_date = date.today() + timedelta(days=180)
    
    service = DashaCalculationService(db_session)
    
    assert service.is_dasha_outdated(donor) is False
