"""Tests for scheduled donation functionality"""
import pytest
from datetime import date, timedelta
from fastapi import HTTPException

from src.models.donation import (
    ScheduledDonationStatus, PaymentMethod, CalendarSystem,
    RecurringFrequency, SchedulingType, RecurringStatus
)
from src.services.donation_service import donation_service


class TestScheduledDonations:
    """Test scheduled donation creation and management"""
    
    def test_create_scheduled_donation(self, db_session, donor, ngo):
        """Test creating a scheduled donation"""
        future_date = date.today() + timedelta(days=7)
        
        scheduled = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            scheduled_date=future_date,
            calendar_system=CalendarSystem.GREGORIAN
        )
        
        assert scheduled.id is not None
        assert scheduled.donor_id == donor.id
        assert scheduled.ngo_id == ngo.id
        assert scheduled.amount == 500.0
        assert scheduled.scheduled_date == future_date
        assert scheduled.status == ScheduledDonationStatus.SCHEDULED
        assert scheduled.calendar_system == CalendarSystem.GREGORIAN
    
    def test_create_scheduled_donation_past_date(self, db_session, donor, ngo):
        """Test that creating a scheduled donation with past date fails"""
        past_date = date.today() - timedelta(days=1)
        
        with pytest.raises(HTTPException) as exc_info:
            donation_service.create_scheduled_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=500.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA,
                scheduled_date=past_date
            )
        
        assert exc_info.value.status_code == 400
        assert "future" in exc_info.value.detail.lower()
    
    def test_get_scheduled_donations(self, db_session, donor, ngo):
        """Test retrieving scheduled donations for a donor"""
        future_date1 = date.today() + timedelta(days=7)
        future_date2 = date.today() + timedelta(days=14)
        
        # Create two scheduled donations
        scheduled1 = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            scheduled_date=future_date1
        )
        
        scheduled2 = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.GOOGLE_PAY,
            scheduled_date=future_date2
        )
        
        # Retrieve all scheduled donations
        scheduled_donations = donation_service.get_scheduled_donations(
            db=db_session,
            donor_id=donor.id
        )
        
        assert len(scheduled_donations) >= 2
        scheduled_ids = [s.id for s in scheduled_donations]
        assert scheduled1.id in scheduled_ids
        assert scheduled2.id in scheduled_ids
    
    def test_cancel_scheduled_donation(self, db_session, donor, ngo):
        """Test cancelling a scheduled donation"""
        future_date = date.today() + timedelta(days=7)
        
        scheduled = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            scheduled_date=future_date
        )
        
        # Cancel the scheduled donation
        cancelled = donation_service.cancel_scheduled_donation(
            db=db_session,
            scheduled_donation_id=scheduled.id,
            donor_id=donor.id
        )
        
        assert cancelled.status == ScheduledDonationStatus.CANCELLED
    
    def test_cancel_scheduled_donation_unauthorized(self, db_session, donor, ngo):
        """Test that cancelling another donor's scheduled donation fails"""
        future_date = date.today() + timedelta(days=7)
        
        scheduled = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            scheduled_date=future_date
        )
        
        # Try to cancel with different donor ID
        with pytest.raises(HTTPException) as exc_info:
            donation_service.cancel_scheduled_donation(
                db=db_session,
                scheduled_donation_id=scheduled.id,
                donor_id="different-donor-id"
            )
        
        assert exc_info.value.status_code == 403


class TestRecurringDonationCustomSchedules:
    """Integration tests for recurring donations with custom scheduling patterns"""
    
    def test_create_recurring_donation_day_of_month(self, db_session, donor, ngo):
        """Test creating recurring donation with specific day of month"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            scheduling_config={"days_of_month": [15]}
        )
        
        assert recurring.scheduling_type == SchedulingType.DAY_OF_MONTH
        assert recurring.scheduling_config == {"days_of_month": [15]}
        # Verify next payment date is set (actual day depends on scheduling engine integration)
        assert recurring.next_payment_date is not None
    
    def test_create_recurring_donation_multiple_days_of_month(self, db_session, donor, ngo):
        """Test creating recurring donation with multiple days of month"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            scheduling_config={"days_of_month": [1, 15]}
        )
        
        assert recurring.scheduling_type == SchedulingType.DAY_OF_MONTH
        assert recurring.scheduling_config == {"days_of_month": [1, 15]}
        # Verify next payment date is set
        assert recurring.next_payment_date is not None
    
    def test_create_recurring_donation_day_of_week(self, db_session, donor, ngo):
        """Test creating recurring donation with specific day of week"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=750.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.DAY_OF_WEEK,
            scheduling_config={"days_of_week": [5]}  # Friday
        )
        
        assert recurring.scheduling_type == SchedulingType.DAY_OF_WEEK
        assert recurring.scheduling_config == {"days_of_week": [5]}
        # Verify next payment date is set
        assert recurring.next_payment_date is not None
    
    def test_create_recurring_donation_specific_dates(self, db_session, donor, ngo):
        """Test creating recurring donation with specific dates in year"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=2000.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            scheduling_type=SchedulingType.SPECIFIC_DATES,
            scheduling_config={
                "specific_dates": [
                    {"month": 1, "day": 1},
                    {"month": 12, "day": 25}
                ]
            }
        )
        
        assert recurring.scheduling_type == SchedulingType.SPECIFIC_DATES
        assert len(recurring.scheduling_config["specific_dates"]) == 2
        # Verify next payment date is set
        assert recurring.next_payment_date is not None
    
    def test_update_recurring_donation_schedule(self, db_session, donor, ngo):
        """Test updating recurring donation scheduling pattern"""
        # Create with simple scheduling
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        assert recurring.scheduling_type == SchedulingType.SIMPLE
        
        # Update to day of month scheduling
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            scheduling_type=SchedulingType.DAY_OF_MONTH,
            scheduling_config={"days_of_month": [25]}
        )
        
        assert updated.scheduling_type == SchedulingType.DAY_OF_MONTH
        assert updated.scheduling_config == {"days_of_month": [25]}
        assert updated.next_payment_date.day == 25


class TestCalendarSystemIntegration:
    """Integration tests for calendar system switching"""
    
    def test_create_scheduled_donation_hindu_calendar(self, db_session, donor, ngo):
        """Test creating scheduled donation with Hindu calendar"""
        future_date = date.today() + timedelta(days=30)
        
        scheduled = donation_service.create_scheduled_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            scheduled_date=future_date,
            calendar_system=CalendarSystem.HINDU
        )
        
        assert scheduled.calendar_system == CalendarSystem.HINDU
        assert scheduled.scheduled_date == future_date
    
    def test_create_recurring_donation_hindu_calendar(self, db_session, donor, ngo):
        """Test creating recurring donation with Hindu calendar"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            calendar_system=CalendarSystem.HINDU
        )
        
        assert recurring.calendar_system == CalendarSystem.HINDU
        assert recurring.status == RecurringStatus.ACTIVE
    
    def test_switch_calendar_system(self, db_session, donor, ngo):
        """Test switching calendar system for recurring donation"""
        # Create with Gregorian calendar
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=800.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            calendar_system=CalendarSystem.GREGORIAN
        )
        
        assert recurring.calendar_system == CalendarSystem.GREGORIAN
        
        # Update to Hindu calendar
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            calendar_system=CalendarSystem.HINDU
        )
        
        assert updated.calendar_system == CalendarSystem.HINDU
