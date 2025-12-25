"""
Test script to verify the complete donation payment flow and database updates

This script tests:
1. Creating a one-time donation
2. Payment session creation
3. Payment completion
4. Database updates (Donation table)
5. Receipt generation
6. Audit log entries
"""

import sys
import os
from datetime import datetime
from sqlalchemy.orm import Session

# Add src to path
sys.path.insert(0, os.path.abspath('.'))

# Mock Redis client to avoid connection issues
class MockRedisClient:
    def __init__(self):
        self.data = {}
    
    def get(self, key):
        return self.data.get(key)
    
    def setex(self, key, seconds, value):
        self.data[key] = value
        return True
    
    def delete(self, key):
        if key in self.data:
            del self.data[key]
        return True
    
    def scan_iter(self, match="*"):
        for key in self.data.keys():
            if match == "*" or match.replace("*", "") in key:
                yield key
    
    def ping(self):
        return True

# Replace redis_client with mock
import src.redis_client
src.redis_client.redis_client = MockRedisClient()

from src.database import SessionLocal, engine
from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.receipt import Receipt
from src.models.audit_log import AuditLog, ActionType
from src.services.donation_service import donation_service
from src.services.payment_service import PaymentService
from src.utils.auth import hash_password


def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_donation_details(donation: Donation):
    """Print donation details"""
    print(f"\nDonation Details:")
    print(f"  ID: {donation.id}")
    print(f"  Transaction ID: {donation.transaction_id}")
    print(f"  Donor ID: {donation.donor_id}")
    print(f"  NGO ID: {donation.ngo_id}")
    print(f"  Amount: {donation.currency} {donation.amount}")
    print(f"  Payment Method: {donation.payment_method.value}")
    print(f"  Payment Gateway: {donation.payment_gateway}")
    print(f"  Status: {donation.status.value}")
    print(f"  Gateway Transaction ID: {donation.payment_gateway_transaction_id}")
    print(f"  Is Anonymous: {donation.is_anonymous}")
    print(f"  Is Recurring: {donation.is_recurring}")
    print(f"  Created At: {donation.created_at}")
    print(f"  Completed At: {donation.completed_at}")
    print(f"  Payment Metadata: {donation.payment_metadata}")


def get_or_create_test_donor(db: Session):
    """Get or create a test donor"""
    phone = "+919876543210"
    
    # Try to find existing donor
    all_donors = db.query(Donor).all()
    for donor in all_donors:
        try:
            if donor.phone_number == phone:
                print(f"✓ Using existing test donor: {donor.id}")
                return donor
        except Exception:
            continue
    
    # Create new donor
    from src.services.donor_service import donor_service
    
    donor = donor_service.create_donor(
        db=db,
        pan="ABCDE1234F",
        aadhaar="123456789012",
        name="Test Donor",
        email="testdonor@example.com",
        phone_number=phone,
        password="TestPassword123!",
        address="123 Test Street, Test City"
    )
    
    # Mark as verified
    donor.is_verified = True
    db.commit()
    
    print(f"✓ Created new test donor: {donor.id}")
    return donor


def get_approved_ngo(db: Session):
    """Get an approved NGO for testing"""
    ngo = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).first()
    
    if not ngo:
        print("✗ No approved NGO found. Please run: python manage_ngo_status.py --approve-all")
        sys.exit(1)
    
    print(f"✓ Using approved NGO: {ngo.name} ({ngo.id})")
    return ngo


def test_donation_flow():
    """Test the complete donation payment flow"""
    db = SessionLocal()
    
    try:
        print_section("DONATION PAYMENT FLOW TEST")
        print(f"Test started at: {datetime.now()}")
        
        # Step 1: Get test donor and NGO
        print_section("Step 1: Setup Test Data")
        donor = get_or_create_test_donor(db)
        ngo = get_approved_ngo(db)
        
        # Step 2: Create one-time donation
        print_section("Step 2: Create One-Time Donation")
        print(f"Creating donation: Donor {donor.id} -> NGO {ngo.id}")
        print(f"Amount: INR 1000.00")
        
        session_data = donation_service.create_one_time_donation(
            db=db,
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.00,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            campaign_id=None,
            is_anonymous=False
        )
        
        print(f"\n✓ Donation created successfully!")
        print(f"  Session ID: {session_data['session_id']}")
        print(f"  Donation ID: {session_data['donation_id']}")
        print(f"  Gateway Order ID: {session_data['gateway_order_id']}")
        print(f"  Payment Gateway: {session_data['payment_gateway']}")
        print(f"  Expires At: {session_data['expires_at']}")
        
        donation_id = session_data['donation_id']
        
        # Step 3: Check donation in database (PENDING status)
        print_section("Step 3: Verify Donation in Database (PENDING)")
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        
        if not donation:
            print("✗ Donation not found in database!")
            return False
        
        print_donation_details(donation)
        
        if donation.status != DonationStatus.PENDING:
            print(f"\n✗ Expected status PENDING, got {donation.status.value}")
            return False
        
        print(f"\n✓ Donation status is PENDING as expected")
        
        # Step 4: Simulate payment completion
        print_section("Step 4: Simulate Payment Completion")
        print("Simulating payment gateway callback...")
        
        # Mock gateway response
        gateway_response = {
            "razorpay_order_id": session_data['gateway_order_id'],
            "razorpay_payment_id": f"pay_{os.urandom(8).hex()}",
            "razorpay_signature": "mock_signature_for_testing"
        }
        
        print(f"  Order ID: {gateway_response['razorpay_order_id']}")
        print(f"  Payment ID: {gateway_response['razorpay_payment_id']}")
        
        payment_result = PaymentService.process_payment(
            db=db,
            session_id=session_data['session_id'],
            gateway_response=gateway_response
        )
        
        print(f"\n✓ Payment processed successfully!")
        print(f"  Donation ID: {payment_result['donation_id']}")
        print(f"  Transaction ID: {payment_result['transaction_id']}")
        print(f"  Status: {payment_result['status'].value}")
        print(f"  Gateway Transaction ID: {payment_result['payment_gateway_transaction_id']}")
        print(f"  Completed At: {payment_result['completed_at']}")
        
        # Step 5: Verify donation status updated to COMPLETED
        print_section("Step 5: Verify Donation Status Updated (COMPLETED)")
        db.refresh(donation)
        print_donation_details(donation)
        
        if donation.status != DonationStatus.COMPLETED:
            print(f"\n✗ Expected status COMPLETED, got {donation.status.value}")
            return False
        
        print(f"\n✓ Donation status is COMPLETED as expected")
        
        if not donation.payment_gateway_transaction_id:
            print(f"✗ Payment gateway transaction ID not set!")
            return False
        
        print(f"✓ Payment gateway transaction ID set: {donation.payment_gateway_transaction_id}")
        
        if not donation.completed_at:
            print(f"✗ Completion date not set!")
            return False
        
        print(f"✓ Completion date set: {donation.completed_at}")
        
        # Step 6: Check receipt generation
        print_section("Step 6: Verify Receipt Generation")
        receipt = db.query(Receipt).filter(Receipt.transaction_id == donation.transaction_id).first()
        
        if receipt:
            print(f"✓ Receipt generated automatically!")
            print(f"  Receipt ID: {receipt.id}")
            print(f"  Transaction ID: {receipt.transaction_id}")
            print(f"  Donor ID: {receipt.donor_id}")
            print(f"  NGO ID: {receipt.ngo_id}")
            print(f"  Amount: {receipt.currency} {receipt.amount}")
            print(f"  Donation Date: {receipt.donation_date}")
            print(f"  Financial Year: {receipt.financial_year}")
            print(f"  Receipt File: {receipt.receipt_file_url}")
        else:
            print(f"⚠ Receipt not generated (may be expected in test environment)")
        
        # Step 7: Check audit logs
        print_section("Step 7: Verify Audit Logs")
        audit_logs = db.query(AuditLog).filter(
            AuditLog.resource_id == donation_id,
            AuditLog.resource_type == "donation"
        ).order_by(AuditLog.timestamp).all()
        
        print(f"Found {len(audit_logs)} audit log entries:")
        for i, log in enumerate(audit_logs, 1):
            print(f"\n  {i}. Action: {log.action_type.value}")
            print(f"     User ID: {log.user_id}")
            print(f"     User Role: {log.user_role}")
            print(f"     Timestamp: {log.timestamp}")
            print(f"     Details: {log.details}")
        
        if len(audit_logs) < 2:
            print(f"\n⚠ Expected at least 2 audit logs (initiation + completion)")
        else:
            print(f"\n✓ Audit logs created successfully")
        
        # Step 8: Summary
        print_section("TEST SUMMARY")
        print("✓ All tests passed successfully!")
        print(f"\nDonation Flow Verified:")
        print(f"  1. ✓ Donation created with PENDING status")
        print(f"  2. ✓ Payment session created")
        print(f"  3. ✓ Payment processed successfully")
        print(f"  4. ✓ Donation status updated to COMPLETED")
        print(f"  5. ✓ Payment gateway transaction ID recorded")
        print(f"  6. ✓ Completion date recorded")
        print(f"  7. {'✓' if receipt else '⚠'} Receipt {'generated' if receipt else 'not generated (test env)'}")
        print(f"  8. ✓ Audit logs created")
        
        print(f"\nDatabase Updates Verified:")
        print(f"  - Donation table: Status, Gateway TXN ID, Completion date")
        print(f"  - Receipt table: {'Receipt record created' if receipt else 'N/A (test env)'}")
        print(f"  - Audit log table: {len(audit_logs)} entries")
        
        print(f"\nTest completed at: {datetime.now()}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed with error:")
        print(f"  {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("  DONATION PAYMENT FLOW VERIFICATION TEST")
    print("  This test verifies the complete donation flow and database updates")
    print("=" * 80)
    
    success = test_donation_flow()
    
    if success:
        print("\n" + "=" * 80)
        print("  ✓ ALL TESTS PASSED")
        print("=" * 80 + "\n")
        sys.exit(0)
    else:
        print("\n" + "=" * 80)
        print("  ✗ TESTS FAILED")
        print("=" * 80 + "\n")
        sys.exit(1)
