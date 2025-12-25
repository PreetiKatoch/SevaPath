"""
Fix donor encryption issues
Re-encrypt all donor phone numbers to ensure consistency
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import encryption_helper


def diagnose_encryption_issue(phone_number: str):
    """Diagnose encryption issues for a specific phone number"""
    db: Session = SessionLocal()
    
    print("=" * 80)
    print(f"Diagnosing Encryption for: {phone_number}")
    print("=" * 80)
    
    try:
        # Test encryption
        print(f"\n1. Testing encryption...")
        encrypted = encryption_helper.encrypt(phone_number)
        print(f"   Encrypted: {encrypted[:50]}...")
        
        decrypted = encryption_helper.decrypt(encrypted)
        print(f"   Decrypted: {decrypted}")
        
        if decrypted == phone_number:
            print(f"   ✓ Encryption/Decryption working correctly")
        else:
            print(f"   ❌ Encryption/Decryption MISMATCH!")
            return False
        
        # Search for donor
        print(f"\n2. Searching for donor...")
        donor = db.query(Donor).filter(
            Donor.phone_number_encrypted == encrypted
        ).first()
        
        if donor:
            print(f"   ✓ Found donor: {donor.name} (ID: {donor.id})")
            print(f"   Phone (decrypted): {donor.phone_number}")
            print(f"   Phone (encrypted): {donor.phone_number_encrypted[:50]}...")
            
            # Verify the stored encryption matches
            if donor.phone_number_encrypted == encrypted:
                print(f"   ✓ Stored encryption matches search encryption")
            else:
                print(f"   ❌ Stored encryption DOES NOT match search encryption")
                print(f"   This is the problem!")
                return False
        else:
            print(f"   ❌ Donor not found with encrypted phone")
            
            # Try to find by decrypting all
            print(f"\n3. Searching all donors by decrypting...")
            all_donors = db.query(Donor).all()
            found = False
            
            for d in all_donors:
                try:
                    decrypted_phone = d.phone_number
                    if decrypted_phone == phone_number:
                        print(f"   ✓ Found donor by decryption: {d.name}")
                        print(f"   Stored encrypted: {d.phone_number_encrypted[:50]}...")
                        print(f"   Expected encrypted: {encrypted[:50]}...")
                        print(f"   ❌ ENCRYPTION MISMATCH - This is the problem!")
                        found = True
                        break
                except Exception as e:
                    continue
            
            if not found:
                print(f"   ❌ Donor not found at all")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def fix_all_donor_encryption():
    """Re-encrypt all donor phone numbers to fix any inconsistencies"""
    db: Session = SessionLocal()
    
    print("=" * 80)
    print("Fixing Donor Phone Number Encryption")
    print("=" * 80)
    
    try:
        donors = db.query(Donor).all()
        print(f"\nFound {len(donors)} donors")
        
        if not donors:
            print("No donors to fix")
            return
        
        print("\nRe-encrypting phone numbers...")
        
        fixed_count = 0
        for donor in donors:
            try:
                # Get current decrypted phone
                current_phone = donor.phone_number
                
                # Re-encrypt using property setter
                donor.phone_number = current_phone
                
                print(f"  ✓ Fixed: {donor.name} - {current_phone}")
                fixed_count += 1
                
            except Exception as e:
                print(f"  ❌ Failed to fix {donor.name}: {e}")
        
        # Commit all changes
        db.commit()
        
        print(f"\n✓ Fixed {fixed_count} donors")
        print("\nVerifying fixes...")
        
        # Verify each donor can be found
        for donor in donors:
            phone = donor.phone_number
            encrypted = encryption_helper.encrypt(phone)
            
            found = db.query(Donor).filter(
                Donor.phone_number_encrypted == encrypted
            ).first()
            
            if found and found.id == donor.id:
                print(f"  ✓ {phone} - Can be found")
            else:
                print(f"  ❌ {phone} - STILL CANNOT BE FOUND!")
        
        print("\n" + "=" * 80)
        print("Fix complete! Try logging in again.")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


def list_all_donors_with_encryption():
    """List all donors with encryption details"""
    db: Session = SessionLocal()
    
    print("=" * 80)
    print("All Donors with Encryption Details")
    print("=" * 80)
    
    try:
        donors = db.query(Donor).all()
        
        if not donors:
            print("\nNo donors found")
            return
        
        for i, donor in enumerate(donors, 1):
            print(f"\n{i}. {donor.name}")
            print(f"   ID: {donor.id}")
            print(f"   Phone (decrypted): {donor.phone_number}")
            print(f"   Phone (encrypted): {donor.phone_number_encrypted[:50]}...")
            print(f"   Verified: {donor.is_verified}, Active: {donor.is_active}")
            
            # Test if it can be found
            encrypted = encryption_helper.encrypt(donor.phone_number)
            found = db.query(Donor).filter(
                Donor.phone_number_encrypted == encrypted
            ).first()
            
            if found and found.id == donor.id:
                print(f"   Search: ✓ Can be found by encrypted phone")
            else:
                print(f"   Search: ❌ CANNOT be found by encrypted phone")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python fix_donor_encryption.py --diagnose <phone_number>")
        print("  python fix_donor_encryption.py --fix")
        print("  python fix_donor_encryption.py --list")
        print("\nExamples:")
        print("  python fix_donor_encryption.py --diagnose +919535681818")
        print("  python fix_donor_encryption.py --fix")
        print("  python fix_donor_encryption.py --list")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "--diagnose":
        if len(sys.argv) < 3:
            print("Error: Phone number required for --diagnose")
            sys.exit(1)
        phone = sys.argv[2]
        diagnose_encryption_issue(phone)
    elif command == "--fix":
        response = input("This will re-encrypt all donor phone numbers. Continue? (yes/no): ")
        if response.lower() == "yes":
            fix_all_donor_encryption()
        else:
            print("Cancelled")
    elif command == "--list":
        list_all_donors_with_encryption()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
