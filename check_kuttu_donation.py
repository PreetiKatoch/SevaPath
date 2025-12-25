"""
Check donation and receipt status for user Kuttu
"""
import sys
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.donation import Donation, DonationStatus
from src.models.receipt import Receipt


def check_kuttu_donation():
    """Check Kuttu's donation and receipt status"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("CHECKING KUTTU'S DONATION AND RECEIPT STATUS")
        print("=" * 80)
        print()
        
        # Step 1: Find Kuttu
        print("Step 1: Finding donor 'Kuttu'...")
        all_donors = db.query(Donor).all()
        kuttu = None
        
        for donor in all_donors:
            try:
                if 'kuttu' in donor.email.lower() or 'kuttu' in donor.name.lower():
                    kuttu = donor
                    break
            except:
                continue
        
        if not kuttu:
            print("✗ Donor 'Kuttu' not found!")
            print("\nSearching for donors with similar names...")
            for donor in all_donors[:20]:
                try:
                    print(f"  - {donor.name} ({donor.email})")
                except:
                    print(f"  - {donor.name} (email decryption error)")
            return False
        
        print(f"✓ Found donor: {kuttu.name}")
        print(f"  ID: {kuttu.id}")
        print(f"  Email: {kuttu.email}")
        print(f"  Phone: {kuttu.phone_number}")
        print(f"  Verified: {kuttu.is_verified}")
        print(f"  Active: {kuttu.is_active}")
        print()
        
        # Step 2: Find all donations by Kuttu
        print("Step 2: Finding all donations by Kuttu...")
        donations = db.query(Donation).filter(
            Donation.donor_id == kuttu.id
        ).order_by(Donation.created_at.desc()).all()
        
        print(f"✓ Found {len(donations)} donation(s)")
        print()
        
        if not donations:
            print("✗ No donations found for Kuttu!")
            print("\nPossible reasons:")
            print("  1. Donation was not completed")
            print("  2. Donation was created under different donor account")
            print("  3. Payment failed")
            return False
        
        # Step 3: Check each donation
        print("Step 3: Checking donation details...")
        print("-" * 80)
        
        found_2100 = False
        for i, donation in enumerate(donations, 1):
            print(f"\nDonation #{i}:")
            print(f"  ID: {donation.id}")
            print(f"  Transaction ID: {donation.transaction_id}")
            print(f"  Amount: ₹{donation.amount}")
            print(f"  Currency: {donation.currency}")
            print(f"  Status: {donation.status}")
            print(f"  Payment Method: {donation.payment_method}")
            print(f"  Payment Gateway: {donation.payment_gateway}")
            print(f"  Created: {donation.created_at}")
            print(f"  Completed: {donation.completed_at}")
            print(f"  Receipt ID: {donation.receipt_id}")
            
            if donation.amount == 2100:
                found_2100 = True
                print(f"  >>> THIS IS THE ₹2100 DONATION <<<")
                
                # Check receipt
                if donation.receipt_id:
                    receipt = db.query(Receipt).filter(
                        Receipt.id == donation.receipt_id
                    ).first()
                    
                    if receipt:
                        print(f"\n  Receipt Details:")
                        print(f"    Receipt ID: {receipt.id}")
                        print(f"    Transaction ID: {receipt.transaction_id}")
                        print(f"    Donor ID: {receipt.donor_id}")
                        print(f"    NGO ID: {receipt.ngo_id}")
                        print(f"    Amount: ₹{receipt.amount}")
                        print(f"    Donation Date: {receipt.donation_date}")
                        print(f"    Financial Year: {receipt.financial_year}")
                        print(f"    Created: {receipt.created_at}")
                        print(f"    File URL: {receipt.receipt_file_url}")
                        print(f"    File Path: {receipt.receipt_file_path}")
                        
                        # Check if donor_id matches
                        if receipt.donor_id != kuttu.id:
                            print(f"\n  ✗ ERROR: Receipt donor_id ({receipt.donor_id}) doesn't match Kuttu's ID ({kuttu.id})!")
                        else:
                            print(f"\n  ✓ Receipt donor_id matches Kuttu's ID")
                    else:
                        print(f"\n  ✗ ERROR: Receipt with ID {donation.receipt_id} not found in database!")
                else:
                    print(f"\n  ✗ ERROR: No receipt_id linked to this donation!")
                    print(f"  Reason: Receipt was not generated")
                    
                    # Check if donation is completed
                    if donation.status != DonationStatus.COMPLETED:
                        print(f"  >>> Donation status is '{donation.status}', not 'completed'")
                        print(f"  >>> Receipts are only generated for completed donations")
            
            print("-" * 80)
        
        if not found_2100:
            print(f"\n✗ No ₹2100 donation found!")
            print(f"\nFound donations with amounts:")
            for donation in donations:
                print(f"  - ₹{donation.amount} ({donation.status})")
        
        # Step 4: Check all receipts for Kuttu
        print("\nStep 4: Checking all receipts for Kuttu...")
        receipts = db.query(Receipt).filter(
            Receipt.donor_id == kuttu.id
        ).order_by(Receipt.created_at.desc()).all()
        
        print(f"✓ Found {len(receipts)} receipt(s) in database")
        
        if receipts:
            print("\nReceipt Summary:")
            for i, receipt in enumerate(receipts, 1):
                print(f"  {i}. ₹{receipt.amount} - {receipt.donation_date} - {receipt.transaction_id}")
        
        # Step 5: Summary
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Donor: {kuttu.name} ({kuttu.email})")
        print(f"Total Donations: {len(donations)}")
        print(f"Total Receipts: {len(receipts)}")
        print(f"₹2100 Donation Found: {'Yes' if found_2100 else 'No'}")
        
        if found_2100:
            donation_2100 = next((d for d in donations if d.amount == 2100), None)
            if donation_2100:
                print(f"\n₹2100 Donation Status: {donation_2100.status}")
                print(f"Receipt Linked: {'Yes' if donation_2100.receipt_id else 'No'}")
                
                if donation_2100.status != DonationStatus.COMPLETED:
                    print(f"\n⚠ ISSUE: Donation is not completed!")
                    print(f"  Current status: {donation_2100.status}")
                    print(f"  Receipts are only generated for completed donations")
                    print(f"\n  To fix: Update donation status to 'completed'")
                elif not donation_2100.receipt_id:
                    print(f"\n⚠ ISSUE: Donation is completed but no receipt generated!")
                    print(f"  Receipt should have been auto-generated")
                    print(f"\n  To fix: Manually generate receipt for transaction {donation_2100.transaction_id}")
                else:
                    receipt = db.query(Receipt).filter(
                        Receipt.id == donation_2100.receipt_id
                    ).first()
                    if not receipt:
                        print(f"\n⚠ ISSUE: Receipt ID exists but receipt not found in database!")
                        print(f"  Receipt ID: {donation_2100.receipt_id}")
                        print(f"\n  To fix: Regenerate receipt for transaction {donation_2100.transaction_id}")
                    else:
                        print(f"\n✓ Receipt exists and is properly linked")
                        print(f"  Receipt should appear in /receipts page")
        
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    try:
        check_kuttu_donation()
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
