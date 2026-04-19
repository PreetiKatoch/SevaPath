"""
Quick script to check donor verification status
Usage: python quick_check_donor_status.py +919535610001
"""
import sys
from src.database import SessionLocal
from src.models.donor import Donor


def check_donor_status(phone_number: str):
    """Check donor verification status by phone number"""
    db = SessionLocal()
    
    try:
        all_donors = db.query(Donor).all()
        
        for donor in all_donors:
            try:
                if donor.phone_number == phone_number:
                    print(f"\n{'='*60}")
                    print(f"Donor Status for: {phone_number}")
                    print(f"{'='*60}")
                    print(f"  ID: {donor.id}")
                    print(f"  Name: {donor.name}")
                    print(f"  Email: {donor.email}")
                    print(f"  Phone: {donor.phone_number}")
                    print(f"  is_verified: {donor.is_verified} {'✓' if donor.is_verified else '✗'}")
                    print(f"  is_active: {donor.is_active} {'✓' if donor.is_active else '✗'}")
                    print(f"  Created: {donor.created_at}")
                    print(f"  Updated: {donor.updated_at}")
                    print(f"{'='*60}")
                    
                    if donor.is_verified and donor.is_active:
                        print(f"\n✓ This donor can login successfully!")
                    else:
                        print(f"\n✗ This donor CANNOT login:")
                        if not donor.is_verified:
                            print(f"  - Account not verified")
                        if not donor.is_active:
                            print(f"  - Account not active")
                    
                    return True
            except Exception as e:
                continue
        
        print(f"\n✗ Donor not found with phone: {phone_number}")
        return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python quick_check_donor_status.py <phone_number>")
        print("Example: python quick_check_donor_status.py +919535610001")
        sys.exit(1)
    
    phone = sys.argv[1]
    check_donor_status(phone)
