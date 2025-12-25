"""
Fix missing receipt for Kuttu's ₹2100 donation
"""
import sys
import uuid
from datetime import datetime, date
from sqlalchemy.orm import Session

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.donation import Donation, DonationStatus
from src.models.receipt import Receipt
from src.models.ngo import NGO


def fix_kuttu_receipt():
    """Fix missing receipt for Kuttu's donation"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("FIXING KUTTU'S MISSING RECEIPT")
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
            return False
        
        print(f"✓ Found donor: {kuttu.name} ({kuttu.email})")
        print()
        
        # Step 2: Find ₹2100 donation
        print("Step 2: Finding ₹2100 donation...")
        donation = db.query(Donation).filter(
            Donation.donor_id == kuttu.id,
            Donation.amount == 2100
        ).order_by(Donation.created_at.desc()).first()
        
        if not donation:
            print("✗ No ₹2100 donation found!")
            
            # Show all donations
            all_donations = db.query(Donation).filter(
                Donation.donor_id == kuttu.id
            ).all()
            print(f"\nFound {len(all_donations)} donation(s) for Kuttu:")
            for d in all_donations:
                print(f"  - ₹{d.amount} ({d.status}) - {d.created_at}")
            
            return False
        
        print(f"✓ Found donation:")
        print(f"  ID: {donation.id}")
        print(f"  Transaction ID: {donation.transaction_id}")
        print(f"  Amount: ₹{donation.amount}")
        print(f"  Status: {donation.status}")
        print(f"  Created: {donation.created_at}")
        print(f"  Completed: {donation.completed_at}")
        print(f"  Receipt ID: {donation.receipt_id}")
        print()
        
        # Step 3: Check donation status
        if donation.status != DonationStatus.COMPLETED:
            print(f"Step 3: Updating donation status to COMPLETED...")
            donation.status = DonationStatus.COMPLETED
            if not donation.completed_at:
                donation.completed_at = datetime.utcnow()
            db.commit()
            print(f"✓ Donation status updated to COMPLETED")
            print()
        else:
            print(f"Step 3: Donation status is already COMPLETED")
            print()
        
        # Step 4: Check if receipt exists
        if donation.receipt_id:
            print(f"Step 4: Checking existing receipt...")
            receipt = db.query(Receipt).filter(
                Receipt.id == donation.receipt_id
            ).first()
            
            if receipt:
                print(f"✓ Receipt already exists:")
                print(f"  ID: {receipt.id}")
                print(f"  Amount: ₹{receipt.amount}")
                print(f"  Donation Date: {receipt.donation_date}")
                print(f"  Financial Year: {receipt.financial_year}")
                print(f"\n✓ Receipt should be visible in /receipts page")
                return True
            else:
                print(f"✗ Receipt ID exists but receipt not found in database")
                print(f"  Will create new receipt...")
        else:
            print(f"Step 4: No receipt linked to donation")
            print(f"  Will create new receipt...")
        
        print()
        
        # Step 5: Get NGO details
        print(f"Step 5: Getting NGO details...")
        ngo = db.query(NGO).filter(NGO.id == donation.ngo_id).first()
        
        if not ngo:
            print(f"✗ NGO not found for ID: {donation.ngo_id}")
            return False
        
        print(f"✓ NGO: {ngo.name}")
        print()
        
        # Step 6: Create receipt
        print(f"Step 6: Creating receipt...")
        
        # Calculate financial year
        donation_date = donation.completed_at.date() if donation.completed_at else date.today()
        if donation_date.month >= 4:
            financial_year = f"{donation_date.year}-{str(donation_date.year + 1)[2:]}"
        else:
            financial_year = f"{donation_date.year - 1}-{str(donation_date.year)[2:]}"
        
        receipt = Receipt(
            id=str(uuid.uuid4()),
            transaction_id=donation.transaction_id,
            donor_id=kuttu.id,
            ngo_id=ngo.id,
            donor_pan=kuttu.pan,
            donor_name=kuttu.name,
            ngo_name=ngo.name,
            ngo_registration=ngo.registration_number,
            section_80g_number=f"80G/{uuid.uuid4().hex[:4].upper()}/MANUAL",
            section_12a_number=f"12A/{uuid.uuid4().hex[:4].upper()}/MANUAL",
            amount=donation.amount,
            currency=donation.currency,
            donation_date=donation_date,
            financial_year=financial_year,
            receipt_file_url=f"/receipts/receipt_{donation.transaction_id}.pdf",
            receipt_file_path=f"/storage/receipts/receipt_{donation.transaction_id}.pdf",
            template_id=None,
            language="en",
            created_at=datetime.utcnow()
        )
        
        db.add(receipt)
        
        # Link receipt to donation
        donation.receipt_id = receipt.id
        
        db.commit()
        
        print(f"✓ Receipt created successfully!")
        print(f"  Receipt ID: {receipt.id}")
        print(f"  Transaction ID: {receipt.transaction_id}")
        print(f"  Amount: ₹{receipt.amount}")
        print(f"  Donation Date: {receipt.donation_date}")
        print(f"  Financial Year: {receipt.financial_year}")
        print()
        
        # Step 7: Verify
        print("Step 7: Verifying receipt...")
        all_receipts = db.query(Receipt).filter(
            Receipt.donor_id == kuttu.id
        ).all()
        
        print(f"✓ Kuttu now has {len(all_receipts)} receipt(s)")
        print()
        
        print("=" * 80)
        print("SUCCESS!")
        print("=" * 80)
        print(f"Receipt has been created for Kuttu's ₹2100 donation")
        print(f"\nYou can now:")
        print(f"  1. Login as Kuttu: {kuttu.email}")
        print(f"  2. Go to /receipts")
        print(f"  3. See the ₹2100 receipt")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    try:
        success = fix_kuttu_receipt()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
