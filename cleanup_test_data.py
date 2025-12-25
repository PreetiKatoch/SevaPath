"""
Cleanup script to remove all test NGO data
Removes NGOs with registration numbers starting with 'TEST-'
"""

import sys
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.ngo import NGO

def cleanup_test_ngos():
    """Remove all test NGOs from database"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("CLEANING UP TEST NGO DATA")
        print("=" * 80)
        
        # Find all test NGOs
        test_ngos = db.query(NGO).filter(
            NGO.registration_number.like('TEST-%')
        ).all()
        
        if not test_ngos:
            print("\n✓ No test NGOs found. Database is clean.")
            return True
        
        print(f"\nFound {len(test_ngos)} test NGOs to remove:\n")
        
        for ngo in test_ngos:
            print(f"  - {ngo.name} ({ngo.registration_number})")
        
        # Ask for confirmation
        print(f"\n⚠ This will permanently delete {len(test_ngos)} NGOs!")
        response = input("Continue? (yes/no): ").strip().lower()
        
        if response != 'yes':
            print("\n✗ Cleanup cancelled.")
            return False
        
        # Delete NGOs
        for ngo in test_ngos:
            db.delete(ngo)
        
        db.commit()
        
        print(f"\n✓ Successfully removed {len(test_ngos)} test NGOs")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    success = cleanup_test_ngos()
    sys.exit(0 if success else 1)
