#!/usr/bin/env python
"""
Quick script to verify donor accounts
"""
import sys
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import encryption_helper


def verify_donor_by_name(name: str):
    """Verify a donor by name"""
    db = SessionLocal()
    try:
        donor = db.query(Donor).filter(Donor.name == name).first()
        
        if not donor:
            print(f"✗ Donor '{name}' not found")
            return False
        
        if donor.is_verified:
            print(f"✓ Donor '{name}' is already verified")
            return True
        
        donor.is_verified = True
        db.commit()
        
        print(f"✓ Donor '{name}' has been verified")
        print(f"  ID: {donor.id}")
        print(f"  Active: {donor.is_active}")
        print(f"  Verified: {donor.is_verified}")
        
        # Try to decrypt and show phone
        try:
            phone = encryption_helper.decrypt(donor.phone_number_encrypted)
            print(f"  Phone: {phone}")
        except:
            print(f"  Phone: [encrypted]")
        
        return True
    
    finally:
        db.close()


def verify_all_donors():
    """Verify all unverified donors"""
    db = SessionLocal()
    try:
        unverified = db.query(Donor).filter(Donor.is_verified == False).all()
        
        if not unverified:
            print("✓ All donors are already verified")
            return
        
        print(f"Found {len(unverified)} unverified donors:")
        
        for donor in unverified:
            donor.is_verified = True
            print(f"  ✓ Verified: {donor.name}")
        
        db.commit()
        print(f"\n✓ Verified {len(unverified)} donors")
    
    finally:
        db.close()


def list_donors():
    """List all donors with their verification status"""
    db = SessionLocal()
    try:
        donors = db.query(Donor).all()
        
        print(f"\nTotal donors: {len(donors)}\n")
        
        for i, donor in enumerate(donors, 1):
            status = "✓" if donor.is_verified else "✗"
            active = "Active" if donor.is_active else "Inactive"
            
            print(f"{i}. {status} {donor.name}")
            print(f"   ID: {donor.id}")
            print(f"   Status: {active}, Verified: {donor.is_verified}")
            
            try:
                phone = encryption_helper.decrypt(donor.phone_number_encrypted)
                print(f"   Phone: {phone}")
            except:
                print(f"   Phone: [encrypted]")
            
            print()
    
    finally:
        db.close()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python verify_donor.py list           # List all donors")
        print("  python verify_donor.py all            # Verify all donors")
        print("  python verify_donor.py <name>         # Verify specific donor")
        print("\nExample:")
        print("  python verify_donor.py cuckoo")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'list':
        list_donors()
    elif command == 'all':
        verify_all_donors()
    else:
        # Treat as donor name
        verify_donor_by_name(command)
