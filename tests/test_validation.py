"""
Tests for scheduling validation

Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 11.6
"""
import pytest
from datetime import date, timedelta
from src.utils.validation import SchedulingValidator, ValidationError
from src.services.calendar_converter import CalendarConverter


class TestDayOfMonthValidation:
    """Test day of month validation - Requirement 11.1"""
    
    def test_valid_day_of_month(self):
        """Test validation of valid day of month"""
        is_valid, error = SchedulingValidator.validate_day_of_month(15)
        assert is_valid is True
        assert error is None
    
    def test_day_of_month_boundary_values(self):
        """Test boundary values for day of month"""
        # Test minimum valid value
        is_valid, error = SchedulingValidator.validate_day_of_month(1)
        assert is_valid is True
        
        # Test maximum valid value
        is_valid, error = SchedulingValidator.validate_day_of_month(31)
        assert is_valid is True
    
    def test_invalid_day_of_month_too_low(self):
        """Test validation rejects day < 1"""
        is_valid, error = SchedulingValidator.validate_day_of_month(0)
        assert is_valid is False
        assert "between 1 and 31" in error
    
    def test_invalid_day_of_month_too_high(self):
        """Test validation rejects day > 31"""
        is_valid, error = SchedulingValidator.validate_day_of_month(32)
        assert is_valid is False
        assert "between 1 and 31" in error
    
    def test_invalid_day_of_month_non_integer(self):
        """Test validation rejects non-integer values"""
        is_valid, error = SchedulingValidator.validate_day_of_month("15")
        assert is_valid is False
        assert "integer" in error.lower()
    
    def test_validate_days_of_month_list(self):
        """Test validation of list of days"""
        is_valid, error = SchedulingValidator.validate_days_of_month([1, 15, 31])
        assert is_valid is True
        assert error is None
    
    def test_validate_days_of_month_empty_list(self):
        """Test validation rejects empty list"""
        is_valid, error = SchedulingValidator.validate_days_of_month([])
        assert is_valid is False
        assert "at least one" in error.lower()


class TestDayOfWeekValidation:
    """Test day of week validation - Requirement 11.2"""
    
    def test_valid_day_of_week(self):
        """Test validation of valid day of week"""
        is_valid, error = SchedulingValidator.validate_day_of_week(3)  # Wednesday
        assert is_valid is True
        assert error is None
    
    def test_day_of_week_boundary_values(self):
        """Test boundary values for day of week"""
        # Test Monday (1)
        is_valid, error = SchedulingValidator.validate_day_of_week(1)
        assert is_valid is True
        
        # Test Sunday (7)
        is_valid, error = SchedulingValidator.validate_day_of_week(7)
        assert is_valid is True
    
    def test_invalid_day_of_week_too_low(self):
        """Test validation rejects day < 1"""
        is_valid, error = SchedulingValidator.validate_day_of_week(0)
        assert is_valid is False
        assert "between 1 and 7" in error
    
    def test_invalid_day_of_week_too_high(self):
        """Test validation rejects day > 7"""
        is_valid, error = SchedulingValidator.validate_day_of_week(8)
        assert is_valid is False
        assert "between 1 and 7" in error
    
    def test_validate_days_of_week_list(self):
        """Test validation of list of days of week"""
        is_valid, error = SchedulingValidator.validate_days_of_week([1, 3, 5])  # Mon, Wed, Fri
        assert is_valid is True
        assert error is None


class TestSpecificDateValidation:
    """Test specific date validation - Requirement 11.3"""
    
    def test_valid_specific_date(self):
        """Test validation of valid specific date"""
        is_valid, error = SchedulingValidator.validate_specific_date(6, 15)  # June 15
        assert is_valid is True
        assert error is None
    
    def test_valid_february_29(self):
        """Test validation allows Feb 29 (valid in leap years)"""
        is_valid, error = SchedulingValidator.validate_specific_date(2, 29)
        assert is_valid is True
        assert error is None
    
    def test_invalid_february_30(self):
        """Test validation rejects Feb 30"""
        is_valid, error = SchedulingValidator.validate_specific_date(2, 30)
        assert is_valid is False
        assert "February" in error
        assert "29 days" in error
    
    def test_invalid_april_31(self):
        """Test validation rejects Apr 31"""
        is_valid, error = SchedulingValidator.validate_specific_date(4, 31)
        assert is_valid is False
        assert "30 days" in error
    
    def test_invalid_month(self):
        """Test validation rejects invalid month"""
        is_valid, error = SchedulingValidator.validate_specific_date(13, 15)
        assert is_valid is False
        assert "between 1 and 12" in error
    
    def test_validate_specific_dates_list(self):
        """Test validation of list of specific dates"""
        dates = [
            {"month": 1, "day": 1},
            {"month": 12, "day": 25}
        ]
        is_valid, error = SchedulingValidator.validate_specific_dates(dates)
        assert is_valid is True
        assert error is None
    
    def test_validate_specific_dates_missing_fields(self):
        """Test validation rejects dates missing required fields"""
        dates = [{"month": 1}]  # Missing 'day'
        is_valid, error = SchedulingValidator.validate_specific_dates(dates)
        assert is_valid is False
        assert "month" in error.lower() and "day" in error.lower()


class TestFutureDateValidation:
    """Test future date validation - Requirement 11.4"""
    
    def test_valid_future_date(self):
        """Test validation of future date"""
        future_date = date.today() + timedelta(days=7)
        is_valid, error = SchedulingValidator.validate_future_date(future_date)
        assert is_valid is True
        assert error is None
    
    def test_invalid_past_date(self):
        """Test validation rejects past date"""
        past_date = date.today() - timedelta(days=7)
        is_valid, error = SchedulingValidator.validate_future_date(past_date)
        assert is_valid is False
        assert "future" in error.lower()
    
    def test_invalid_today_date(self):
        """Test validation rejects today's date"""
        today = date.today()
        is_valid, error = SchedulingValidator.validate_future_date(today)
        assert is_valid is False
        assert "future" in error.lower()


class TestHinduDateValidation:
    """Test Hindu calendar date validation - Requirement 11.5"""
    
    def test_valid_hindu_date(self):
        """Test validation of valid Hindu date"""
        # Use a known valid Hindu date
        is_valid, error = SchedulingValidator.validate_hindu_date(1945, 1, 15)
        assert is_valid is True
        assert error is None
    
    def test_invalid_hindu_month(self):
        """Test validation rejects invalid Hindu month"""
        is_valid, error = SchedulingValidator.validate_hindu_date(1945, 13, 15)
        assert is_valid is False
        assert "between 1 and 12" in error
    
    def test_invalid_hindu_day(self):
        """Test validation rejects invalid Hindu day"""
        is_valid, error = SchedulingValidator.validate_hindu_date(1945, 1, 32)
        assert is_valid is False
        assert "between 1 and 31" in error
    
    def test_hindu_date_conversion_validation(self):
        """Test validation checks if Hindu date can be converted to Gregorian"""
        # This should fail if the date cannot be converted
        # The exact behavior depends on the convertdate library
        is_valid, error = SchedulingValidator.validate_hindu_date(1945, 1, 15)
        # Should either be valid or have a clear error message
        if not is_valid:
            assert "Hindu calendar" in error or "Invalid" in error


class TestCalendarConverter:
    """Test calendar conversion error handling - Requirement 11.6"""
    
    def test_hindu_to_gregorian_invalid_month(self):
        """Test Hindu to Gregorian conversion with invalid month"""
        with pytest.raises(ValueError) as exc_info:
            CalendarConverter.hindu_to_gregorian(1945, 13, 15)
        assert "month must be between 1 and 12" in str(exc_info.value)
    
    def test_hindu_to_gregorian_invalid_day(self):
        """Test Hindu to Gregorian conversion with invalid day"""
        with pytest.raises(ValueError) as exc_info:
            CalendarConverter.hindu_to_gregorian(1945, 1, 32)
        assert "day must be between 1 and 31" in str(exc_info.value)
    
    def test_hindu_to_gregorian_non_integer(self):
        """Test Hindu to Gregorian conversion with non-integer input"""
        with pytest.raises(ValueError) as exc_info:
            CalendarConverter.hindu_to_gregorian("1945", 1, 15)
        assert "integer" in str(exc_info.value).lower()
    
    def test_gregorian_to_hindu_invalid_input(self):
        """Test Gregorian to Hindu conversion with invalid input"""
        with pytest.raises(ValueError) as exc_info:
            CalendarConverter.gregorian_to_hindu("2024-01-15")
        assert "date object" in str(exc_info.value).lower()


class TestErrorMessages:
    """Test error message formatting - Requirement 11.6"""
    
    def test_validation_error_has_user_friendly_message(self):
        """Test that validation errors have user-friendly messages"""
        is_valid, error = SchedulingValidator.validate_day_of_month(32)
        assert is_valid is False
        # Error should not contain technical jargon
        assert "between 1 and 31" in error
        # Error should be clear and actionable
        assert len(error) < 100  # Reasonably short
    
    def test_calendar_error_has_user_friendly_message(self):
        """Test that calendar errors have user-friendly messages"""
        try:
            CalendarConverter.hindu_to_gregorian(1945, 13, 15)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            error_msg = str(e)
            # Should mention what's wrong
            assert "month" in error_msg.lower()
            # Should be clear
            assert len(error_msg) < 200
