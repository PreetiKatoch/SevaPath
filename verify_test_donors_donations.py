"""
Verify test donors and donations data
Shows statistics and validates data integrity
"""

import sys
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.models.receipt import Receipt
from src.models.ngo import NGO


def verify_test_data():
    """Verify test donors and donations"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("TEST DONORS AND DONATIONS VERIFICATION")
        print("=" * 80)
        print()
        
        # Verify Donors
        print("1. DONORS")
        print("-" * 80)
        
        # Count test donors (those with testdonor email pattern)
        all_donors = db.query(Donor).all()
        test_donors = [d for d in all_donors if 'testdonor' in d.email and '@example.com' in d.email]
        
        print(f"Total Test Donors: {len(test_donors)}")
        print(f"  - All verified: {all([d.is_verified for d in test_donors])}")
        print(f"  - All active: {all([d.is_active for d in test_donors])}")
        
        # Sample donors
        if test_donors:
            print(f"\nSample Donors (first 5):")
            for donor in test_donors[:5]:
                print(f"  - {donor.name} ({donor.email})")
                print(f"    Phone: {donor.phone_number}")
                print(f"    City: {donor.address.split(',')[-1].strip() if donor.address else 'N/A'}")
        
        print()
        
        # Verify Donations
        print("2. DONATIONS")
        print("-" * 80)
        
        test_donations = db.query(Donation).filter(
            Donation.payment_gateway == "test_gateway"
        ).all()
        
        print(f"Total Test Donations: {len(test_donations)}")
        
        # Status breakdown
        completed = len([d for d in test_donations if d.status == DonationStatus.COMPLETED])
        print(f"  - Completed: {completed}")
        print(f"  - Other statuses: {len(test_donations) - completed}")
        
        # Amount statistics
        amounts = [d.amount for d in test_donations]
        if amounts:
            total_amount = sum(amounts)
            avg_amount = total_amount / len(amounts)
            min_amount = min(amounts)
            max_amount = max(amounts)
            
            print(f"\nAmount Statistics:")
            print(f"  - Total: Rs.{total_amount:,.2f}")
            print(f"  - Average: Rs.{avg_amount:,.2f}")
            print(f"  - Minimum: Rs.{min_amount:,.2f}")
            print(f"  - Maximum: Rs.{max_amount:,.2f}")
        
        # Payment method distribution
        print(f"\nPayment Method Distribution:")
        for method in PaymentMethod:
            count = len([d for d in test_donations if d.payment_method == method])
            if count > 0:
                percentage = (count / len(test_donations)) * 100
                print(f"  - {method.value}: {count} ({percentage:.1f}%)")
        
        # Anonymous donations
        anonymous_count = len([d for d in test_donations if d.is_anonymous])
        print(f"\nAnonymous Donations: {anonymous_count} ({(anonymous_count/len(test_donations)*100):.1f}%)")
        
        print()
        
        # Verify Receipts
        print("3. RECEIPTS")
        print("-" * 80)
        
        test_receipts = db.query(Receipt).filter(
            Receipt.section_80g_number.like("%/TEST")
        ).all()
        
        print(f"Total Test Receipts: {len(test_receipts)}")
        
        # Financial year breakdown
        fy_counts = {}
        for receipt in test_receipts:
            fy = receipt.financial_year
            fy_counts[fy] = fy_counts.get(fy, 0) + 1
        
        print(f"\nFinancial Year Distribution:")
        for fy, count in sorted(fy_counts.items()):
            print(f"  - FY {fy}: {count} receipts")
        
        # Verify receipt-donation linkage
        receipts_with_donations = len([r for r in test_receipts if r.transaction_id])
        print(f"\nReceipts linked to donations: {receipts_with_donations}/{len(test_receipts)}")
        
        print()
        
        # Verify NGO Coverage
        print("4. NGO COVERAGE")
        print("-" * 80)
        
        # Get unique NGOs that received test donations
        ngo_ids = set([d.ngo_id for d in test_donations])
        ngos = db.query(NGO).filter(NGO.id.in_(ngo_ids)).all()
        
        print(f"Total NGOs with test donations: {len(ngos)}")
        
        # Maharashtra vs Others
        maharashtra_ngos = [n for n in ngos if n.state == "Maharashtra"]
        other_ngos = [n for n in ngos if n.state != "Maharashtra"]
        
        print(f"  - Maharashtra NGOs: {len(maharashtra_ngos)}")
        print(f"  - Other State NGOs: {len(other_ngos)}")
        
        # Donations per NGO
        donations_per_ngo = {}
        for ngo in ngos:
            count = len([d for d in test_donations if d.ngo_id == ngo.id])
            donations_per_ngo[ngo.name] = count
        
        print(f"\nTop 10 NGOs by donation count:")
        sorted_ngos = sorted(donations_per_ngo.items(), key=lambda x: x[1], reverse=True)
        for ngo_name, count in sorted_ngos[:10]:
            print(f"  - {ngo_name}: {count} donations")
        
        # NGOs with minimum donations
        min_donations = min(donations_per_ngo.values())
        max_donations = max(donations_per_ngo.values())
        print(f"\nDonations per NGO range: {min_donations} to {max_donations}")
        
        print()
        
        # Data Integrity Checks
        print("5. DATA INTEGRITY CHECKS")
        print("-" * 80)
        
        checks_passed = 0
        checks_total = 0
        
        # Check 1: All test donations have receipts
        checks_total += 1
        donations_with_receipts = len([d for d in test_donations if d.receipt_id])
        if donations_with_receipts == len(test_donations):
            print("[OK] All test donations have receipts")
            checks_passed += 1
        else:
            print(f"[FAIL] {len(test_donations) - donations_with_receipts} donations missing receipts")
        
        # Check 2: All test receipts have valid transaction IDs
        checks_total += 1
        receipts_with_txn = len([r for r in test_receipts if r.transaction_id and r.transaction_id.startswith('TXN')])
        if receipts_with_txn == len(test_receipts):
            print("[OK] All test receipts have valid transaction IDs")
            checks_passed += 1
        else:
            print(f"[FAIL] {len(test_receipts) - receipts_with_txn} receipts have invalid transaction IDs")
        
        # Check 3: All test donations are completed
        checks_total += 1
        if completed == len(test_donations):
            print("[OK] All test donations are completed")
            checks_passed += 1
        else:
            print(f"[FAIL] {len(test_donations) - completed} donations are not completed")
        
        # Check 4: All test donors are verified
        checks_total += 1
        verified_donors = len([d for d in test_donors if d.is_verified])
        if verified_donors == len(test_donors):
            print("[OK] All test donors are verified")
            checks_passed += 1
        else:
            print(f"[FAIL] {len(test_donors) - verified_donors} donors are not verified")
        
        # Check 5: Each NGO received at least one donation
        checks_total += 1
        if min_donations >= 1:
            print("[OK] Each NGO received at least one donation")
            checks_passed += 1
        else:
            print(f"[FAIL] Some NGOs received no donations")
        
        # Check 6: At least 20 Maharashtra NGOs covered
        checks_total += 1
        if len(maharashtra_ngos) >= 20:
            print(f"[OK] {len(maharashtra_ngos)} Maharashtra NGOs covered (target: 20)")
            checks_passed += 1
        else:
            print(f"[FAIL] Only {len(maharashtra_ngos)} Maharashtra NGOs covered (target: 20)")
        
        # Check 7: At least 10 non-Maharashtra NGOs covered
        checks_total += 1
        if len(other_ngos) >= 10:
            print(f"[OK] {len(other_ngos)} non-Maharashtra NGOs covered (target: 10)")
            checks_passed += 1
        else:
            print(f"[FAIL] Only {len(other_ngos)} non-Maharashtra NGOs covered (target: 10)")
        
        print()
        print(f"Integrity Checks: {checks_passed}/{checks_total} passed")
        
        print()
        print("=" * 80)
        print("VERIFICATION COMPLETE")
        print("=" * 80)
        
        if checks_passed == checks_total:
            print("\n[SUCCESS] All integrity checks passed!")
            print("Test data is valid and ready for use.")
        else:
            print(f"\n[WARNING] {checks_total - checks_passed} integrity check(s) failed.")
            print("Please review the issues above.")
        
        print()
        
        return checks_passed == checks_total
        
    except Exception as e:
        print(f"\n[ERROR] Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    try:
        success = verify_test_data()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
