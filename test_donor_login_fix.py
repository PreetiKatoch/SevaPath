"""
Test donor login after encryption fix
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.services.auth_service import auth_service


def test_login(phone_number: str, password: str):
    """Test donor login"""
    db: Session = SessionLocal()
    
    print("=" * 80)
    print(f"Testing Donor Login")
    print("=" * 80)
    print(f"Phone: {phone_number}")
    print(f"Password: {'*' * len(password)}")
    print()
    
    try:
        donor = auth_service.authenticate_donor(
            db=db,
            phone_number=phone_number,
            password=password
        )
        
        if donor:
            print("✓ LOGIN SUCCESSFUL!")
            print()
            print(f"Donor Details:")
            print(f"  ID: {donor.id}")
            print(f"  Name: {donor.name}")
            print(f"  Email: {donor.email}")
            print(f"  Phone: {donor.phone_number}")
            print(f"  Verified: {donor.is_verified}")
            print(f"  Active: {donor.is_active}")
            print()
            print("You can now login via the UI!")
            return True
        else:
            print("❌ LOGIN FAILED")
            print()
            print("Possible reasons:")
            print("  - Wrong password")
            print("  - Account not verified")
            print("  - Account not active")
            print()
            print("Run diagnostic:")
            print(f"  python debug_donor_login.py {phone_number} {password}")
            return False
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python test_donor_login_fix.py <phone_number> <password>")
        print()
        print("Example:")
        print("  python test_donor_login_fix.py +919535681818 mypassword")
        sys.exit(1)
    
    phone = sys.argv[1]
    password = sys.argv[2]
    
    success = test_login(phone, password)
    sys.exit(0 if success else 1)
