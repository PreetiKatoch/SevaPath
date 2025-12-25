"""Basic tests for receipt generation"""
import pytest
from sqlalchemy.orm import Session
from datetime import date
import os

from src.models.donor import Donor
from src.models.ngo import NGO
from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.services.receipt_service import ReceiptService


def test_generate_receipt_for_completed_donation(
    db_session: Session, donor: Donor, ngo: NGO
):
    """Test automatic receipt generation for completed donation"""
    # Create completed donation
    donation = Donation(
        id="donation-123",
        transaction_id="TXN123456",
        donor_id=donor.id,
        ngo_id=ngo.id,
        amount=5000.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="razorpay",
        status=DonationStatus.COMPLETED,
        completed_at=date.today(),
        is_recurring=False,
        is_anonymous=False
    )
    db_session.add(donation)
    db_session.commit()
    
    # Generate receipt
    service = ReceiptService(db_session)
    receipt = service.generate_receipt(
        transaction_id="TXN123456",
        language="en"
    )
    
    # Verify receipt was created (Property 29)
    assert receipt is not None
    assert receipt.transaction_id == "TXN123456"
    assert receipt.donor_id == donor.id
    assert receipt.ngo_id == ngo.id
    
    # Verify receipt content completeness (Property 30)
    assert receipt.donor_pan == donor.pan
    assert receipt.donor_name == donor.name
    assert receipt.ngo_name == ngo.name
    assert receipt.ngo_registration == ngo.registration_number
    assert receipt.amount == 5000.0
    assert receipt.currency == "INR"
    assert receipt.donation_date == date.today()
    assert receipt.financial_year is not None
    
    # Verify PDF was generated (Property 32)
    assert receipt.receipt_file_path is not None
    assert os.path.exists(receipt.receipt_file_path)
    assert receipt.receipt_file_path.endswith('.pdf')
    
    # Verify donation was updated with receipt_id
    db_session.refresh(donation)
    assert donation.receipt_id == receipt.id
    
    print(f"✓ Receipt generated successfully: {receipt.id}")


def test_cannot_generate_receipt_for_pending_donation(
    db_session: Session, donor: Donor, ngo: NGO
):
    """Test that receipt cannot be generated for non-completed donation"""
    # Create pending donation
    donation = Donation(
        id="donation-789",
        transaction_id="TXN789012",
        donor_id=donor.id,
        ngo_id=ngo.id,
        amount=2000.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="razorpay",
        status=DonationStatus.PENDING,
        is_recurring=False,
        is_anonymous=False
    )
    db_session.add(donation)
    db_session.commit()
    
    # Attempt to generate receipt
    service = ReceiptService(db_session)
    with pytest.raises(ValueError, match="Cannot generate receipt"):
        service.generate_receipt(
            transaction_id="TXN789012",
            language="en"
        )
    
    print("✓ Correctly prevented receipt generation for pending donation")


def test_filter_receipts_by_donor(
    db_session: Session, donor: Donor, ngo: NGO
):
    """Test filtering receipts by donor ID (Property 31)"""
    # Create multiple donations and receipts
    for i in range(3):
        donation = Donation(
            id=f"donation-filter-{i}",
            transaction_id=f"TXN-FILTER-{i}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0 * (i + 1),
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=date.today(),
            is_recurring=False,
            is_anonymous=False
        )
        db_session.add(donation)
    db_session.commit()
    
    # Generate receipts
    service = ReceiptService(db_session)
    for i in range(3):
        service.generate_receipt(transaction_id=f"TXN-FILTER-{i}")
    
    # Filter by donor
    receipts = service.get_receipts(donor_id=donor.id)
    
    assert len(receipts) == 3
    assert all(r.donor_id == donor.id for r in receipts)
    
    print(f"✓ Successfully filtered {len(receipts)} receipts by donor")
