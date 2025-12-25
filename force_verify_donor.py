"""
Force verify a donor account for testing purposes
Bypasses OTP verification - USE ONLY FOR DEVELOPMENT/TESTING
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal, engine
from src.models.donor import Donor
from src.models.base import encryption_helper


def force_verify_donor(phone_number: str = None, email: str = None):
    """
    Force verify a donor account by phone number or email
    
    Args:
        phone_number: Donor's phone number
        email: Donor's email address
    """
    db: Session = SessionLocal()
    
    try:
        donor = None
        
        # Find donor by phone number
        # Note: Phone is encrypted, so we need to check all donors
        if phone_number:
            all_donors = db.query(Donor).all()
            for d in all_donors:
                try:
                    if d.phone_number == phone_number:
                        donor = d
                        break
                except Exception:
                    continue
        
        # Find donor by email if not found by phone
        # Note: Email is encrypted, so we need to check all donors
        if not donor and email:
            all_donors = db.query(Donor).all()
            for d in all_donors:
                try:
                    if d.email.lower() == email.lower():
                        donor = d
                        break
                except Exception:
                    continue
        
        if not donor:
            print(f"❌ Donor not found!")
            if phone_number:
                print(f"   Phone: {phone_number}")
            if email:
                print(f"   Email: {email}")
            return False
        
        # Check if already verified
        if donor.is_verified:
            print(f"✓ Donor already verified!")
            print(f"  ID: {donor.id}")
            print(f"  Name: {donor.name}")
            print(f"  Email: {donor.email}")
            print(f"  Phone: {donor.phone_number}")
            return True
        
        # Force verify
        donor.is_verified = True
        donor.is_active = True
        db.commit()
        
        print(f"✓ Donor verified successfully!")
        print(f"  ID: {donor.id}")
        print(f"  Name: {donor.name}")
        print(f"  Email: {donor.email}")
        print(f"  Phone: {donor.phone_number}")
        print(f"\n✓ You can now login with this account")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def list_unverified_donors():
    """List all unverified donors"""
    db: Session = SessionLocal()
    
    try:
        donors = db.query(Donor).filter(Donor.is_verified == False).all()
        
        if not donors:
            print("No unverified donors found.")
            return
        
        print(f"\nUnverified Donors ({len(donors)}):")
        print("=" * 80)
        
        for donor in donors:
            print(f"ID: {donor.id}")
            print(f"Name: {donor.name}")
            print(f"Email: {donor.email}")
            print(f"Phone: {donor.phone_number}")
            print(f"Created: {donor.created_at}")
            print("-" * 80)
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()


def verify_all_donors():
    """Verify all unverified donors (bulk operation)"""
    db: Session = SessionLocal()
    
    try:
        donors = db.query(Donor).filter(Donor.is_verified == False).all()
        
        if not donors:
            print("No unverified donors found.")
            return
        
        count = 0
        for donor in donors:
            donor.is_verified = True
            donor.is_active = True
            count += 1
        
        db.commit()
        
        print(f"✓ Verified {count} donor(s) successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main function with interactive menu"""
    print("=" * 80)
    print("Force Verify Donor - Testing Tool")
    print("=" * 80)
    print("\nWARNING: This tool bypasses OTP verification.")
    print("USE ONLY FOR DEVELOPMENT/TESTING!\n")
    
    if len(sys.argv) > 1:
        # Command line mode
        if sys.argv[1] == "--list":
            list_unverified_donors()
        elif sys.argv[1] == "--all":
            verify_all_donors()
        elif sys.argv[1] == "--phone" and len(sys.argv) > 2:
            force_verify_donor(phone_number=sys.argv[2])
        elif sys.argv[1] == "--email" and len(sys.argv) > 2:
            force_verify_donor(email=sys.argv[2])
        else:
            print("Usage:")
            print("  python force_verify_donor.py --list              # List unverified donors")
            print("  python force_verify_donor.py --all               # Verify all donors")
            print("  python force_verify_donor.py --phone +91XXXXXX   # Verify by phone")
            print("  python force_verify_donor.py --email test@ex.com # Verify by email")
    else:
        # Interactive mode
        print("Options:")
        print("1. List unverified donors")
        print("2. Verify donor by phone number")
        print("3. Verify donor by email")
        print("4. Verify all unverified donors")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            list_unverified_donors()
        elif choice == "2":
            phone = input("Enter phone number (e.g., +919876543210): ").strip()
            force_verify_donor(phone_number=phone)
        elif choice == "3":
            email = input("Enter email address: ").strip()
            force_verify_donor(email=email)
        elif choice == "4":
            confirm = input("Verify ALL unverified donors? (yes/no): ").strip().lower()
            if confirm == "yes":
                verify_all_donors()
            else:
                print("Cancelled.")
        elif choice == "5":
            print("Exiting...")
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()
