#!/usr/bin/env python
"""
Debug script for donor login issues
Helps diagnose why login is failing
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import encryption_helper
from src.utils.auth import verify_password
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def list_all_donors(db: Session):
    """List all donors in the database"""
    donors = db.query(Donor).all()
    
    print("\n" + "="*70)
    print("ALL DONORS IN DATABASE")
    print("="*70)
    
    if not donors:
        print("No donors found in database!")
        return []
    
    for i, donor in enumerate(donors, 1):
        try:
            # Decrypt phone number
            phone = encryption_helper.decrypt(donor.phone_number_encrypted)
            email = encryption_helper.decrypt(donor.email_encrypted) if donor.email_encrypted else "N/A"
            
            print(f"\n{i}. Donor ID: {donor.id}")
            print(f"   Name: {donor.name}")
            print(f"   Phone: {phone}")
            print(f"   Email: {email}")
            print(f"   Is Active: {donor.is_active}")
            print(f"   Is Verified: {donor.is_verified}")
            print(f"   Has Password: {bool(donor.password_hash)}")
            print(f"   Created: {donor.created_at}")
        except Exception as e:
            print(f"\n{i}. Donor ID: {donor.id}")
            print(f"   Error decrypting data: {e}")
    
    print("\n" + "="*70)
    return donors


def test_login(db: Session, phone_number: str, password: str):
    """Test login with given credentials"""
    print("\n" + "="*70)
    print(f"TESTING LOGIN")
    print("="*70)
    print(f"Phone Number: {phone_number}")
    print(f"Password: {'*' * len(password)}")
    
    # Step 1: Encrypt phone number
    print("\nStep 1: Encrypting phone number...")
    try:
        phone_encrypted = encryption_helper.encrypt(phone_number)
        print(f"✓ Phone encrypted successfully")
    except Exception as e:
        print(f"✗ Error encrypting phone: {e}")
        return False
    
    # Step 2: Find donor
    print("\nStep 2: Searching for donor...")
    donor = db.query(Donor).filter(
        Donor.phone_number_encrypted == phone_encrypted
    ).first()
    
    if not donor:
        print(f"✗ No donor found with phone number: {phone_number}")
        print("\nTrying to find by partial match...")
        
        # Try to find any donor with similar phone
        all_donors = db.query(Donor).all()
        for d in all_donors:
            try:
                decrypted_phone = encryption_helper.decrypt(d.phone_number_encrypted)
                if phone_number in decrypted_phone or decrypted_phone in phone_number:
                    print(f"  Found similar: {decrypted_phone} (Donor: {d.name})")
            except:
                pass
        return False
    
    print(f"✓ Donor found: {donor.name} (ID: {donor.id})")
    
    # Step 3: Check if active
    print("\nStep 3: Checking if donor is active...")
    if not donor.is_active:
        print(f"✗ Donor account is not active")
        return False
    print(f"✓ Donor is active")
    
    # Step 4: Check if verified
    print("\nStep 4: Checking if donor is verified...")
    if not donor.is_verified:
        print(f"✗ Donor account is not verified")
        print(f"   Please verify the account first")
        return False
    print(f"✓ Donor is verified")
    
    # Step 5: Verify password
    print("\nStep 5: Verifying password...")
    if not donor.password_hash:
        print(f"✗ No password hash found for donor")
        return False
    
    if not verify_password(password, donor.password_hash):
        print(f"✗ Password does not match")
        return False
    print(f"✓ Password verified")
    
    print("\n" + "="*70)
    print("✓ LOGIN WOULD SUCCEED")
    print("="*70)
    return True


def verify_donor_account(db: Session, phone_number: str):
    """Manually verify a donor account"""
    print(f"\nVerifying donor account for: {phone_number}")
    
    phone_encrypted = encryption_helper.encrypt(phone_number)
    donor = db.query(Donor).filter(
        Donor.phone_number_encrypted == phone_encrypted
    ).first()
    
    if not donor:
        print(f"✗ Donor not found")
        return False
    
    donor.is_verified = True
    db.commit()
    print(f"✓ Donor {donor.name} is now verified")
    return True


def main():
    db = SessionLocal()
    
    try:
        if len(sys.argv) == 1:
            # No arguments - list all donors
            list_all_donors(db)
            print("\nUsage:")
            print("  python debug_login.py list                    # List all donors")
            print("  python debug_login.py test <phone> <password> # Test login")
            print("  python debug_login.py verify <phone>          # Verify account")
        
        elif sys.argv[1] == 'list':
            list_all_donors(db)
        
        elif sys.argv[1] == 'test':
            if len(sys.argv) < 4:
                print("Usage: python debug_login.py test <phone_number> <password>")
                sys.exit(1)
            
            phone = sys.argv[2]
            password = sys.argv[3]
            
            # First list all donors
            list_all_donors(db)
            
            # Then test login
            success = test_login(db, phone, password)
            sys.exit(0 if success else 1)
        
        elif sys.argv[1] == 'verify':
            if len(sys.argv) < 3:
                print("Usage: python debug_login.py verify <phone_number>")
                sys.exit(1)
            
            phone = sys.argv[2]
            success = verify_donor_account(db, phone)
            sys.exit(0 if success else 1)
        
        else:
            print(f"Unknown command: {sys.argv[1]}")
            print("Available commands: list, test, verify")
            sys.exit(1)
    
    finally:
        db.close()


if __name__ == '__main__':
    main()
