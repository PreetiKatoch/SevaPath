"""Unit tests for scheduling engine"""
import pytest
from datetime import date, timedelta
from src.services.scheduling_engine import SchedulingEngine
from src.models.donation import (
    RecurringDonation, SchedulingType, RecurringFrequency, 
    CalendarSystem, PaymentMethod, RecurringStatus
)
import uuid


class TestSchedulingEngineSimpleFrequency:
    """Test simple frequency-based scheduling"""
    
    def test_monthly_simple_frequency(self):
        """Test monthly frequency calculation"""
        from_date = date(2024, 1, 15)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 2, 15)
    
    def test_monthly_year_boundary(self):
        """Test monthly frequency across year boundary"""
        from_date = date(2024, 12, 15)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2025, 1, 15)
    
    def test_monthly_month_end_adjustment(self):
        """Test monthly frequency with month-end date adjustment"""
        # Jan 31 -> Feb 29 (2024 is leap year)
        from_date = date(2024, 1, 31)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 2, 29)
    
    def test_quarterly_simple_frequency(self):
        """Test quarterly frequency calculation"""
        from_date = date(2024, 1, 15)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.QUARTERLY, from_date
        )
        assert next_date == date(2024, 4, 15)
    
    def test_quarterly_year_boundary(self):
        """Test quarterly frequency across year boundary"""
        from_date = date(2024, 11, 15)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.QUARTERLY, from_date
        )
        assert next_date == date(2025, 2, 15)
    
    def test_yearly_simple_frequency(self):
        """Test yearly frequency calculation"""
        from_date = date(2024, 6, 15)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.YEARLY, from_date
        )
        assert next_date == date(2025, 6, 15)
    
    def test_yearly_leap_year_feb_29(self):
        """Test yearly frequency with Feb 29 in non-leap year"""
        # Feb 29, 2024 (leap year) -> Feb 28, 2025 (non-leap year)
        from_date = date(2024, 2, 29)
        next_date = SchedulingEngine._calculate_simple_frequency(
            RecurringFrequency.YEARLY, from_date
        )
        assert next_date == date(2025, 2, 28)


class TestSchedulingEngineDayOfMonth:
    """Test day-of-month scheduling"""
    
    def test_single_day_of_month_same_month(self):
        """Test single day of month in same month"""
        from_date = date(2024, 1, 5)
        next_date = SchedulingEngine._find_next_day_of_month(
            15, RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 1, 15)
    
    def test_single_day_of_month_next_month(self):
        """Test single day of month in next month"""
        from_date = date(2024, 1, 20)
        next_date = SchedulingEngine._find_next_day_of_month(
            15, RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 2, 15)
    
    def test_day_of_month_invalid_date(self):
        """Test day of month with invalid date (Feb 31)"""
        # Feb 31 should become Feb 29 (2024 is leap year)
        from_date = date(2024, 1, 15)
        next_date = SchedulingEngine._find_next_day_of_month(
            31, RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 1, 31)
        
        # Next occurrence should be Feb 29
        from_date = date(2024, 1, 31)
        next_date = SchedulingEngine._find_next_day_of_month(
            31, RecurringFrequency.MONTHLY, from_date
        )
        assert next_date == date(2024, 2, 29)
    
    def test_day_of_month_quarterly(self):
        """Test day of month with quarterly frequency"""
        from_date = date(2024, 1, 20)
        next_date = SchedulingEngine._find_next_day_of_month(
            15, RecurringFrequency.QUARTERLY, from_date
        )
        assert next_date == date(2024, 4, 15)
    
    def test_day_of_month_yearly(self):
        """Test day of month with yearly frequency"""
        from_date = date(2024, 6, 20)
        next_date = SchedulingEngine._find_next_day_of_month(
            15, RecurringFrequency.YEARLY, from_date
        )
        assert next_date == date(2025, 6, 15)


class TestSchedulingEngineDayOfWeek:
    """Test day-of-week scheduling"""
    
    def test_find_next_monday(self):
        """Test finding next Monday"""
        # Start on Wednesday (2024-01-03)
        from_date = date(2024, 1, 3)
        next_date = SchedulingEngine._find_next_weekday(1, from_date)  # 1 = Monday
        assert next_date == date(2024, 1, 8)  # Next Monday
    
    def test_find_next_friday(self):
        """Test finding next Friday"""
        # Start on Monday (2024-01-01)
        from_date = date(2024, 1, 1)
        next_date = SchedulingEngine._find_next_weekday(5, from_date)  # 5 = Friday
        assert next_date == date(2024, 1, 5)  # This Friday
    
    def test_find_next_sunday(self):
        """Test finding next Sunday"""
        # Start on Friday (2024-01-05)
        from_date = date(2024, 1, 5)
        next_date = SchedulingEngine._find_next_weekday(7, from_date)  # 7 = Sunday
        assert next_date == date(2024, 1, 7)  # This Sunday
    
    def test_same_weekday_moves_to_next_week(self):
        """Test that same weekday moves to next week"""
        # Start on Monday (2024-01-01)
        from_date = date(2024, 1, 1)
        next_date = SchedulingEngine._find_next_weekday(1, from_date)  # 1 = Monday
        assert next_date == date(2024, 1, 8)  # Next Monday, not today


class TestSchedulingEngineSpecificDates:
    """Test specific dates scheduling"""
    
    def test_specific_date_same_year(self):
        """Test specific date in same year"""
        from_date = date(2024, 1, 15)
        next_date = SchedulingEngine._find_next_specific_date(6, 15, from_date)
        assert next_date == date(2024, 6, 15)
    
    def test_specific_date_next_year(self):
        """Test specific date in next year"""
        from_date = date(2024, 8, 15)
        next_date = SchedulingEngine._find_next_specific_date(6, 15, from_date)
        assert next_date == date(2025, 6, 15)
    
    def test_specific_date_feb_29_leap_year(self):
        """Test Feb 29 in leap year"""
        from_date = date(2024, 1, 15)
        next_date = SchedulingEngine._find_next_specific_date(2, 29, from_date)
        assert next_date == date(2024, 2, 29)
    
    def test_specific_date_feb_29_non_leap_year(self):
        """Test Feb 29 in non-leap year becomes Feb 28"""
        from_date = date(2025, 1, 15)
        next_date = SchedulingEngine._find_next_specific_date(2, 29, from_date)
        assert next_date == date(2025, 2, 28)


class TestSchedulingEngineEdgeCases:
    """Test edge case handling"""
    
    def test_handle_invalid_date_feb_31(self):
        """Test handling Feb 31 -> Feb 28/29"""
        # 2024 is leap year
        result = SchedulingEngine.handle_invalid_date(2024, 2, 31)
        assert result == date(2024, 2, 29)
        
        # 2025 is not leap year
        result = SchedulingEngine.handle_invalid_date(2025, 2, 31)
        assert result == date(2025, 2, 28)
    
    def test_handle_invalid_date_april_31(self):
        """Test handling April 31 -> April 30"""
        result = SchedulingEngine.handle_invalid_date(2024, 4, 31)
        assert result == date(2024, 4, 30)
    
    def test_handle_valid_date(self):
        """Test handling valid date remains unchanged"""
        result = SchedulingEngine.handle_invalid_date(2024, 1, 15)
        assert result == date(2024, 1, 15)


class TestSchedulingEngineMultipleDates:
    """Test multiple dates support"""
    
    def test_multiple_days_of_month(self):
        """Test multiple days of month in a period"""
        scheduling_config = {"days_of_month": [1, 15]}
        from_date = date(2024, 1, 1)
        until_date = date(2024, 3, 31)
        
        dates = SchedulingEngine.calculate_all_next_dates(
            scheduling_config,
            SchedulingType.DAY_OF_MONTH,
            RecurringFrequency.MONTHLY,
            from_date,
            until_date
        )
        
        expected = [
            date(2024, 1, 15),
            date(2024, 2, 1),
            date(2024, 2, 15),
            date(2024, 3, 1),
            date(2024, 3, 15)
        ]
        assert dates == expected
    
    def test_multiple_specific_dates_in_year(self):
        """Test multiple specific dates in a year"""
        scheduling_config = {
            "specific_dates": [
                {"month": 1, "day": 1},
                {"month": 6, "day": 15},
                {"month": 12, "day": 25}
            ]
        }
        from_date = date(2024, 1, 1)
        until_date = date(2024, 12, 31)
        
        dates = SchedulingEngine.calculate_all_next_dates(
            scheduling_config,
            SchedulingType.SPECIFIC_DATES,
            RecurringFrequency.YEARLY,
            from_date,
            until_date
        )
        
        expected = [
            date(2024, 6, 15),
            date(2024, 12, 25)
        ]
        assert dates == expected
    
    def test_dates_sorted_chronologically(self):
        """Test that multiple dates are sorted chronologically"""
        scheduling_config = {
            "specific_dates": [
                {"month": 12, "day": 25},
                {"month": 1, "day": 1},
                {"month": 6, "day": 15}
            ]
        }
        from_date = date(2024, 1, 1)
        until_date = date(2024, 12, 31)
        
        dates = SchedulingEngine.calculate_all_next_dates(
            scheduling_config,
            SchedulingType.SPECIFIC_DATES,
            RecurringFrequency.YEARLY,
            from_date,
            until_date
        )
        
        # Should be sorted
        assert dates == sorted(dates)


class TestSchedulingEngineIntegration:
    """Integration tests with RecurringDonation model"""
    
    def test_calculate_next_date_simple(self):
        """Test calculate_next_date with simple scheduling"""
        recurring = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=str(uuid.uuid4()),
            ngo_id=str(uuid.uuid4()),
            amount=100.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            next_payment_date=date(2024, 1, 15),
            scheduling_type=SchedulingType.SIMPLE,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={},
            status=RecurringStatus.ACTIVE,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        next_date = SchedulingEngine.calculate_next_date(recurring, date(2024, 1, 15))
        assert next_date == date(2024, 2, 15)
    
    def test_calculate_next_date_day_of_month(self):
        """Test calculate_next_date with day of month scheduling"""
        recurring = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=str(uuid.uuid4()),
            ngo_id=str(uuid.uuid4()),
            amount=100.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            next_payment_date=date(2024, 1, 15),
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [25]},
            status=RecurringStatus.ACTIVE,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        next_date = SchedulingEngine.calculate_next_date(recurring, date(2024, 1, 15))
        assert next_date == date(2024, 1, 25)
    
    def test_calculate_next_date_day_of_week(self):
        """Test calculate_next_date with day of week scheduling"""
        recurring = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=str(uuid.uuid4()),
            ngo_id=str(uuid.uuid4()),
            amount=100.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            next_payment_date=date(2024, 1, 1),
            scheduling_type=SchedulingType.DAY_OF_WEEK,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_week": [5]},  # Friday
            status=RecurringStatus.ACTIVE,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # 2024-01-01 is Monday, next Friday is 2024-01-05
        next_date = SchedulingEngine.calculate_next_date(recurring, date(2024, 1, 1))
        assert next_date == date(2024, 1, 5)
    
    def test_calculate_next_date_specific_dates(self):
        """Test calculate_next_date with specific dates scheduling"""
        recurring = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=str(uuid.uuid4()),
            ngo_id=str(uuid.uuid4()),
            amount=100.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            next_payment_date=date(2024, 1, 1),
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={
                "specific_dates": [{"month": 6, "day": 15}]
            },
            status=RecurringStatus.ACTIVE,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        next_date = SchedulingEngine.calculate_next_date(recurring, date(2024, 1, 15))
        assert next_date == date(2024, 6, 15)
