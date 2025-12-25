"""
Create a test donor account directly in database
For quick testing purposes
"""
import sys
import uuid
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor, LanguageEnum
from src.models.base import encryption_helper
from src.utils.auth import hash_password
from datetime import datetime


def create_test_donor(
    phone: str = "+919535680808",
    email: str = "test@example.com",
    password: str = "password123",
    name: str = "Test Donor"
):
    """Create a test donor account"""
    db: Session = SessionLocal()
    
    try:
        # Check if donor already exists
        phone_encrypted = encryption_helper.encrypt(phone)
        existing = db.query(Donor).filter(
            Donor.phone_number_encrypted == phone_encrypted
        ).first()
        
        if existing:
            print(f"❌ Donor already exists with phone: {phone}")
            print(f"   ID: {existing.id}")
            print(f"   Name: {existing.name}")
            print(f"   Verified: {existing.is_verified}")
            return False
        
        # Create new donor
        donor_id = str(uuid.uuid4())
        
        donor = Donor(
            id=donor_id,
            pan_encrypted=encryption_helper.encrypt("ABCDE1234F"),
            aadhaar_encrypted=encryption_helper.encrypt("123456789012"),
            name=name,
            email_encrypted=encryption_helper.encrypt(email),
            phone_number_encrypted=phone_encrypted,
            password_hash=hash_password(password),
            address="Test Address, Test City",
            preferred_language=LanguageEnum.ENGLISH,
            share_contact_with_ngos=False,
            share_contact_with_third_parties=False,
            allow_marketing_communications=False,
            is_active=True,
            is_verified=True,  # Auto-verify for testing
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(donor)
        db.commit()
        db.refresh(donor)
        
        print(f"✓ Test donor created successfully!")
        print(f"\n  Login Credentials:")
        print(f"  ==================")
        print(f"  Phone: {phone}")
        print(f"  Password: {password}")
        print(f"\n  Donor Details:")
        print(f"  ==============")
        print(f"  ID: {donor.id}")
        print(f"  Name: {name}")
        print(f"  Email: {email}")
        print(f"  PAN: ABCDE1234F")
        print(f"  Aadhaar: 123456789012")
        print(f"  Verified: ✓ Yes")
        print(f"  Active: ✓ Yes")
        print(f"\n✓ Ready to login at: http://localhost:8000/login")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating donor: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 80)
    print("Create Test Donor Account")
    print("=" * 80)
    print()
    
    if len(sys.argv) > 1:
        # Custom phone number
        phone = sys.argv[1]
        password = sys.argv[2] if len(sys.argv) > 2 else "password123"
        email = sys.argv[3] if len(sys.argv) > 3 else f"test{phone[-4:]}@example.com"
        name = sys.argv[4] if len(sys.argv) > 4 else "Test Donor"
        
        create_test_donor(phone, email, password, name)
    else:
        # Default test donor
        print("Creating default test donor...")
        print("Usage: python create_test_donor.py <phone> [password] [email] [name]")
        print()
        
        create_test_donor()
