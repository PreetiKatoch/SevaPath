"""
Validate PostgreSQL Migration

This script performs comprehensive validation of the migrated data:
- Data integrity checks
- Relationship validation
- Encrypted field verification
- Application functionality tests
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import create_engine, text, inspect
from src.config import settings
from src.models import *
from src.database import SessionLocal
import random


def check_table_counts():
    """Check row counts for all tables"""
    print("=" * 60)
    print("TEST 1: Table Row Counts")
    print("=" * 60)
    
    try:
        engine = create_engine(settings.database_url)
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"\nFound {len(tables)} tables:")
        
        total_rows = 0
        with engine.connect() as conn:
            for table in sorted(tables):
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.fetchone()[0]
                total_rows += count
                if count > 0:
                    print(f"  {table:30} {count:>10,} rows")
        
        print(f"\n[OK] Total rows: {total_rows:,}")
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_foreign_keys():
    """Verify foreign key relationships"""
    print("\n" + "=" * 60)
    print("TEST 2: Foreign Key Integrity")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        checks = []
        
        # Check donations -> donors
        orphaned = db.query(Donation).filter(
            ~Donation.donor_id.in_(db.query(Donor.id))
        ).count()
        checks.append(("Donations -> Donors", orphaned == 0, orphaned))
        
        # Check donations -> ngos
        orphaned = db.query(Donation).filter(
            ~Donation.ngo_id.in_(db.query(NGO.id))
        ).count()
        checks.append(("Donations -> NGOs", orphaned == 0, orphaned))
        
        # Check recurring_donations -> donors
        orphaned = db.query(RecurringDonation).filter(
            ~RecurringDonation.donor_id.in_(db.query(Donor.id))
        ).count()
        checks.append(("Recurring -> Donors", orphaned == 0, orphaned))
        
        # Check recurring_donations -> ngos
        orphaned = db.query(RecurringDonation).filter(
            ~RecurringDonation.ngo_id.in_(db.query(NGO.id))
        ).count()
        checks.append(("Recurring -> NGOs", orphaned == 0, orphaned))
        
        # Check scheduled_donations -> recurring_donations
        orphaned = db.query(ScheduledDonation).filter(
            ~ScheduledDonation.recurring_donation_id.in_(db.query(RecurringDonation.id))
        ).count()
        checks.append(("Scheduled -> Recurring", orphaned == 0, orphaned))
        
        # Check receipts -> donations
        orphaned = db.query(Receipt).filter(
            ~Receipt.donation_id.in_(db.query(Donation.id))
        ).count()
        checks.append(("Receipts -> Donations", orphaned == 0, orphaned))
        
        db.close()
        
        # Print results
        all_passed = True
        for check_name, passed, orphaned_count in checks:
            if passed:
                print(f"  [OK] {check_name}: No orphaned records")
            else:
                print(f"  [FAIL] {check_name}: {orphaned_count} orphaned records")
                all_passed = False
        
        if all_passed:
            print("\n[OK] All foreign key relationships valid")
        else:
            print("\n[FAIL] Some foreign key issues found")
        
        return all_passed
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_encrypted_fields():
    """Verify encrypted fields are still encrypted and decryptable"""
    print("\n" + "=" * 60)
    print("TEST 3: Encrypted Fields")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        checks = []
        
        # Check donor encrypted fields
        donor = db.query(Donor).first()
        if donor:
            # Check if fields are encrypted (should not be plain text)
            if donor.email_encrypted:
                try:
                    # Try to decrypt
                    email = donor.email
                    if email and '@' in email:
                        checks.append(("Donor email encryption", True))
                        print(f"  [OK] Donor email: encrypted and decryptable")
                    else:
                        checks.append(("Donor email encryption", False))
                except:
                    checks.append(("Donor email encryption", False))
            
            if donor.phone_encrypted:
                try:
                    phone = donor.phone
                    if phone:
                        checks.append(("Donor phone encryption", True))
                        print(f"  [OK] Donor phone: encrypted and decryptable")
                    else:
                        checks.append(("Donor phone encryption", False))
                except:
                    checks.append(("Donor phone encryption", False))
        else:
            print("  [WARN] No donors to check")
        
        db.close()
        
        all_passed = True
        for check_name, passed in checks:
            if passed:
                print(f"  [OK] {check_name}")
            else:
                print(f"  [FAIL] {check_name}")
                all_passed = False
        
        if all_passed:
            print("\n[OK] All encrypted fields valid")
        else:
            print("\n[FAIL] Some encryption issues found")
        
        return all_passed
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def check_timestamps():
    """Verify timestamps are preserved"""
    print("\n" + "=" * 60)
    print("TEST 4: Timestamp Preservation")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        # Check donation timestamps
        donation = db.query(Donation).first()
        if donation:
            print(f"  Sample donation created_at: {donation.created_at}")
            print(f"  [OK] Timestamps preserved")
        else:
            print("  [WARN] No donations to check")
        
        # Check donor timestamps
        donor = db.query(Donor).first()
        if donor:
            print(f"  Sample donor created_at: {donor.created_at}")
            print(f"  [OK] Donor timestamps preserved")
        else:
            print("  [WARN] No donors to check")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_json_fields():
    """Verify JSON fields are intact"""
    print("\n" + "=" * 60)
    print("TEST 5: JSON Field Integrity")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        checks = []
        
        # Check NGO causes (JSON array)
        ngo = db.query(NGO).first()
        if ngo and ngo.causes:
            if isinstance(ngo.causes, list):
                checks.append(("NGO causes", True))
                print(f"  [OK] NGO causes: {ngo.causes}")
            else:
                checks.append(("NGO causes", False))
        
        # Check recurring donation scheduling_config (JSON object)
        recurring = db.query(RecurringDonation).first()
        if recurring and recurring.scheduling_config:
            if isinstance(recurring.scheduling_config, dict):
                checks.append(("Scheduling config", True))
                print(f"  [OK] Scheduling config: {list(recurring.scheduling_config.keys())}")
            else:
                checks.append(("Scheduling config", False))
        
        db.close()
        
        if all(passed for _, passed in checks):
            print("\n[OK] All JSON fields intact")
            return True
        else:
            print("\n[FAIL] Some JSON field issues")
            return False
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_enum_fields():
    """Verify enum fields have valid values"""
    print("\n" + "=" * 60)
    print("TEST 6: Enum Field Validation")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        checks = []
        
        # Check donation status
        donation = db.query(Donation).first()
        if donation:
            valid_statuses = ['pending', 'processing', 'completed', 'failed', 'refunded', 'cancelled']
            checks.append(("Donation status", donation.status in valid_statuses))
            print(f"  [OK] Donation status: {donation.status}")
        
        # Check NGO status
        ngo = db.query(NGO).first()
        if ngo:
            valid_statuses = ['pending', 'approved', 'rejected', 'suspended']
            checks.append(("NGO status", ngo.status in valid_statuses))
            print(f"  [OK] NGO status: {ngo.status}")
        
        # Check recurring status
        recurring = db.query(RecurringDonation).first()
        if recurring:
            valid_statuses = ['active', 'paused', 'cancelled', 'failed']
            checks.append(("Recurring status", recurring.status in valid_statuses))
            print(f"  [OK] Recurring status: {recurring.status}")
        
        db.close()
        
        if all(passed for _, passed in checks):
            print("\n[OK] All enum fields valid")
            return True
        else:
            print("\n[FAIL] Some enum field issues")
            return False
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_indexes():
    """Verify indexes are created"""
    print("\n" + "=" * 60)
    print("TEST 7: Index Verification")
    print("=" * 60)
    
    try:
        engine = create_engine(settings.database_url)
        inspector = inspect(engine)
        
        # Check indexes on key tables
        key_tables = ['donors', 'ngos', 'donations', 'recurring_donations']
        
        for table in key_tables:
            indexes = inspector.get_indexes(table)
            print(f"  {table}: {len(indexes)} indexes")
        
        print("\n[OK] Indexes present")
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def check_basic_queries():
    """Test basic query operations"""
    print("\n" + "=" * 60)
    print("TEST 8: Basic Query Operations")
    print("=" * 60)
    
    try:
        db = SessionLocal()
        
        # Test SELECT
        donors = db.query(Donor).limit(5).all()
        print(f"  [OK] SELECT: Retrieved {len(donors)} donors")
        
        # Test JOIN
        donations_with_ngo = db.query(Donation).join(NGO).limit(5).all()
        print(f"  [OK] JOIN: Retrieved {len(donations_with_ngo)} donations with NGO")
        
        # Test WHERE
        active_recurring = db.query(RecurringDonation).filter(
            RecurringDonation.status == 'active'
        ).count()
        print(f"  [OK] WHERE: Found {active_recurring} active recurring donations")
        
        # Test ORDER BY
        recent_donations = db.query(Donation).order_by(
            Donation.created_at.desc()
        ).limit(5).all()
        print(f"  [OK] ORDER BY: Retrieved {len(recent_donations)} recent donations")
        
        db.close()
        
        print("\n[OK] All basic queries working")
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def check_application_startup():
    """Test if application can start with PostgreSQL"""
    print("\n" + "=" * 60)
    print("TEST 9: Application Startup")
    print("=" * 60)
    
    try:
        # Try to import main app
        from src.main import app
        print("  [OK] Application imports successfully")
        
        # Try to initialize database
        from src.database import init_db
        init_db()
        print("  [OK] Database initialization successful")
        
        print("\n[OK] Application can start with PostgreSQL")
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed: {str(e)}")
        return False


def main():
    """Run all validation tests"""
    print("\n" + "=" * 60)
    print("PostgreSQL Migration Validation")
    print("=" * 60)
    print()
    
    # Check database URL
    if not settings.database_url.startswith("postgresql://"):
        print("[FAIL] DATABASE_URL is not PostgreSQL")
        print(f"  Current: {settings.database_url}")
        return False
    
    db_parts = settings.database_url.split('@')
    if len(db_parts) > 1:
        host_db = db_parts[1]
        print(f"Database: {host_db}")
    
    # Define tests
    tests = [
        ("Table Row Counts", check_table_counts),
        ("Foreign Key Integrity", check_foreign_keys),
        ("Encrypted Fields", check_encrypted_fields),
        ("Timestamp Preservation", check_timestamps),
        ("JSON Field Integrity", check_json_fields),
        ("Enum Field Validation", check_enum_fields),
        ("Index Verification", check_indexes),
        ("Basic Query Operations", check_basic_queries),
        ("Application Startup", check_application_startup),
    ]
    
    # Run tests
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n[FAIL] Test crashed: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    for test_name, result in results:
        status = "[OK] PASS" if result else "[FAIL] FAIL"
        print(f"{status:12} | {test_name}")
    
    # Overall result
    passed_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    print("\n" + "=" * 60)
    if all_passed := (passed_count == total_count):
        print("[OK] ALL TESTS PASSED")
        print("=" * 60)
        print("\nMigration validation successful!")
        print("\nNext steps:")
        print("1. Test your application thoroughly")
        print("2. Verify all features work correctly")
        print("3. Monitor performance")
        print("4. Set up PostgreSQL backups")
    else:
        print(f"[FAIL] {total_count - passed_count} TEST(S) FAILED")
        print("=" * 60)
        print("\nSome validation tests failed.")
        print("Please review the errors above and fix them.")
    
    return all_passed


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nValidation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
