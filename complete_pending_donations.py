"""Complete pending donations and generate receipts for any donor"""
import sys
from datetime import datetime
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.donation import Donation, DonationStatus
from src.services.receipt_service import ReceiptService


def find_donor(db, search_term):
    """Find donor by email, phone, or name"""
    all_donors = db.query(Donor).all()
    
    for donor in all_donors:
        try:
            # Search in email
            if search_term.lower() in donor.email.lower():
                return donor
            # Search in phone
            if search_term in donor.phone_number:
                return donor
            # Search in name
            if search_term.lower() in donor.name.lower():
                return donor
        except:
            continue
    
    return None


def complete_pending_donations(donor_email_or_id=None, donation_id=None, all_pending=False):
    """
    Complete pending donations and generate receipts
    
    Args:
        donor_email_or_id: Email, phone, name, or donor ID to find specific donor
        donation_id: Specific donation ID to complete
        all_pending: If True, complete all pending donations (admin use)
    """
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("COMPLETE PENDING DONATIONS")
        print("=" * 80)
        print()
        
        donations_to_complete = []
        donor_info = None
        
        # Mode 1: Complete specific donation by ID
        if donation_id:
            print(f"Mode: Complete specific donation {donation_id}")
            donation = db.query(Donation).filter(Donation.id == donation_id).first()
            
            if not donation:
                print(f"✗ Donation {donation_id} not found!")
                return False
            
            if donation.status != DonationStatus.PENDING:
                print(f"✗ Donation is already {donation.status}, not PENDING")
                return False
            
            donations_to_complete = [donation]
            
            # Get donor info
            donor = db.query(Donor).filter(Donor.id == donation.donor_id).first()
            if donor:
                donor_info = f"{donor.name} ({donor.email})"
        
        # Mode 2: Complete all pending for specific donor
        elif donor_email_or_id:
            print(f"Mode: Complete pending donations for donor '{donor_email_or_id}'")
            
            # Try to find donor
            donor = find_donor(db, donor_email_or_id)
            
            if not donor:
                # Maybe it's a donor ID
                donor = db.query(Donor).filter(Donor.id == donor_email_or_id).first()
            
            if not donor:
                print(f"✗ Donor not found with search term: {donor_email_or_id}")
                print("\nTip: Try searching by:")
                print("  - Email: kuttu@gmail.com")
                print("  - Phone: +919876543210")
                print("  - Name: kuttu")
                print("  - Donor ID: dd6230dd-333c-4404-8ad6-5437187a2eeb")
                return False
            
            print(f"✓ Found donor: {donor.name} ({donor.email})")
            donor_info = f"{donor.name} ({donor.email})"
            
            # Get pending donations for this donor
            donations_to_complete = db.query(Donation).filter(
                Donation.donor_id == donor.id,
                Donation.status == DonationStatus.PENDING
            ).all()
        
        # Mode 3: Complete ALL pending donations (admin mode)
        elif all_pending:
            print("Mode: Complete ALL pending donations (ADMIN MODE)")
            confirm = input("\n⚠ WARNING: This will complete ALL pending donations in the system.\n"
                          "Are you sure? Type 'YES' to confirm: ")
            
            if confirm != "YES":
                print("Cancelled.")
                return False
            
            donations_to_complete = db.query(Donation).filter(
                Donation.status == DonationStatus.PENDING
            ).all()
            donor_info = "Multiple donors"
        
        else:
            print("✗ No search criteria provided!")
            print("\nUsage:")
            print("  python complete_pending_donations.py --email kuttu@gmail.com")
            print("  python complete_pending_donations.py --donor-id <donor_id>")
            print("  python complete_pending_donations.py --donation-id <donation_id>")
            print("  python complete_pending_donations.py --all")
            return False
        
        # Check if any donations found
        if not donations_to_complete:
            print(f"\n✓ No pending donations found")
            return True
        
        print(f"\n✓ Found {len(donations_to_complete)} pending donation(s)")
        print()
        
        # Complete each donation and generate receipt
        receipt_service = ReceiptService(db)
        completed_count = 0
        failed_count = 0
        
        for donation in donations_to_complete:
            print(f"Processing donation:")
            print(f"  ID: {donation.id}")
            print(f"  Amount: ₹{donation.amount}")
            print(f"  Transaction ID: {donation.transaction_id}")
            print(f"  Current Status: {donation.status}")
            
            try:
                # Update to COMPLETED
                donation.status = DonationStatus.COMPLETED
                donation.completed_at = datetime.utcnow()
                db.commit()
                print(f"  ✓ Status updated to COMPLETED")
                
                # Generate receipt
                try:
                    receipt = receipt_service.generate_receipt(
                        transaction_id=donation.transaction_id,
                        language="en"
                    )
                    print(f"  ✓ Receipt generated: {receipt.id}")
                    print(f"     Amount: ₹{receipt.amount}")
                    print(f"     Date: {receipt.donation_date}")
                    print(f"     Financial Year: {receipt.financial_year}")
                    completed_count += 1
                except Exception as e:
                    print(f"  ✗ Receipt generation failed: {e}")
                    failed_count += 1
                    
            except Exception as e:
                print(f"  ✗ Failed to complete donation: {e}")
                db.rollback()
                failed_count += 1
            
            print()
        
        # Summary
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Donor: {donor_info}")
        print(f"Total Processed: {len(donations_to_complete)}")
        print(f"Successfully Completed: {completed_count}")
        print(f"Failed: {failed_count}")
        
        if completed_count > 0:
            print("\n✓ Donations completed and receipts generated!")
            print("\nDonors can now:")
            print("  1. Login at http://localhost:8000/login")
            print("  2. View receipts at http://localhost:8000/receipts")
            print("  3. View dashboard at http://localhost:8000/dashboard")
        
        print("=" * 80)
        
        return failed_count == 0
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


def main():
    """Main function with command line argument parsing"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Complete pending donations and generate receipts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Complete pending donations for specific donor by email
  python complete_pending_donations.py --email kuttu@gmail.com
  
  # Complete pending donations for specific donor by phone
  python complete_pending_donations.py --phone +919876543210
  
  # Complete pending donations for specific donor by name
  python complete_pending_donations.py --name kuttu
  
  # Complete pending donations for specific donor by ID
  python complete_pending_donations.py --donor-id dd6230dd-333c-4404-8ad6-5437187a2eeb
  
  # Complete specific donation by donation ID
  python complete_pending_donations.py --donation-id fa8445ed-39bd-48fe-ac49-c9b79f752ac8
  
  # Complete ALL pending donations (admin mode)
  python complete_pending_donations.py --all
  
  # Interactive mode (no arguments)
  python complete_pending_donations.py
        """
    )
    
    parser.add_argument('--email', help='Donor email address')
    parser.add_argument('--phone', help='Donor phone number')
    parser.add_argument('--name', help='Donor name')
    parser.add_argument('--donor-id', help='Donor ID')
    parser.add_argument('--donation-id', help='Specific donation ID to complete')
    parser.add_argument('--all', action='store_true', help='Complete ALL pending donations (admin mode)')
    
    args = parser.parse_args()
    
    # Determine search term
    search_term = args.email or args.phone or args.name or args.donor_id
    
    # If no arguments, run interactive mode
    if not search_term and not args.donation_id and not args.all:
        print("=" * 80)
        print("COMPLETE PENDING DONATIONS - Interactive Mode")
        print("=" * 80)
        print()
        print("Choose an option:")
        print("  1. Complete donations for specific donor (by email/phone/name)")
        print("  2. Complete specific donation (by donation ID)")
        print("  3. Complete ALL pending donations (admin mode)")
        print("  4. Exit")
        print()
        
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == "1":
            search_term = input("\nEnter donor email, phone, name, or ID: ").strip()
            if not search_term:
                print("No search term provided. Exiting.")
                sys.exit(1)
            success = complete_pending_donations(donor_email_or_id=search_term)
        elif choice == "2":
            donation_id = input("\nEnter donation ID: ").strip()
            if not donation_id:
                print("No donation ID provided. Exiting.")
                sys.exit(1)
            success = complete_pending_donations(donation_id=donation_id)
        elif choice == "3":
            success = complete_pending_donations(all_pending=True)
        else:
            print("Exiting.")
            sys.exit(0)
    else:
        # Command line mode
        success = complete_pending_donations(
            donor_email_or_id=search_term,
            donation_id=args.donation_id,
            all_pending=args.all
        )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
