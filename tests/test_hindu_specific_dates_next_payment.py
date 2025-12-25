"""Test Hindu calendar specific dates next payment date calculation"""
import pytest
from datetime import date
from unittest.mock import Mock

from src.models.donation import (
    RecurringFrequency, SchedulingType, CalendarSystem
)
from src.services.scheduling_engine import scheduling_engine


class TestHinduSpecificDatesNextPayment:
    """Test next payment date calculation for Hindu calendar specific dates"""
    
    def test_hindu_specific_date_next_payment(self):
        """Test that Hindu calendar specific dates calculate correct next payment date"""
        # Create a mock recurring donation with Hindu calendar specific dates
        recurring = Mock()
        recurring.frequency = RecurringFrequency.YEARLY
        recurring.scheduling_type = SchedulingType.SPECIFIC_DATES
        recurring.calendar_system = CalendarSystem.HINDU
        recurring.scheduling_config = {
            "hindu_dates": [
                {"month": 1, "day": 15}  # Chaitra 15
            ]
        }
        
        # Calculate next payment date from today
        from_date = date.today()
        next_date = scheduling_engine.calculate_next_date(recurring, from_date)
        
        # Verify next date is in the future
        assert next_date > from_date, f"Next payment date {next_date} should be after {from_date}"
        
        # Verify it's not today
        assert next_date != from_date, f"Next payment date should not be today"
        
        print(f"From date: {from_date}")
        print(f"Next payment date: {next_date}")
    
    def test_hindu_multiple_specific_dates_next_payment(self):
        """Test multiple Hindu calendar specific dates"""
        recurring = Mock()
        recurring.frequency = RecurringFrequency.YEARLY
        recurring.scheduling_type = SchedulingType.SPECIFIC_DATES
        recurring.calendar_system = CalendarSystem.HINDU
        recurring.scheduling_config = {
            "hindu_dates": [
                {"month": 1, "day": 15},  # Chaitra 15
                {"month": 7, "day": 1}    # Ashwin 1
            ]
        }
        
        from_date = date.today()
        next_date = scheduling_engine.calculate_next_date(recurring, from_date)
        
        # Verify next date is in the future
        assert next_date > from_date
        
        print(f"From date: {from_date}")
        print(f"Next payment date (earliest of multiple): {next_date}")
    
    def test_hindu_specific_date_vs_gregorian(self):
        """Compare Hindu and Gregorian specific dates behavior"""
        # Hindu calendar version
        hindu_recurring = Mock()
        hindu_recurring.frequency = RecurringFrequency.YEARLY
        hindu_recurring.scheduling_type = SchedulingType.SPECIFIC_DATES
        hindu_recurring.calendar_system = CalendarSystem.HINDU
        hindu_recurring.scheduling_config = {
            "hindu_dates": [
                {"month": 1, "day": 1}  # Chaitra 1
            ]
        }
        
        # Gregorian calendar version
        gregorian_recurring = Mock()
        gregorian_recurring.frequency = RecurringFrequency.YEARLY
        gregorian_recurring.scheduling_type = SchedulingType.SPECIFIC_DATES
        gregorian_recurring.calendar_system = CalendarSystem.GREGORIAN
        gregorian_recurring.scheduling_config = {
            "specific_dates": [
                {"month": 3, "day": 22}  # March 22 (approximate Chaitra 1)
            ]
        }
        
        from_date = date.today()
        hindu_next = scheduling_engine.calculate_next_date(hindu_recurring, from_date)
        gregorian_next = scheduling_engine.calculate_next_date(gregorian_recurring, from_date)
        
        # Both should be in the future
        assert hindu_next > from_date
        assert gregorian_next > from_date
        
        print(f"Hindu calendar next date: {hindu_next}")
        print(f"Gregorian calendar next date: {gregorian_next}")
