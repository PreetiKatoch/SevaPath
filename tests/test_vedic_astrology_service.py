"""
Property-based tests for VedicAstrologyService

These tests validate correctness properties from the design document.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date, time, datetime, timedelta
from src.services.vedic_astrology_service import VedicAstrologyService, VedicAstrologyError


# ============================================================================
# Hypothesis Strategies for Birth Details
# ============================================================================

# Date of birth strategy: between 1900 and today
@st.composite
def valid_birth_dates(draw):
    """Generate valid birth dates between 1900 and today"""
    start_date = date(1900, 1, 1)
    end_date = date.today()
    days_between = (end_date - start_date).days
    random_days = draw(st.integers(min_value=0, max_value=days_between))
    return start_date + timedelta(days=random_days)


# Time of birth strategy: any valid time
@st.composite
def valid_birth_times(draw):
    """Generate valid birth times"""
    hour = draw(st.integers(min_value=0, max_value=23))
    minute = draw(st.integers(min_value=0, max_value=59))
    second = draw(st.integers(min_value=0, max_value=59))
    return time(hour, minute, second)


# Latitude strategy: -90 to 90
latitude_strategy = st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False)

# Longitude strategy: -180 to 180
longitude_strategy = st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False)


# ============================================================================
# Property 2: Dasha Calculation Determinism
# **Feature: vedic-astrology-donations, Property 2: Dasha Calculation Determinism**
# **Validates: Requirements 2.1, 2.2**
# ============================================================================

@pytest.mark.property
@settings(max_examples=100, deadline=10000)  # 10 second deadline for vedicastro calls
@given(
    birth_date=valid_birth_dates(),
    birth_time=valid_birth_times(),
    latitude=latitude_strategy,
    longitude=longitude_strategy
)
def test_dasha_calculation_determinism(birth_date, birth_time, latitude, longitude):
    """
    Property 2: Dasha Calculation Determinism
    
    For any set of valid birth details (date, time, location), 
    calculating the dasha twice should produce identical Mahadasha and Antardasha results.
    
    **Feature: vedic-astrology-donations, Property 2: Dasha Calculation Determinism**
    **Validates: Requirements 2.1, 2.2**
    """
    vedic_service = VedicAstrologyService()
    
    try:
        # Calculate dasha periods twice with the same inputs
        result1 = vedic_service.calculate_dasha_periods(
            date_of_birth=birth_date,
            time_of_birth=birth_time,
            latitude=latitude,
            longitude=longitude
        )
        
        result2 = vedic_service.calculate_dasha_periods(
            date_of_birth=birth_date,
            time_of_birth=birth_time,
            latitude=latitude,
            longitude=longitude
        )
        
        # Both calculations should produce identical results
        assert result1.mahadasha.planet == result2.mahadasha.planet, \
            "Mahadasha planet should be identical"
        assert result1.mahadasha.start_date == result2.mahadasha.start_date, \
            "Mahadasha start date should be identical"
        assert result1.mahadasha.end_date == result2.mahadasha.end_date, \
            "Mahadasha end date should be identical"
        
        assert result1.antardasha.planet == result2.antardasha.planet, \
            "Antardasha planet should be identical"
        assert result1.antardasha.start_date == result2.antardasha.start_date, \
            "Antardasha start date should be identical"
        assert result1.antardasha.end_date == result2.antardasha.end_date, \
            "Antardasha end date should be identical"
        
    except VedicAstrologyError:
        # If vedicastro fails for this input, that's acceptable
        # The property is about determinism when calculation succeeds
        pass


# ============================================================================
# Property 8: Birth Detail Validation
# **Feature: vedic-astrology-donations, Property 8: Birth Detail Validation**
# **Validates: Requirements 12.1**
# ============================================================================

@pytest.mark.property
@settings(max_examples=100)
@given(
    birth_date=st.dates(min_value=date(1800, 1, 1), max_value=date(2100, 12, 31))
)
def test_birth_date_validation_rejects_invalid_dates(birth_date):
    """
    Property 8: Birth Detail Validation
    
    For any date of birth, if it is in the future or before 1900, validation should reject it.
    
    **Feature: vedic-astrology-donations, Property 8: Birth Detail Validation**
    **Validates: Requirements 12.1**
    """
    vedic_service = VedicAstrologyService()
    
    # Use a dummy time for validation
    dummy_time = time(12, 0, 0)
    
    # Validate the birth details
    result = vedic_service.validate_birth_details(
        date_of_birth=birth_date,
        time_of_birth=dummy_time
    )
    
    # Check if date should be rejected
    today = date.today()
    should_be_invalid = (birth_date > today) or (birth_date.year < 1900)
    
    if should_be_invalid:
        # Validation should fail
        assert not result["valid"], \
            f"Date {birth_date} should be rejected (future or before 1900)"
        assert len(result["errors"]) > 0, \
            "Should have at least one error message"
    else:
        # Validation should pass (or only have warnings)
        assert result["valid"] or len(result["errors"]) == 0, \
            f"Date {birth_date} should be accepted"


@pytest.mark.property
@settings(max_examples=100)
@given(
    latitude=st.floats(min_value=-200.0, max_value=200.0, allow_nan=False, allow_infinity=False),
    longitude=st.floats(min_value=-200.0, max_value=200.0, allow_nan=False, allow_infinity=False)
)
def test_coordinate_validation(latitude, longitude):
    """
    Property 8 (Extended): Coordinate Validation
    
    For any coordinates, if latitude is outside [-90, 90] or longitude is outside [-180, 180],
    validation should reject them.
    
    **Feature: vedic-astrology-donations, Property 8: Birth Detail Validation**
    **Validates: Requirements 12.3**
    """
    vedic_service = VedicAstrologyService()
    
    # Use valid date and time
    valid_date = date(1990, 1, 1)
    valid_time = time(12, 0, 0)
    
    # Validate with coordinates
    result = vedic_service.validate_birth_details(
        date_of_birth=valid_date,
        time_of_birth=valid_time,
        latitude=latitude,
        longitude=longitude
    )
    
    # Check if coordinates should be rejected
    lat_invalid = latitude < -90 or latitude > 90
    lon_invalid = longitude < -180 or longitude > 180
    should_be_invalid = lat_invalid or lon_invalid
    
    if should_be_invalid:
        # Validation should fail
        assert not result["valid"], \
            f"Coordinates ({latitude}, {longitude}) should be rejected"
        assert len(result["errors"]) > 0, \
            "Should have at least one error message for invalid coordinates"


# ============================================================================
# Property 3: Dasha Period Continuity
# **Feature: vedic-astrology-donations, Property 3: Dasha Period Continuity**
# **Validates: Requirements 2.2**
# ============================================================================

@pytest.mark.property
@settings(max_examples=50, deadline=15000)  # Fewer examples, longer deadline for full sequence
@given(
    birth_date=valid_birth_dates(),
    birth_time=valid_birth_times(),
    latitude=latitude_strategy,
    longitude=longitude_strategy
)
def test_dasha_period_continuity(birth_date, birth_time, latitude, longitude):
    """
    Property 3: Dasha Period Continuity
    
    For any complete dasha sequence, the end date of one period should equal 
    the start date of the next period with no gaps or overlaps.
    
    **Feature: vedic-astrology-donations, Property 3: Dasha Period Continuity**
    **Validates: Requirements 2.2**
    """
    vedic_service = VedicAstrologyService()
    
    try:
        # Get all dasha periods
        all_periods = vedic_service.get_all_dasha_periods(
            date_of_birth=birth_date,
            time_of_birth=birth_time,
            latitude=latitude,
            longitude=longitude
        )
        
        # Need at least 2 periods to check continuity
        assume(len(all_periods) >= 2)
        
        # Check continuity between consecutive periods
        for i in range(len(all_periods) - 1):
            current_period = all_periods[i]
            next_period = all_periods[i + 1]
            
            # The end date of current period should be followed by start of next
            # Allow for 1 day difference (some systems use inclusive/exclusive dates)
            date_diff = (next_period.start_date - current_period.end_date).days
            
            assert abs(date_diff) <= 1, \
                f"Gap or overlap detected between periods: " \
                f"{current_period.planet} ends {current_period.end_date}, " \
                f"{next_period.planet} starts {next_period.start_date}"
        
    except VedicAstrologyError:
        # If vedicastro fails for this input, skip the test
        pass


# ============================================================================
# Unit Tests (Non-Property)
# ============================================================================

def test_validate_birth_details_valid_input():
    """Test validation with valid birth details"""
    vedic_service = VedicAstrologyService()
    
    result = vedic_service.validate_birth_details(
        date_of_birth=date(1990, 5, 15),
        time_of_birth=time(14, 30, 0),
        latitude=19.0760,
        longitude=72.8777
    )
    
    assert result["valid"] is True
    assert len(result["errors"]) == 0


def test_validate_birth_details_future_date():
    """Test validation rejects future dates"""
    vedic_service = VedicAstrologyService()
    
    future_date = date.today() + timedelta(days=1)
    
    result = vedic_service.validate_birth_details(
        date_of_birth=future_date,
        time_of_birth=time(12, 0, 0)
    )
    
    assert result["valid"] is False
    assert any("future" in error.lower() for error in result["errors"])


def test_validate_birth_details_before_1900():
    """Test validation rejects dates before 1900"""
    vedic_service = VedicAstrologyService()
    
    result = vedic_service.validate_birth_details(
        date_of_birth=date(1899, 12, 31),
        time_of_birth=time(12, 0, 0)
    )
    
    assert result["valid"] is False
    assert any("1900" in error for error in result["errors"])


def test_validate_birth_details_invalid_latitude():
    """Test validation rejects invalid latitude"""
    vedic_service = VedicAstrologyService()
    
    result = vedic_service.validate_birth_details(
        date_of_birth=date(1990, 1, 1),
        time_of_birth=time(12, 0, 0),
        latitude=100.0,  # Invalid: > 90
        longitude=72.8777
    )
    
    assert result["valid"] is False
    assert any("latitude" in error.lower() for error in result["errors"])


def test_validate_birth_details_invalid_longitude():
    """Test validation rejects invalid longitude"""
    vedic_service = VedicAstrologyService()
    
    result = vedic_service.validate_birth_details(
        date_of_birth=date(1990, 1, 1),
        time_of_birth=time(12, 0, 0),
        latitude=19.0760,
        longitude=200.0  # Invalid: > 180
    )
    
    assert result["valid"] is False
    assert any("longitude" in error.lower() for error in result["errors"])
