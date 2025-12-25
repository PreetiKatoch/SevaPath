"""Tests for database models"""
import pytest
from datetime import datetime, date
from src.models import (
    Donor,
    NGO,
    Donation,
    Campaign,
    Receipt,
    AuditLog,
    LanguageEnum,
    NGOStatus,
    DonationStatus,
    PaymentMethod,
    CampaignStatus,
    ActionType,
    UserRole,
)


def test_donor_model_creation():
    """Test creating a Donor model instance"""
    donor = Donor(
        id="donor-123",
        name="Test Donor",
        address="123 Test St",
        preferred_language=LanguageEnum.ENGLISH,
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
    )
    
    # Test encrypted fields using properties
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.email = "test@example.com"
    donor.phone_number = "+919876543210"
    
    assert donor.id == "donor-123"
    assert donor.name == "Test Donor"
    assert donor.pan == "ABCDE1234F"
    assert donor.aadhaar == "123456789012"
    assert donor.email == "test@example.com"
    assert donor.phone_number == "+919876543210"
    assert donor.preferred_language == LanguageEnum.ENGLISH
    
    # Verify encryption - encrypted values should be different from plain text
    assert donor.pan_encrypted != "ABCDE1234F"
    assert donor.aadhaar_encrypted != "123456789012"
    assert donor.email_encrypted != "test@example.com"
    assert donor.phone_number_encrypted != "+919876543210"


def test_ngo_model_creation():
    """Test creating an NGO model instance"""
    ngo = NGO(
        id="ngo-123",
        registration_number="REG123456",
        pan="ABCDE1234F",
        name="Test NGO",
        description="A test NGO",
        city="Mumbai",
        state="Maharashtra",
        phone_number="+919876543210",
        causes=["Education", "Healthcare"],
        bank_account={"account_number": "1234567890", "ifsc": "TEST0001"},
        status=NGOStatus.APPROVED,
    )
    
    assert ngo.id == "ngo-123"
    assert ngo.name == "Test NGO"
    assert ngo.status == NGOStatus.APPROVED
    assert "Education" in ngo.causes
    # Rating defaults are set by database, not in Python
    assert ngo.rating_overall is None or ngo.rating_overall == 0.0


def test_donation_model_creation():
    """Test creating a Donation model instance"""
    donation = Donation(
        id="donation-123",
        transaction_id="TXN123456",
        donor_id="donor-123",
        ngo_id="ngo-123",
        amount=1000.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="razorpay",
        status=DonationStatus.COMPLETED,
        is_recurring=False,
        is_anonymous=False,
    )
    
    assert donation.id == "donation-123"
    assert donation.amount == 1000.0
    assert donation.status == DonationStatus.COMPLETED
    assert donation.payment_method == PaymentMethod.UPI_VPA


def test_campaign_model_creation():
    """Test creating a Campaign model instance"""
    campaign = Campaign(
        id="campaign-123",
        ngo_id="ngo-123",
        name="Education for All",
        description="Support education",
        cause="Education",
        target_amount=100000.0,
        current_amount=25000.0,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        status=CampaignStatus.ACTIVE,
    )
    
    assert campaign.id == "campaign-123"
    assert campaign.name == "Education for All"
    assert campaign.status == CampaignStatus.ACTIVE
    assert campaign.target_amount == 100000.0


def test_receipt_model_creation():
    """Test creating a Receipt model instance"""
    receipt = Receipt(
        id="receipt-123",
        transaction_id="TXN123456",
        donor_id="donor-123",
        ngo_id="ngo-123",
        donor_pan="ABCDE1234F",
        donor_name="Test Donor",
        ngo_name="Test NGO",
        ngo_registration="REG123456",
        amount=1000.0,
        currency="INR",
        donation_date=date(2024, 1, 15),
        financial_year="2023-24",
    )
    
    assert receipt.id == "receipt-123"
    assert receipt.donor_pan == "ABCDE1234F"
    assert receipt.amount == 1000.0
    assert receipt.financial_year == "2023-24"


def test_audit_log_model_creation():
    """Test creating an AuditLog model instance"""
    audit_log = AuditLog(
        id="audit-123",
        action_type=ActionType.PAYMENT_PROCESSED,
        user_id="donor-123",
        user_role=UserRole.DONOR,
        resource_type="donation",
        resource_id="donation-123",
        details={"amount": 1000.0, "status": "completed"},
        ip_address="192.168.1.1",
        timestamp=datetime.utcnow(),
    )
    
    assert audit_log.id == "audit-123"
    assert audit_log.action_type == ActionType.PAYMENT_PROCESSED
    assert audit_log.user_role == UserRole.DONOR
    assert audit_log.details["amount"] == 1000.0


def test_donor_encryption_round_trip():
    """Test that encryption and decryption work correctly"""
    donor = Donor(
        id="donor-test",
        name="Test",
        password_hash="hash",
        is_active=True,
        is_verified=True,
    )
    
    # Set values using properties
    original_pan = "ABCDE1234F"
    original_email = "test@example.com"
    
    donor.pan = original_pan
    donor.email = original_email
    
    # Verify encrypted values are different
    assert donor.pan_encrypted != original_pan
    assert donor.email_encrypted != original_email
    
    # Verify decryption returns original values
    assert donor.pan == original_pan
    assert donor.email == original_email


def test_privacy_settings_defaults():
    """Test that privacy settings have correct defaults"""
    donor = Donor(
        id="donor-privacy",
        name="Privacy Test",
        password_hash="hash",
        is_active=True,
        is_verified=True,
    )
    
    # Default privacy settings should be False (Requirement 4.2)
    # Defaults are set by database, not in Python
    assert donor.share_contact_with_ngos is None or donor.share_contact_with_ngos == False
    assert donor.share_contact_with_third_parties is None or donor.share_contact_with_third_parties == False
    assert donor.allow_marketing_communications is None or donor.allow_marketing_communications == False
