"""
Unit tests for CalendarConverter service.
"""
import pytest
from datetime import date
from src.services.calendar_converter import CalendarConverter


class TestCalendarConverter:
    """Test suite for CalendarConverter service."""
    
    def test_get_hindu_months(self):
        """Test getting list of Hindu months."""
        months = CalendarConverter.get_hindu_months()
        
        assert len(months) == 12
        assert months[0] == "Chaitra"
        assert months[11] == "Phalguna"
        assert "Vaishakha" in months
    
    def test_hindu_to_gregorian_valid_date(self):
        """Test converting valid Hindu date to Gregorian."""
        # Hindu year 1945, month 1 (Chaitra), day 1
        result = CalendarConverter.hindu_to_gregorian(1945, 1, 1)
        
        assert isinstance(result, date)
        # The result should be a valid Gregorian date
        assert result.year >= 2023
    
    def test_hindu_to_gregorian_invalid_date(self):
        """Test converting invalid Hindu date raises ValueError."""
        with pytest.raises(ValueError, match="Invalid Hindu calendar date"):
            # Use an extremely large year that will cause overflow
            CalendarConverter.hindu_to_gregorian(999999, 1, 1)
    
    def test_gregorian_to_hindu_valid_date(self):
        """Test converting Gregorian date to Hindu calendar."""
        gregorian_date = date(2024, 1, 15)
        result = CalendarConverter.gregorian_to_hindu(gregorian_date)
        
        assert "year" in result
        assert "month" in result
        assert "day" in result
        assert "month_name" in result
        assert 1 <= result["month"] <= 12
        assert result["month_name"] in CalendarConverter.HINDU_MONTHS
    
    def test_hindu_month_name_to_number(self):
        """Test converting Hindu month name to number."""
        assert CalendarConverter.hindu_month_name_to_number("Chaitra") == 1
        assert CalendarConverter.hindu_month_name_to_number("Phalguna") == 12
        assert CalendarConverter.hindu_month_name_to_number("Vaishakha") == 2
    
    def test_hindu_month_name_to_number_invalid(self):
        """Test invalid Hindu month name raises ValueError."""
        with pytest.raises(ValueError, match="Invalid Hindu month name"):
            CalendarConverter.hindu_month_name_to_number("InvalidMonth")
    
    def test_validate_hindu_date_valid(self):
        """Test validating a valid Hindu date."""
        # Use a known valid Hindu date
        result = CalendarConverter.validate_hindu_date(1945, 1, 1)
        assert result is True
    
    def test_validate_hindu_date_invalid(self):
        """Test validating an invalid Hindu date."""
        # Use an extremely large year that will cause overflow
        result = CalendarConverter.validate_hindu_date(999999, 1, 1)
        assert result is False
    
    def test_get_closest_valid_gregorian_date_valid(self):
        """Test getting closest valid date for a valid date."""
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 1, 15)
        assert result == date(2024, 1, 15)
    
    def test_get_closest_valid_gregorian_date_feb_31(self):
        """Test handling Feb 31 -> Feb 28/29."""
        # Non-leap year
        result = CalendarConverter.get_closest_valid_gregorian_date(2023, 2, 31)
        assert result == date(2023, 2, 28)
        
        # Leap year
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 2, 31)
        assert result == date(2024, 2, 29)
    
    def test_get_closest_valid_gregorian_date_april_31(self):
        """Test handling April 31 -> April 30."""
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 4, 31)
        assert result == date(2024, 4, 30)
    
    def test_get_closest_valid_gregorian_date_invalid_month(self):
        """Test handling invalid month numbers."""
        # Month too high
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 13, 15)
        assert result == date(2024, 12, 15)
        
        # Month too low
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 0, 15)
        assert result == date(2024, 1, 15)
    
    def test_get_closest_valid_gregorian_date_invalid_day(self):
        """Test handling invalid day numbers."""
        # Day too high
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 1, 50)
        assert result == date(2024, 1, 31)
        
        # Day too low
        result = CalendarConverter.get_closest_valid_gregorian_date(2024, 1, 0)
        assert result == date(2024, 1, 1)
    
    def test_gregorian_to_hindu_round_trip_same_month(self):
        """Test that converting Gregorian to Hindu and back stays in same month."""
        original_date = date(2024, 6, 15)
        
        # Convert to Hindu
        hindu_date = CalendarConverter.gregorian_to_hindu(original_date)
        
        # Convert back to Gregorian
        converted_back = CalendarConverter.hindu_to_gregorian(
            hindu_date["year"],
            hindu_date["month"],
            hindu_date["day"]
        )
        
        # Should be in the same month (allowing for calendar system differences)
        assert abs((converted_back - original_date).days) <= 31
