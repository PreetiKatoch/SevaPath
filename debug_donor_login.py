"""
Debug donor login issues
Check if donor exists, is verified, and test password
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import encryption_helper
from src.utils.auth import verify_password


def debug_donor_login(phone_number: str, password: str = None):
    """Debug donor login issues"""
    db: Session = SessionLocal()
    
    print("=" * 80)
    print(f"Debugging Donor Login: {phone_number}")
    print("=" * 80)
    
    try:
        # Find donor by phone - decrypt and compare
        print(f"\n1. Searching for donor with phone: {phone_number}")
        all_donors = db.query(Donor).all()
        
        donor = None
        for d in all_donors:
            try:
                if d.phone_number == phone_number:
                    donor = d
                    break
            except Exception:
                continue
        
        if not donor:
            print(f"❌ DONOR NOT FOUND!")
            print(f"\nPossible reasons:")
            print(f"  - Phone number not registered")
            print(f"  - Phone number format mismatch")
            print(f"  - Encryption issue")
            
            # Try to find similar donors
            print(f"\n2. Searching for all donors...")
            all_donors = db.query(Donor).all()
            print(f"   Total donors in database: {len(all_donors)}")
            
            if all_donors:
                print(f"\n   Registered phone numbers:")
                for d in all_donors[:10]:  # Show first 10
                    print(f"   - {d.phone_number} (ID: {d.id[:8]}...)")
            
            return False
        
        print(f"✓ Donor found!")
        print(f"\n2. Donor Details:")
        print(f"   ID: {donor.id}")
        print(f"   Name: {donor.name}")
        print(f"   Email: {donor.email}")
        print(f"   Phone: {donor.phone_number}")
        print(f"   Is Active: {donor.is_active}")
        print(f"   Is Verified: {donor.is_verified}")
        print(f"   Created: {donor.created_at}")
        
        # Check verification status
        print(f"\n3. Verification Status:")
        if not donor.is_verified:
            print(f"   ❌ NOT VERIFIED")
            print(f"   → Run: python quick_verify_donor.py {phone_number}")
        else:
            print(f"   ✓ Verified")
        
        if not donor.is_active:
            print(f"   ❌ NOT ACTIVE")
        else:
            print(f"   ✓ Active")
        
        # Check password
        print(f"\n4. Password Check:")
        if password:
            if verify_password(password, donor.password_hash):
                print(f"   ✓ Password is CORRECT")
            else:
                print(f"   ❌ Password is INCORRECT")
                print(f"   → Check if you're using the right password")
        else:
            print(f"   ⚠ No password provided for testing")
            print(f"   → Run: python debug_donor_login.py {phone_number} <password>")
        
        # Summary
        print(f"\n" + "=" * 80)
        print(f"SUMMARY:")
        print(f"=" * 80)
        
        can_login = donor.is_verified and donor.is_active
        
        if password:
            password_ok = verify_password(password, donor.password_hash)
            can_login = can_login and password_ok
        
        if can_login and password:
            print(f"✓ LOGIN SHOULD WORK")
            print(f"  - Donor exists")
            print(f"  - Is verified")
            print(f"  - Is active")
            print(f"  - Password correct")
        else:
            print(f"❌ LOGIN WILL FAIL")
            issues = []
            if not donor.is_verified:
                issues.append("Not verified")
            if not donor.is_active:
                issues.append("Not active")
            if password and not verify_password(password, donor.password_hash):
                issues.append("Wrong password")
            
            print(f"  Issues: {', '.join(issues)}")
            
            print(f"\n  FIX:")
            if not donor.is_verified:
                print(f"  → python quick_verify_donor.py {phone_number}")
            if password and not verify_password(password, donor.password_hash):
                print(f"  → Use the correct password or reset it")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def list_all_donors():
    """List all donors in database"""
    db: Session = SessionLocal()
    
    try:
        donors = db.query(Donor).all()
        
        print("=" * 80)
        print(f"All Donors ({len(donors)}):")
        print("=" * 80)
        
        if not donors:
            print("No donors found in database.")
            return
        
        for donor in donors:
            status = "✓" if donor.is_verified else "❌"
            print(f"\n{status} {donor.name}")
            print(f"   Phone: {donor.phone_number}")
            print(f"   Email: {donor.email}")
            print(f"   Verified: {donor.is_verified}, Active: {donor.is_active}")
            print(f"   ID: {donor.id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python debug_donor_login.py <phone_number> [password]")
        print("  python debug_donor_login.py --list")
        print("\nExamples:")
        print("  python debug_donor_login.py +919535680808")
        print("  python debug_donor_login.py +919535680808 mypassword123")
        print("  python debug_donor_login.py --list")
        sys.exit(1)
    
    if sys.argv[1] == "--list":
        list_all_donors()
    else:
        phone = sys.argv[1]
        password = sys.argv[2] if len(sys.argv) > 2 else None
        debug_donor_login(phone, password)
