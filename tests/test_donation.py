"""Tests for donation management system"""
import pytest
import uuid
from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session

from src.models.donation import (
    Donation, RecurringDonation, PaymentMethod,
    DonationStatus, RecurringFrequency, RecurringStatus
)
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.campaign import Campaign, CampaignStatus
from src.services.donation_service import donation_service


@pytest.fixture
def donor(db_session: Session):
    """Create a test donor"""
    from src.utils.auth import hash_password
    
    donor = Donor(
        id=str(uuid.uuid4()),
        pan="ABCDE1234F",
        aadhaar="123456789012",
        name="Test Donor",
        email="donor@test.com",
        phone_number="9876543210",
        address="123 Test Street",
        preferred_language="en",
        password_hash=hash_password("TestPassword123!")
    )
    db_session.add(donor)
    db_session.commit()
    return donor


@pytest.fixture
def ngo(db_session: Session):
    """Create a test NGO"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG123456",
        pan="ABCDE1234N",
        name="Test NGO",
        description="Test NGO for donation testing",
        address="456 NGO Street",
        phone_number="9876543211",
        city="Mumbai",
        state="Maharashtra",
        causes=["education", "health"],
        status=NGOStatus.APPROVED,
        bank_account={
            "account_number": "1234567890",
            "ifsc_code": "SBIN0001234",
            "account_holder_name": "Test NGO",
            "bank_name": "State Bank of India"
        }
    )
    db_session.add(ngo)
    db_session.commit()
    return ngo


@pytest.fixture
def campaign(db_session: Session, ngo: NGO):
    """Create a test campaign"""
    campaign = Campaign(
        id=str(uuid.uuid4()),
        ngo_id=ngo.id,
        name="Test Campaign",
        description="Test campaign for donation testing",
        cause="education",
        target_amount=100000.0,
        current_amount=0.0,
        start_date=datetime.utcnow().date(),
        end_date=(datetime.utcnow() + timedelta(days=30)).date(),
        status=CampaignStatus.ACTIVE
    )
    db_session.add(campaign)
    db_session.commit()
    return campaign


class TestOneTimeDonation:
    """Tests for one-time donation creation (Requirements 5.1, 26.1)"""
    
    def test_create_one_time_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test creating a one-time donation"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        assert result["donation_id"] is not None
        assert result["session_id"] is not None
        assert result["amount"] == 1000.0
        
        # Verify donation record
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation is not None
        assert donation.donor_id == donor.id
        assert donation.ngo_id == ngo.id
        assert donation.amount == 1000.0
        assert donation.is_recurring is False
    
    def test_create_one_time_donation_with_campaign(self, db_session: Session, donor: Donor, ngo: NGO, campaign: Campaign):
        """Test creating a one-time donation for a campaign"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=5000.0,
            currency="INR",
            payment_method=PaymentMethod.GOOGLE_PAY,
            campaign_id=campaign.id
        )
        
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation.campaign_id == campaign.id
    
    def test_create_anonymous_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test creating an anonymous donation"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=2000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            is_anonymous=True
        )
        
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation.is_anonymous is True
    
    def test_create_donation_invalid_ngo(self, db_session: Session, donor: Donor):
        """Test that donation fails for non-existent NGO"""
        with pytest.raises(Exception) as exc_info:
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=str(uuid.uuid4()),
                amount=1000.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_create_donation_negative_amount(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that donation fails for negative amount"""
        with pytest.raises(Exception) as exc_info:
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=-100.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        assert "positive" in str(exc_info.value).lower()


class TestRecurringDonation:
    """Tests for recurring donation setup and management (Requirements 5.2, 5.5)"""
    
    def test_setup_recurring_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test setting up a recurring donation"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        assert recurring.id is not None
        assert recurring.donor_id == donor.id
        assert recurring.ngo_id == ngo.id
        assert recurring.amount == 500.0
        assert recurring.frequency == RecurringFrequency.MONTHLY
        assert recurring.status == RecurringStatus.ACTIVE
        assert recurring.next_payment_date is not None
    
    def test_setup_recurring_donation_with_campaign(self, db_session: Session, donor: Donor, ngo: NGO, campaign: Campaign):
        """Test setting up a recurring donation for a campaign"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            frequency=RecurringFrequency.QUARTERLY,
            payment_method=PaymentMethod.GOOGLE_PAY,
            campaign_id=campaign.id
        )
        
        assert recurring.campaign_id == campaign.id
    
    def test_setup_recurring_donation_with_start_date(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test setting up a recurring donation with custom start date"""
        start_date = (datetime.utcnow() + timedelta(days=7)).date()
        
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=750.0,
            currency="INR",
            frequency=RecurringFrequency.YEARLY,
            payment_method=PaymentMethod.UPI_VPA,
            start_date=start_date
        )
        
        assert recurring.next_payment_date == start_date
    
    def test_update_recurring_donation_amount(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test updating recurring donation amount"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            amount=750.0
        )
        
        assert updated.amount == 750.0
    
    def test_update_recurring_donation_frequency(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test updating recurring donation frequency"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            frequency=RecurringFrequency.QUARTERLY
        )
        
        assert updated.frequency == RecurringFrequency.QUARTERLY
    
    def test_pause_recurring_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test pausing a recurring donation"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        updated = donation_service.update_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id,
            status=RecurringStatus.PAUSED
        )
        
        assert updated.status == RecurringStatus.PAUSED
    
    def test_cancel_recurring_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test cancelling a recurring donation"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        cancelled = donation_service.cancel_recurring_donation(
            db=db_session,
            recurring_donation_id=recurring.id,
            donor_id=donor.id
        )
        
        assert cancelled.status == RecurringStatus.CANCELLED
    
    def test_update_recurring_donation_unauthorized(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that updating another donor's recurring donation fails"""
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        other_donor_id = str(uuid.uuid4())
        
        with pytest.raises(Exception) as exc_info:
            donation_service.update_recurring_donation(
                db=db_session,
                recurring_donation_id=recurring.id,
                donor_id=other_donor_id,
                amount=750.0
            )
        
        assert "forbidden" in str(exc_info.value).lower() or "cannot modify" in str(exc_info.value).lower()


class TestDonationHistory:
    """Tests for donation history retrieval (Requirements 7.1, 7.2)"""
    
    def test_get_donation_history(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test retrieving donation history"""
        # Create multiple donations
        for i in range(5):
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=1000.0 * (i + 1),
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        result = donation_service.get_donation_history(
            db=db_session,
            donor_id=donor.id
        )
        
        assert result["total_count"] == 5
        assert len(result["donations"]) == 5
    
    def test_filter_donation_history_by_ngo(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test filtering donation history by NGO"""
        # Create donations for this NGO
        for i in range(3):
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=1000.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        # Create another NGO and donation
        other_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number="REG999999",
            pan="ZZZZZ9999Z",
            name="Other NGO",
            description="Another NGO",
            address="789 Other Street",
            phone_number="9876543299",
            city="Delhi",
            state="Delhi",
            causes=["environment"],
            status=NGOStatus.APPROVED,
            bank_account={}
        )
        db_session.add(other_ngo)
        db_session.commit()
        
        donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=other_ngo.id,
            amount=2000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Filter by first NGO
        result = donation_service.get_donation_history(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id
        )
        
        assert result["total_count"] == 3
        for donation in result["donations"]:
            assert donation.ngo_id == ngo.id
    
    def test_filter_donation_history_by_amount_range(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test filtering donation history by amount range"""
        # Create donations with different amounts
        amounts = [500.0, 1000.0, 1500.0, 2000.0, 2500.0]
        for amount in amounts:
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=amount,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        # Filter by amount range
        result = donation_service.get_donation_history(
            db=db_session,
            donor_id=donor.id,
            min_amount=1000.0,
            max_amount=2000.0
        )
        
        assert result["total_count"] == 3
        for donation in result["donations"]:
            assert 1000.0 <= donation.amount <= 2000.0
    
    def test_donation_history_pagination(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test pagination of donation history"""
        # Create 10 donations
        for i in range(10):
            donation_service.create_one_time_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=1000.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA
            )
        
        # Get first page
        page1 = donation_service.get_donation_history(
            db=db_session,
            donor_id=donor.id,
            limit=5,
            offset=0
        )
        
        assert len(page1["donations"]) == 5
        assert page1["total_count"] == 10
        
        # Get second page
        page2 = donation_service.get_donation_history(
            db=db_session,
            donor_id=donor.id,
            limit=5,
            offset=5
        )
        
        assert len(page2["donations"]) == 5
        assert page2["total_count"] == 10
        
        # Verify no overlap
        page1_ids = {d.id for d in page1["donations"]}
        page2_ids = {d.id for d in page2["donations"]}
        assert len(page1_ids.intersection(page2_ids)) == 0


class TestDonationStatusTracking:
    """Tests for donation status tracking and updates"""
    
    def test_update_donation_status(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test updating donation status"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        donation_id = result["donation_id"]
        
        # Update status to completed
        updated = donation_service.update_donation_status(
            db=db_session,
            donation_id=donation_id,
            status=DonationStatus.COMPLETED
        )
        
        assert updated.status == DonationStatus.COMPLETED
        assert updated.completed_at is not None
    
    def test_get_donation_by_id(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test retrieving a donation by ID"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        donation = donation_service.get_donation_by_id(
            db=db_session,
            donation_id=result["donation_id"],
            donor_id=donor.id
        )
        
        assert donation.id == result["donation_id"]
        assert donation.donor_id == donor.id


class TestConcurrencyHandling:
    """Tests for transaction concurrency handling (Requirements 26.2, 26.3)"""
    
    def test_get_donation_with_lock(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test acquiring row-level lock on donation"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Get donation with lock
        donation = donation_service.get_donation_with_lock(
            db=db_session,
            donation_id=result["donation_id"]
        )
        
        assert donation is not None
        assert donation.id == result["donation_id"]
    
    def test_update_donation_with_retry(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test updating donation with retry logic"""
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        def update_func(donation):
            donation.status = DonationStatus.COMPLETED
            return donation
        
        updated = donation_service.update_donation_with_retry(
            db=db_session,
            donation_id=result["donation_id"],
            update_func=update_func
        )
        
        assert updated.status == DonationStatus.COMPLETED


class TestRecurringPaymentProcessing:
    """Tests for recurring payment processing (Requirements 5.3, 5.4)"""
    
    def test_process_due_recurring_payments(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test processing due recurring payments"""
        # Create recurring donation with past due date
        past_date = (datetime.utcnow() - timedelta(days=1)).date()
        
        recurring = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA,
            start_date=past_date
        )
        
        # Process due payments
        results = donation_service.process_due_recurring_payments(db=db_session)
        
        assert results["total_due"] >= 1
        # Note: Actual processing may fail in test environment without payment gateway
    
    def test_get_recurring_donations(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test retrieving recurring donations"""
        # Create multiple recurring donations
        for i in range(3):
            donation_service.setup_recurring_donation(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=500.0 * (i + 1),
                currency="INR",
                frequency=RecurringFrequency.MONTHLY,
                payment_method=PaymentMethod.UPI_VPA
            )
        
        recurring_donations = donation_service.get_recurring_donations(
            db=db_session,
            donor_id=donor.id
        )
        
        assert len(recurring_donations) == 3
    
    def test_filter_recurring_donations_by_status(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test filtering recurring donations by status"""
        # Create active recurring donation
        active = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Create and cancel another
        cancelled = donation_service.setup_recurring_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=750.0,
            currency="INR",
            frequency=RecurringFrequency.QUARTERLY,
            payment_method=PaymentMethod.UPI_VPA
        )
        donation_service.cancel_recurring_donation(
            db=db_session,
            recurring_donation_id=cancelled.id,
            donor_id=donor.id
        )
        
        # Filter by active status
        active_donations = donation_service.get_recurring_donations(
            db=db_session,
            donor_id=donor.id,
            status=RecurringStatus.ACTIVE
        )
        
        assert len(active_donations) == 1
        assert active_donations[0].status == RecurringStatus.ACTIVE



# Property-Based Tests for Vedic Astrology Dasha Features

from hypothesis import given, strategies as st, settings, HealthCheck
from hypothesis.strategies import composite


@composite
def valid_planet_names(draw):
    """Generate valid planet names for Vedic astrology"""
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    return draw(st.sampled_from(planets))


@composite
def remedy_item_names(draw):
    """Generate valid remedy item names"""
    items = [
        "5kg Yellow Channa Daal",
        "1kg Red Lentils",
        "2kg White Rice",
        "Yellow Cloth 1 meter",
        "Red Cloth 1 meter",
        "White Cloth 1 meter",
        "Copper Item",
        "Silver Item",
        "Iron Item"
    ]
    return draw(st.sampled_from(items))


class TestDashaDonationTagging:
    """
    Property-Based Tests for Custom Dasha Donation Tagging
    
    **Feature: vedic-astrology-donations, Property 10: Custom Dasha Donation Tagging**
    **Validates: Requirements 11.5**
    
    Property: For any donation made via custom dasha selection, the donation's dasha tag 
    should match the selected planet, not the donor's current dasha.
    """
    
    @given(
        planet=valid_planet_names(),
        remedy_item=remedy_item_names(),
        amount=st.floats(min_value=100.0, max_value=100000.0)
    )
    @settings(
        max_examples=100,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_custom_dasha_donation_tagging(
        self,
        db_session: Session,
        donor: Donor,
        ngo: NGO,
        planet: str,
        remedy_item: str,
        amount: float
    ):
        """
        Property Test: Custom dasha donation tagging
        
        For any donation with a custom dasha planet selection, the stored dasha_planet
        should match the selected planet, regardless of the donor's current dasha period.
        
        This validates that donors can donate for any planet (e.g., on behalf of others
        or for specific remedies) and the system correctly tags the donation with the
        chosen planet rather than their personal dasha.
        """
        # Set donor's current dasha to a different planet
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        db_session.commit()
        
        # Create donation with custom dasha planet (different from donor's current dasha)
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=amount,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            dasha_planet=planet,
            is_dasha_remedy=True,
            remedy_item_name=remedy_item
        )
        
        # Retrieve the created donation
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        # Property: The donation's dasha_planet should match the selected planet,
        # NOT the donor's current dasha
        assert donation is not None, "Donation should be created"
        assert donation.dasha_planet == planet, \
            f"Donation dasha_planet should be {planet}, got {donation.dasha_planet}"
        assert donation.is_dasha_remedy is True, \
            "Donation should be marked as dasha remedy"
        assert donation.remedy_item_name == remedy_item, \
            f"Remedy item should be {remedy_item}, got {donation.remedy_item_name}"
        
        # Additional validation: dasha_planet should NOT be the donor's current dasha
        # (unless by coincidence they match, which is fine but not required)
        # The key property is that it matches the SELECTED planet
        assert donation.dasha_planet == planet, \
            "Donation should be tagged with selected planet, not donor's current dasha"
    
    @given(
        planet=valid_planet_names(),
        amount=st.floats(min_value=100.0, max_value=100000.0)
    )
    @settings(
        max_examples=100,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_dasha_donation_without_remedy_item(
        self,
        db_session: Session,
        donor: Donor,
        ngo: NGO,
        planet: str,
        amount: float
    ):
        """
        Property Test: Dasha donation can be created without remedy item name
        
        For any donation with a dasha planet but no remedy item, the system should
        still correctly tag the donation with the planet.
        """
        # Create donation with dasha planet but no remedy item
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=amount,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            dasha_planet=planet,
            is_dasha_remedy=True,
            remedy_item_name=None
        )
        
        # Retrieve the created donation
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        # Property: The donation should still be tagged correctly
        assert donation is not None
        assert donation.dasha_planet == planet
        assert donation.is_dasha_remedy is True
        assert donation.remedy_item_name is None
    
    def test_non_dasha_donation_has_no_dasha_fields(
        self,
        db_session: Session,
        donor: Donor,
        ngo: NGO
    ):
        """
        Test: Regular donations should not have dasha fields set
        
        When a donation is created without dasha parameters, the dasha fields
        should remain null/false.
        """
        # Create regular donation without dasha fields
        result = donation_service.create_one_time_donation(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Retrieve the created donation
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        # Verify dasha fields are not set
        assert donation is not None
        assert donation.dasha_planet is None
        assert donation.is_dasha_remedy is False
        assert donation.remedy_item_name is None
