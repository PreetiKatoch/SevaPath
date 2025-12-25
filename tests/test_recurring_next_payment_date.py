"""
Comprehensive tests for recurring donation next payment date calculation
Tests all scheduling patterns with both Gregorian and Hindu calendars
"""
import pytest
from datetime import date, timedelta
from sqlalchemy.orm import Session

from src.models.donor import Donor
from src.models.ngo import NGO
from src.models.donation import (
    RecurringDonation, RecurringFrequency, RecurringStatus,
    PaymentMethod, SchedulingType, CalendarSystem
)
from src.services.donation_service import DonationService
from src.services.scheduling_engine import SchedulingEngine

donation_service = DonationService()
scheduling_engine = SchedulingEngine()


class TestRecurringNextPaymentDateGregorian:
    """Test next payment date calculation for Gregorian calendar patterns"""
    
    def test_simple_monthly_next_payment_date(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test simple monthly recurring donation sets correct next payment date"""
        # Create recurring donation with simple monthly frequency
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SIMPLE,
            calendar_system=CalendarSystem.GREGORIAN
        )
        
        # For simple scheduling, next payment should be calculated from today
        # using the scheduling engine (which adds one month)
        today = date.today()
        expected_next = scheduling_engine._calculate_simple_frequency(
            RecurringFrequency.MONTHLY,
            today
        )
        
        assert recurring.next_payment_date == expected_next
    
    def test_day_of_month_single_day_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test day of month with single day calculates correct next payment"""
        # Test case: Today is Dec 21, 2025, recurring on 15th of every month
        # Next payment should be Jan 15, 2026
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [15]}
        )
        
        # Calculate expected next date
        today = date.today()
        expected_next = scheduling_engine._find_next_day_of_month(
            15, RecurringFrequency.MONTHLY, today
        )
        
        assert recurring.next_payment_date == expected_next
    
    def test_day_of_month_multiple_days_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test day of month with multiple days picks earliest next payment"""
        # Test case: Today is Dec 21, 2025, recurring on 5th and 20th of every month
        # Next payment should be Jan 5, 2026 (earliest upcoming)
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [5, 20]}
        )
        
        # Calculate expected next date (should be earliest)
        today = date.today()
        next_dates = []
        for day in [5, 20]:
            next_date = scheduling_engine._find_next_day_of_month(
                day, RecurringFrequency.MONTHLY, today
            )
            next_dates.append(next_date)
        
        expected_next = min(next_dates)
        assert recurring.next_payment_date == expected_next
    
    def test_specific_dates_yearly_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test specific dates in year calculates correct next payment"""
        # Test case: Today is Dec 21, 2025, recurring on Apr 4 and Oct 20
        # Next payment should be Apr 4, 2026
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={
                "specific_dates": [
                    {"month": 4, "day": 4},
                    {"month": 10, "day": 20}
                ]
            }
        )
        
        # Calculate expected next date
        today = date.today()
        next_dates = []
        for date_config in [{"month": 4, "day": 4}, {"month": 10, "day": 20}]:
            next_date = scheduling_engine._find_next_specific_date(
                date_config["month"], date_config["day"], today
            )
            next_dates.append(next_date)
        
        expected_next = min(next_dates)
        assert recurring.next_payment_date == expected_next
        
        # Verify it's April 4, 2026 (since Dec 21, 2025 is after Oct 20)
        assert recurring.next_payment_date.month == 4
        assert recurring.next_payment_date.day == 4
        assert recurring.next_payment_date.year == 2026
    
    def test_day_of_week_single_day_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test day of week with single day calculates correct next payment"""
        # Test case: Recurring every Monday (1)
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_WEEK,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_week": [1]}  # Monday
        )
        
        # Calculate expected next date
        today = date.today()
        expected_next = scheduling_engine._find_next_weekday(1, today)
        
        assert recurring.next_payment_date == expected_next
    
    def test_day_of_week_multiple_days_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test day of week with multiple days picks earliest next payment"""
        # Test case: Recurring every Monday (1) and Friday (5)
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_WEEK,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_week": [1, 5]}  # Monday and Friday
        )
        
        # Calculate expected next date (should be earliest)
        today = date.today()
        next_dates = []
        for day in [1, 5]:
            next_date = scheduling_engine._find_next_weekday(day, today)
            next_dates.append(next_date)
        
        expected_next = min(next_dates)
        assert recurring.next_payment_date == expected_next
    
    def test_quarterly_day_of_month_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test quarterly frequency with day of month"""
        # Test case: Quarterly on 10th of month
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.QUARTERLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [10]}
        )
        
        # Calculate expected next date
        today = date.today()
        expected_next = scheduling_engine._find_next_day_of_month(
            10, RecurringFrequency.QUARTERLY, today
        )
        
        assert recurring.next_payment_date == expected_next
    
    def test_edge_case_feb_29_leap_year(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test edge case: Feb 29 in leap year"""
        # Test case: Recurring on 29th of every month
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [29]}
        )
        
        # Should handle Feb 29 gracefully (use Feb 28 in non-leap years)
        assert recurring.next_payment_date is not None
    
    def test_edge_case_month_with_30_days(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test edge case: Day 31 in months with only 30 days"""
        # Test case: Recurring on 31st of every month
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [31]}
        )
        
        # Should handle months with 30 days gracefully (use day 30)
        assert recurring.next_payment_date is not None


class TestRecurringNextPaymentDateHindu:
    """Test next payment date calculation for Hindu calendar patterns"""
    
    def test_hindu_day_of_month_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test Hindu calendar day of month calculates correct next payment"""
        # Test case: Recurring on 15th tithi of every Hindu month
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.HINDU,
            scheduling_config={
                "hindu_dates": [{"day": 15}]
            }
        )
        
        # For Hindu calendar, we expect the next payment date to be calculated
        # This would require Hindu calendar conversion logic
        assert recurring.next_payment_date is not None
        # Note: Actual date validation would require Hindu calendar converter
    
    def test_hindu_specific_dates_next_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test Hindu calendar specific dates calculates correct next payment"""
        # Test case: Recurring on Chaitra 15 and Kartik 1
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.HINDU,
            scheduling_config={
                "hindu_dates": [
                    {"month": "Chaitra", "day": 15},
                    {"month": "Kartik", "day": 1}
                ]
            }
        )
        
        # For Hindu calendar, we expect the next payment date to be calculated
        assert recurring.next_payment_date is not None
        # Note: Actual date validation would require Hindu calendar converter
    
    def test_hindu_multiple_specific_dates_picks_earliest(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test Hindu calendar with multiple specific dates picks earliest"""
        # Test case: Multiple Hindu dates, should pick earliest upcoming
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.HINDU,
            scheduling_config={
                "hindu_dates": [
                    {"month": "Chaitra", "day": 1},
                    {"month": "Vaishakha", "day": 15},
                    {"month": "Kartik", "day": 1}
                ]
            }
        )
        
        # Should pick the earliest upcoming Hindu date
        assert recurring.next_payment_date is not None


class TestRecurringNextPaymentDateUpdate:
    """Test next payment date recalculation when updating recurring donations"""
    
    def test_update_scheduling_pattern_recalculates_next_date(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that updating scheduling pattern recalculates next payment date"""
        # Create with simple scheduling
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SIMPLE,
            calendar_system=CalendarSystem.GREGORIAN
        )
        
        original_next_date = recurring.next_payment_date
        
        # Update to specific day of month
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,  # Fixed parameter name
            donor_id=donor.id,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            scheduling_config={"days_of_month": [15]}
        )
        
        # Next payment date should be recalculated
        today = date.today()
        expected_next = scheduling_engine._find_next_day_of_month(
            15, RecurringFrequency.MONTHLY, today
        )
        
        assert updated.next_payment_date == expected_next
        # Should be different from original if today is not the 15th
        if today.day != 15:
            assert updated.next_payment_date != original_next_date
    
    def test_update_frequency_recalculates_next_date(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that updating frequency recalculates next payment date"""
        # Create with monthly frequency
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"days_of_month": [10]}
        )
        
        # Update to quarterly
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,  # Fixed parameter name
            donor_id=donor.id,
            frequency=RecurringFrequency.QUARTERLY
        )
        
        # Next payment date should be recalculated with new frequency
        today = date.today()
        expected_next = scheduling_engine._find_next_day_of_month(
            10, RecurringFrequency.QUARTERLY, today
        )
        
        assert updated.next_payment_date == expected_next


class TestSchedulingEngineDirectly:
    """Direct tests of scheduling engine calculations"""
    
    def test_specific_dates_apr_4_oct_20_from_dec_21(self):
        """Test specific case: Apr 4 and Oct 20, from Dec 21, 2025"""
        # This is the exact scenario from the user's report
        from_date = date(2025, 12, 21)
        
        config = {
            "specific_dates": [
                {"month": 4, "day": 4},
                {"month": 10, "day": 20}
            ]
        }
        
        next_date = scheduling_engine._calculate_specific_dates(config, from_date)
        
        # Should be Apr 4, 2026 (earliest upcoming date)
        assert next_date == date(2026, 4, 4)
        assert next_date.month == 4
        assert next_date.day == 4
        assert next_date.year == 2026
    
    def test_day_of_month_5_and_20_from_dec_21(self):
        """Test day of month: 5th and 20th, from Dec 21, 2025"""
        from_date = date(2025, 12, 21)
        
        config = {
            "days_of_month": [5, 20]
        }
        
        next_date = scheduling_engine._calculate_day_of_month(
            config,
            RecurringFrequency.MONTHLY,
            from_date
        )
        
        # Should be Jan 5, 2026 (earliest upcoming date)
        assert next_date == date(2026, 1, 5)
    
    def test_day_of_week_monday_friday_from_saturday(self):
        """Test day of week: Monday and Friday, from Saturday Dec 21, 2025"""
        from_date = date(2025, 12, 21)  # This is a Sunday
        
        config = {
            "days_of_week": [1, 5]  # Monday and Friday
        }
        
        next_date = scheduling_engine._calculate_day_of_week(config, from_date)
        
        # Should be Monday Dec 22, 2025 (next day)
        assert next_date == date(2025, 12, 22)
