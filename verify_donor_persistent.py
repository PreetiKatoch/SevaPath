"""
Persistent donor verification script
This script verifies a donor and confirms the change persists
"""
import sys
import time
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor


def verify_donor_with_confirmation(phone_number: str):
    """
    Verify donor and confirm persistence
    """
    print(f"\n{'='*70}")
    print(f"PERSISTENT DONOR VERIFICATION")
    print(f"{'='*70}\n")
    
    # Step 1: Find and verify donor
    print(f"Step 1: Finding donor with phone {phone_number}...")
    db = SessionLocal()
    
    try:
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
            print(f"❌ ERROR: Donor not found with phone {phone_number}")
            return False
        
        print(f"✓ Found donor: {donor.name} (ID: {donor.id})")
        print(f"  Current status:")
        print(f"    - is_verified: {donor.is_verified}")
        print(f"    - is_active: {donor.is_active}")
        
        # Step 2: Update verification status
        print(f"\nStep 2: Updating verification status...")
        donor.is_verified = True
        donor.is_active = True
        
        # Commit the transaction
        db.commit()
        print(f"✓ Database commit successful")
        
        # Step 3: Refresh to get latest data
        db.refresh(donor)
        print(f"✓ Donor object refreshed")
        
        # Step 4: Verify the change in same session
        print(f"\nStep 3: Verifying change in current session...")
        print(f"  - is_verified: {donor.is_verified}")
        print(f"  - is_active: {donor.is_active}")
        
        if not donor.is_verified:
            print(f"❌ ERROR: Verification failed in current session!")
            return False
        
        print(f"✓ Verification successful in current session")
        
        donor_id = donor.id
        
    except Exception as e:
        print(f"❌ ERROR during verification: {e}")
        db.rollback()
        return False
    finally:
        db.close()
    
    # Step 5: Verify persistence in new session
    print(f"\nStep 4: Verifying persistence in NEW database session...")
    time.sleep(0.5)  # Small delay
    
    db2 = SessionLocal()
    try:
        # Query the donor again in a fresh session
        donor_check = db2.query(Donor).filter(Donor.id == donor_id).first()
        
        if not donor_check:
            print(f"❌ ERROR: Donor not found in new session!")
            return False
        
        print(f"✓ Donor found in new session")
        print(f"  Verification status:")
        print(f"    - is_verified: {donor_check.is_verified}")
        print(f"    - is_active: {donor_check.is_active}")
        print(f"    - updated_at: {donor_check.updated_at}")
        
        if not donor_check.is_verified:
            print(f"\n❌ CRITICAL: Verification did NOT persist!")
            print(f"   This indicates a database transaction issue.")
            return False
        
        print(f"\n{'='*70}")
        print(f"✓✓✓ SUCCESS: Verification persisted successfully! ✓✓✓")
        print(f"{'='*70}")
        print(f"\nDonor {donor_check.name} can now login with:")
        print(f"  Phone: {phone_number}")
        print(f"  Status: VERIFIED & ACTIVE")
        print(f"{'='*70}\n")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR during persistence check: {e}")
        return False
    finally:
        db2.close()


def check_database_connection():
    """Check if database connection is working"""
    print(f"Checking database connection...")
    try:
        db = SessionLocal()
        # Try a simple query
        count = db.query(Donor).count()
        db.close()
        print(f"✓ Database connected successfully ({count} donors found)")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


def main():
    """Main function"""
    print(f"\n{'='*70}")
    print(f"PERSISTENT DONOR VERIFICATION TOOL")
    print(f"{'='*70}")
    
    # Check database connection first
    if not check_database_connection():
        print(f"\n❌ Cannot proceed without database connection")
        print(f"   Make sure Docker containers are running:")
        print(f"   docker compose ps")
        return
    
    if len(sys.argv) < 2:
        print(f"\nUsage: python verify_donor_persistent.py <phone_number>")
        print(f"Example: python verify_donor_persistent.py +919535610001")
        return
    
    phone_number = sys.argv[1]
    
    # Run verification with persistence check
    success = verify_donor_with_confirmation(phone_number)
    
    if success:
        print(f"\n✓ You can now login from the mobile app!")
        print(f"  If login still fails, try:")
        print(f"  1. Clear browser cache")
        print(f"  2. Restart the backend container:")
        print(f"     docker compose restart backend")
        print(f"  3. Check backend logs:")
        print(f"     docker compose logs backend | tail -50")
    else:
        print(f"\n❌ Verification failed. Troubleshooting steps:")
        print(f"  1. Check if database is running:")
        print(f"     docker compose ps")
        print(f"  2. Check database logs:")
        print(f"     docker compose logs postgres")
        print(f"  3. Try restarting containers:")
        print(f"     docker compose restart")


if __name__ == "__main__":
    main()
