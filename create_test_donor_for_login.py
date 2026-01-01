"""
Create a test donor for SevaPath login testing

This script creates a verified donor account that can be used to test
the SevaPath mobile app login functionality.

Usage:
    python create_test_donor_for_login.py
"""

from src.database import SessionLocal
from src.models.donor import Donor
from src.utils.security import hash_password
import uuid

def create_test_donor():
    """Create a test donor account"""
    db = SessionLocal()
    
    try:
        # Check if donor already exists
        existing_donor = db.query(Donor).filter(
            Donor.phone_number == "+1234567890"
        ).first()
        
        if existing_donor:
            print("✅ Test donor already exists!")
            print(f"   Phone: {existing_donor.phone_number}")
            print(f"   Name: {existing_donor.full_name}")
            print(f"   Verified: {existing_donor.is_verified}")
            
            if not existing_donor.is_verified:
                existing_donor.is_verified = True
                db.commit()
                print("   ✅ Donor verified!")
            
            return
        
        # Create new donor
        donor = Donor(
            id=str(uuid.uuid4()),
            phone_number="+1234567890",
            password_hash=hash_password("Test1234"),
            email="test@example.com",
            full_name="Test User",
            is_verified=True,  # Pre-verified for testing
            is_active=True
        )
        
        db.add(donor)
        db.commit()
        
        print("=" * 60)
        print("✅ Test donor created successfully!")
        print("=" * 60)
        print()
        print("Login Credentials:")
        print(f"  Phone Number: {donor.phone_number}")
        print(f"  Password: Test1234")
        print()
        print("You can now login to SevaPath with these credentials!")
        print()
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating test donor: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_test_donor()
