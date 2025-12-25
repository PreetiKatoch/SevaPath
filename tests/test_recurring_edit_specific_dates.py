"""Integration tests for editing recurring donations with specific dates"""
import pytest
from datetime import date

from src.models.donation import (
    RecurringFrequency, SchedulingType, CalendarSystem,
    PaymentMethod, RecurringStatus
)
from src.services.donation_service import donation_service


class TestRecurringEditSpecificDates:
    """Test editing recurring donations with specific dates scheduling"""
    
    def test_update_to_gregorian_specific_dates(self, db_session, donor, ngo):
        """Test updating recurring donation to use Gregorian specific dates"""
        # Create a simple recurring donation
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SIMPLE
        )
        
        assert recurring.scheduling_type == SchedulingType.SIMPLE
        
        # Update to specific dates
        specific_dates = [
            {"month": 3, "day": 15},  # March 15
            {"month": 9, "day": 20}   # September 20
        ]
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"specific_dates": specific_dates}
        )
        
        assert updated.scheduling_type == SchedulingType.SPECIFIC_DATES
        assert updated.calendar_system == CalendarSystem.GREGORIAN
        assert updated.scheduling_config["specific_dates"] == specific_dates
        assert len(updated.scheduling_config["specific_dates"]) == 2
    
    def test_update_to_hindu_specific_dates(self, db_session, donor, ngo):
        """Test updating recurring donation to use Hindu calendar specific dates"""
        # Create a simple recurring donation
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=2000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SIMPLE
        )
        
        # Update to Hindu calendar specific dates
        hindu_dates = [
            {"month": 1, "day": 15},  # Chaitra 15
            {"month": 7, "day": 1}    # Ashwin 1
        ]
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.HINDU,
            scheduling_config={"hindu_dates": hindu_dates}
        )
        
        assert updated.scheduling_type == SchedulingType.SPECIFIC_DATES
        assert updated.calendar_system == CalendarSystem.HINDU
        assert updated.scheduling_config["hindu_dates"] == hindu_dates
        assert len(updated.scheduling_config["hindu_dates"]) == 2
    
    def test_update_specific_dates_validation(self, db_session, donor, ngo):
        """Test that updating with invalid specific dates is handled"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1500.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Update with empty specific dates - currently allowed but will result in simple scheduling
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"specific_dates": []}
        )
        
        # Verify the update was applied
        assert updated.scheduling_type == SchedulingType.SPECIFIC_DATES
        assert updated.scheduling_config == {"specific_dates": []}
    
    def test_switch_from_gregorian_to_hindu_specific_dates(self, db_session, donor, ngo):
        """Test switching from Gregorian to Hindu calendar for specific dates"""
        # Create with Gregorian specific dates
        gregorian_dates = [
            {"month": 1, "day": 1},
            {"month": 12, "day": 25}
        ]
        
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=3000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            calendar_system=CalendarSystem.GREGORIAN,
            scheduling_config={"specific_dates": gregorian_dates}
        )
        
        assert recurring.calendar_system == CalendarSystem.GREGORIAN
        
        # Switch to Hindu calendar
        hindu_dates = [
            {"month": 1, "day": 1},   # Chaitra 1
            {"month": 10, "day": 15}  # Kartik 15
        ]
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            calendar_system=CalendarSystem.HINDU,
            scheduling_config={"hindu_dates": hindu_dates}
        )
        
        assert updated.calendar_system == CalendarSystem.HINDU
        assert updated.scheduling_config["hindu_dates"] == hindu_dates
        # Old Gregorian dates should be replaced
        assert "specific_dates" not in updated.scheduling_config
    
    def test_modify_existing_specific_dates(self, db_session, donor, ngo):
        """Test modifying existing specific dates"""
        # Create with initial specific dates
        initial_dates = [
            {"month": 6, "day": 15}
        ]
        
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1200.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            scheduling_config={"specific_dates": initial_dates}
        )
        
        assert len(recurring.scheduling_config["specific_dates"]) == 1
        
        # Update to add more dates
        updated_dates = [
            {"month": 6, "day": 15},
            {"month": 11, "day": 10},
            {"month": 12, "day": 31}
        ]
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            scheduling_config={"specific_dates": updated_dates}
        )
        
        assert len(updated.scheduling_config["specific_dates"]) == 3
        assert updated.scheduling_config["specific_dates"] == updated_dates
