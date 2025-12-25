"""
Quick script to verify a donor - ONE COMMAND
Usage: python quick_verify_donor.py +919876543210
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import encryption_helper


def quick_verify(identifier: str):
    """Quickly verify a donor by phone or email"""
    db: Session = SessionLocal()
    
    try:
        donor = None
        
        # Try as phone number first
        if identifier.startswith('+') or identifier.isdigit():
            phone_encrypted = encryption_helper.encrypt(identifier)
            donor = db.query(Donor).filter(
                Donor.phone_number_encrypted == phone_encrypted
            ).first()
        
        # Try as email if not found
        if not donor and '@' in identifier:
            email_encrypted = encryption_helper.encrypt(identifier)
            donor = db.query(Donor).filter(
                Donor.email_encrypted == email_encrypted
            ).first()
        
        if not donor:
            print(f"❌ Donor not found: {identifier}")
            return
        
        if donor.is_verified:
            print(f"✓ Already verified: {donor.name} ({donor.email})")
            return
        
        # Verify
        donor.is_verified = True
        donor.is_active = True
        db.commit()
        
        print(f"✓ VERIFIED: {donor.name}")
        print(f"  Email: {donor.email}")
        print(f"  Phone: {donor.phone_number}")
        print(f"  ✓ Ready to login!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python quick_verify_donor.py <phone_or_email>")
        print("Example: python quick_verify_donor.py +919876543210")
        print("Example: python quick_verify_donor.py test@example.com")
        sys.exit(1)
    
    quick_verify(sys.argv[1])
