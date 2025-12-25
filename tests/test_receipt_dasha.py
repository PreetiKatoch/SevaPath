"""Tests for receipt generation with dasha remedy information"""
import pytest
from datetime import date, datetime
from sqlalchemy.orm import Session
import uuid

from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.receipt import Receipt
from src.services.receipt_service import ReceiptService


@pytest.fixture
def test_donor(db_session: Session):
    """Create a test donor"""
    from src.models.donor import LanguageEnum
    
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    # Set encrypted fields using properties
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.email = "test@example.com"
    donor.phone_number = "+919876543210"
    
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def test_ngo(db_session: Session):
    """Create a test NGO"""
    from datetime import date
    
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG123456",
        pan="ABCDE1234N",
        name="Test NGO",
        description="A test NGO for charitable purposes",
        causes=["Education"],
        city="Mumbai",
        state="Maharashtra",
        address="456 NGO Street, Mumbai",
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        password_hash="hashed_password",
        is_active=True,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today(),
        compliance_certificates=[
            {
                "type": "section_80g",
                "number": "80G/12345/2023"
            },
            {
                "type": "section_12a",
                "number": "12A/67890/2023"
            }
        ],
        legal_disputes=[],
        official_qr_codes=[],
        official_vpas=[]
    )
    # Set encrypted fields using properties
    ngo.email = "ngo@example.com"
    ngo.phone_number = "+919876543210"
    
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


def test_receipt_generation_with_dasha_remedy(db_session: Session, test_donor, test_ngo):
    """
    Test that receipt generation includes dasha remedy information
    Requirement 5.5: Include dasha info if donation is remedy
    """
    # Create a donation with dasha remedy info
    transaction_id = f"TXN_{uuid.uuid4().hex[:12]}"
    donation = Donation(
        id=str(uuid.uuid4()),
        transaction_id=transaction_id,
        donor_id=test_donor.id,
        ngo_id=test_ngo.id,
        amount=1000.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="test_gateway",
        status=DonationStatus.COMPLETED,
        completed_at=date.today(),
        is_dasha_remedy=True,
        dasha_planet="Jupiter",
        remedy_item_name="5kg Yellow Channa Daal"
    )
    db_session.add(donation)
    db_session.commit()
    
    # Generate receipt
    service = ReceiptService(db_session)
    receipt = service.generate_receipt(transaction_id=transaction_id)
    
    # Verify receipt was created
    assert receipt is not None
    assert receipt.transaction_id == transaction_id
    assert receipt.donor_id == test_donor.id
    assert receipt.ngo_id == test_ngo.id
    
    # Verify receipt file was generated
    assert receipt.receipt_file_path is not None
    
    # Get receipt with dasha info
    receipt_dict = service.get_receipt_with_dasha_info(receipt.id)
    
    # Verify dasha information is included
    assert receipt_dict is not None
    assert receipt_dict["is_dasha_remedy"] is True
    assert receipt_dict["dasha_planet"] == "Jupiter"
    assert receipt_dict["remedy_item_name"] == "5kg Yellow Channa Daal"


def test_receipt_generation_without_dasha_remedy(db_session: Session, test_donor, test_ngo):
    """
    Test that receipt generation works for regular donations without dasha info
    """
    # Create a regular donation without dasha remedy info
    transaction_id = f"TXN_{uuid.uuid4().hex[:12]}"
    donation = Donation(
        id=str(uuid.uuid4()),
        transaction_id=transaction_id,
        donor_id=test_donor.id,
        ngo_id=test_ngo.id,
        amount=500.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="test_gateway",
        status=DonationStatus.COMPLETED,
        completed_at=date.today(),
        is_dasha_remedy=False
    )
    db_session.add(donation)
    db_session.commit()
    
    # Generate receipt
    service = ReceiptService(db_session)
    receipt = service.generate_receipt(transaction_id=transaction_id)
    
    # Verify receipt was created
    assert receipt is not None
    
    # Get receipt with dasha info
    receipt_dict = service.get_receipt_with_dasha_info(receipt.id)
    
    # Verify dasha information is False/None for regular donations
    assert receipt_dict is not None
    assert receipt_dict["is_dasha_remedy"] is False
    assert receipt_dict["dasha_planet"] is None
    assert receipt_dict["remedy_item_name"] is None


def test_get_receipts_with_dasha_info(db_session: Session, test_donor, test_ngo):
    """
    Test that getting multiple receipts includes dasha information
    Requirement 5.5: Include dasha info if donation is remedy
    """
    # Create two donations - one with dasha remedy, one without
    donations = []
    for i, is_remedy in enumerate([True, False]):
        transaction_id = f"TXN_{uuid.uuid4().hex[:12]}"
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=transaction_id,
            donor_id=test_donor.id,
            ngo_id=test_ngo.id,
            amount=1000.0 * (i + 1),
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="test_gateway",
            status=DonationStatus.COMPLETED,
            completed_at=date.today(),
            is_dasha_remedy=is_remedy,
            dasha_planet="Jupiter" if is_remedy else None,
            remedy_item_name="5kg Yellow Channa Daal" if is_remedy else None
        )
        db_session.add(donation)
        donations.append(donation)
    
    db_session.commit()
    
    # Generate receipts
    service = ReceiptService(db_session)
    receipts = []
    for donation in donations:
        receipt = service.generate_receipt(transaction_id=donation.transaction_id)
        receipts.append(receipt)
    
    # Get all receipts with dasha info
    receipt_dicts = service.get_receipts_with_dasha_info(donor_id=test_donor.id)
    
    # Verify we got both receipts
    assert len(receipt_dicts) == 2
    
    # Find the dasha remedy receipt
    dasha_receipt = next((r for r in receipt_dicts if r["is_dasha_remedy"]), None)
    regular_receipt = next((r for r in receipt_dicts if not r["is_dasha_remedy"]), None)
    
    # Verify dasha remedy receipt has correct info
    assert dasha_receipt is not None
    assert dasha_receipt["dasha_planet"] == "Jupiter"
    assert dasha_receipt["remedy_item_name"] == "5kg Yellow Channa Daal"
    
    # Verify regular receipt has no dasha info
    assert regular_receipt is not None
    assert regular_receipt["dasha_planet"] is None
    assert regular_receipt["remedy_item_name"] is None
