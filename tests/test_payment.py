"""Tests for payment gateway integration"""
import pytest
import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.models.donation import (
    Donation, RecurringDonation, PaymentMethod, 
    DonationStatus, RecurringFrequency, RecurringStatus
)
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.services.payment_service import PaymentService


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
        description="Test NGO for payment testing",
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


class TestPaymentInitiation:
    """Tests for payment initiation (Requirements 13.1, 13.2, 13.3)"""
    
    def test_initiate_payment_creates_donation_record(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that initiating payment creates a donation record"""
        result = PaymentService.initiate_payment(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        assert result["donation_id"] is not None
        assert result["session_id"] is not None
        assert result["payment_gateway"] == "razorpay"
        assert result["amount"] == 1000.0
        
        # Verify donation record exists
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation is not None
        assert donation.donor_id == donor.id
        assert donation.ngo_id == ngo.id
        assert donation.amount == 1000.0
        assert donation.status == DonationStatus.PENDING
    
    def test_initiate_payment_supports_multiple_payment_methods(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that payment initiation supports Google Pay, Paytm, Amazon Pay, and UPI VPA"""
        payment_methods = [
            PaymentMethod.GOOGLE_PAY,
            PaymentMethod.PAYTM,
            PaymentMethod.AMAZON_PAY,
            PaymentMethod.UPI_VPA
        ]
        
        for method in payment_methods:
            result = PaymentService.initiate_payment(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=500.0,
                currency="INR",
                payment_method=method
            )
            
            donation = db_session.query(Donation).filter(
                Donation.id == result["donation_id"]
            ).first()
            
            assert donation.payment_method == method
    
    def test_initiate_payment_with_campaign(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test payment initiation with campaign ID"""
        campaign_id = str(uuid.uuid4())
        
        result = PaymentService.initiate_payment(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=2000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            campaign_id=campaign_id
        )
        
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation.campaign_id == campaign_id
    
    def test_payment_session_expires(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that payment session has expiration time"""
        result = PaymentService.initiate_payment(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        expires_at = datetime.fromisoformat(result["expires_at"])
        now = datetime.utcnow()
        
        # Session should expire in approximately 30 minutes
        time_diff = (expires_at - now).total_seconds()
        assert 1700 < time_diff < 1900  # Allow some tolerance


class TestIdempotency:
    """Tests for idempotency handling (Requirements 13.4)"""
    
    def test_duplicate_payment_prevention(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test that duplicate payments are prevented with idempotency key"""
        idempotency_key = f"test_key_{uuid.uuid4()}"
        
        # First payment
        result1 = PaymentService.initiate_payment(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            idempotency_key=idempotency_key
        )
        
        # Attempt duplicate payment with same idempotency key
        with pytest.raises(Exception):  # Should raise conflict or return existing
            result2 = PaymentService.initiate_payment(
                db=db_session,
                donor_id=donor.id,
                ngo_id=ngo.id,
                amount=1000.0,
                currency="INR",
                payment_method=PaymentMethod.UPI_VPA,
                idempotency_key=idempotency_key
            )


class TestPaymentProcessing:
    """Tests for payment confirmation (Requirements 13.4, 13.5)"""
    
    def test_process_payment_success(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test successful payment processing"""
        # Initiate payment
        session_data = PaymentService.initiate_payment(
            db=db_session,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA
        )
        
        # Mock gateway response
        gateway_response = {
            "razorpay_order_id": session_data["gateway_order_id"],
            "razorpay_payment_id": f"pay_{uuid.uuid4().hex[:16]}",
            "razorpay_signature": "mock_signature"
        }
        
        # Process payment
        result = PaymentService.process_payment(
            db=db_session,
            session_id=session_data["session_id"],
            gateway_response=gateway_response
        )
        
        assert result["status"] == DonationStatus.COMPLETED
        assert result["payment_gateway_transaction_id"] is not None
        
        # Verify donation status updated
        donation = db_session.query(Donation).filter(
            Donation.id == result["donation_id"]
        ).first()
        
        assert donation.status == DonationStatus.COMPLETED
        assert donation.completed_at is not None


class TestRefundProcessing:
    """Tests for refund functionality (Requirements 13.5)"""
    
    def test_refund_completed_donation(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test refunding a completed donation"""
        # Create completed donation
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:12].upper()}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            payment_gateway_transaction_id=f"pay_{uuid.uuid4().hex[:16]}",
            status=DonationStatus.COMPLETED,
            completed_at=datetime.utcnow().date()
        )
        db_session.add(donation)
        db_session.commit()
        
        # Process refund
        result = PaymentService.refund_payment(
            db=db_session,
            donation_id=donation.id,
            reason="Customer request"
        )
        
        assert result["donation_id"] == donation.id
        assert result["amount"] == 1000.0
        assert result["status"] == "processed"
        
        # Verify donation status updated
        db_session.refresh(donation)
        assert donation.status == DonationStatus.REFUNDED
    
    def test_partial_refund(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test partial refund of a donation"""
        # Create completed donation
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:12].upper()}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            payment_gateway_transaction_id=f"pay_{uuid.uuid4().hex[:16]}",
            status=DonationStatus.COMPLETED,
            completed_at=datetime.utcnow().date()
        )
        db_session.add(donation)
        db_session.commit()
        
        # Process partial refund
        result = PaymentService.refund_payment(
            db=db_session,
            donation_id=donation.id,
            reason="Partial refund",
            amount=500.0
        )
        
        assert result["amount"] == 500.0


class TestRecurringPayments:
    """Tests for recurring payment processing (Requirements 5.3, 5.4)"""
    
    def test_process_recurring_payment(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test processing a scheduled recurring payment"""
        # Create recurring donation
        recurring = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=500.0,
            currency="INR",
            frequency=RecurringFrequency.MONTHLY,
            next_payment_date=datetime.utcnow().date(),
            status=RecurringStatus.ACTIVE,
            payment_method=PaymentMethod.UPI_VPA
        )
        db_session.add(recurring)
        db_session.commit()
        
        # Process recurring payment
        result = PaymentService.process_recurring_payment(
            db=db_session,
            recurring_donation_id=recurring.id
        )
        
        assert result["donation_id"] is not None
        
        # Verify recurring donation updated
        db_session.refresh(recurring)
        assert recurring.last_payment_date is not None
        assert recurring.next_payment_date > datetime.utcnow().date()
        assert recurring.failure_count == 0


class TestPaymentRetry:
    """Tests for payment retry with exponential backoff (Requirements 13.4)"""
    
    def test_retry_payment_with_backoff(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test payment retry with exponential backoff"""
        # Create failed donation
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:12].upper()}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.FAILED,
            payment_metadata={}
        )
        db_session.add(donation)
        db_session.commit()
        
        # Retry payment
        result = PaymentService.retry_payment_with_backoff(
            db=db_session,
            donation_id=donation.id,
            attempt=0
        )
        
        assert result["retry_attempt"] == 1
        
        # Verify metadata updated
        db_session.refresh(donation)
        assert donation.payment_metadata.get("retry_attempt") == 1
        assert donation.status == DonationStatus.PROCESSING


class TestWebhookHandling:
    """Tests for webhook processing (Requirements 13.4)"""
    
    def test_webhook_payment_captured(self, db_session: Session, donor: Donor, ngo: NGO):
        """Test webhook handling for payment captured event"""
        # Create pending donation
        gateway_order_id = f"order_{uuid.uuid4().hex[:16]}"
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:12].upper()}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.PENDING,
            payment_metadata={"gateway_order_id": gateway_order_id}
        )
        db_session.add(donation)
        db_session.commit()
        
        # Simulate webhook
        payload = {
            "payment": {
                "entity": {
                    "id": f"pay_{uuid.uuid4().hex[:16]}",
                    "order_id": gateway_order_id,
                    "status": "captured"
                }
            }
        }
        
        PaymentService.handle_webhook(
            db=db_session,
            gateway="razorpay",
            event="payment.captured",
            payload=payload
        )
        
        # Verify donation status updated
        db_session.refresh(donation)
        assert donation.status == DonationStatus.COMPLETED
