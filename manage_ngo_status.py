"""
Manage NGO Status for Testing
Change NGO status between PENDING, APPROVED, REJECTED, and SUSPENDED
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from datetime import date


def list_all_ngos():
    """List all NGOs with their current status"""
    db: Session = SessionLocal()
    
    try:
        ngos = db.query(NGO).all()
        
        print("=" * 100)
        print(f"All NGOs ({len(ngos)}):")
        print("=" * 100)
        
        if not ngos:
            print("\nNo NGOs found in database.")
            print("\nTo create an NGO:")
            print("  1. Go to: http://localhost:8000/ngo-portal/register.html")
            print("  2. Fill in the registration form")
            print("  3. Submit to create a new NGO")
            return
        
        # Group by status
        by_status = {
            NGOStatus.PENDING: [],
            NGOStatus.APPROVED: [],
            NGOStatus.REJECTED: [],
            NGOStatus.SUSPENDED: []
        }
        
        for ngo in ngos:
            by_status[ngo.status].append(ngo)
        
        # Display by status
        for status in [NGOStatus.APPROVED, NGOStatus.PENDING, NGOStatus.SUSPENDED, NGOStatus.REJECTED]:
            status_ngos = by_status[status]
            if status_ngos:
                print(f"\n{status.value.upper()} ({len(status_ngos)}):")
                print("-" * 100)
                for ngo in status_ngos:
                    print(f"  {ngo.name}")
                    print(f"    ID: {ngo.id}")
                    print(f"    Phone: {ngo.phone_number}")
                    print(f"    Location: {ngo.city}, {ngo.state}")
                    print(f"    Rating: {ngo.rating_overall:.1f}/5.0")
                    print(f"    Causes: {', '.join(ngo.causes)}")
                    print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def change_ngo_status(identifier: str, new_status: str):
    """Change NGO status
    
    Args:
        identifier: NGO ID, name, or phone number
        new_status: New status (PENDING, APPROVED, REJECTED, SUSPENDED)
    """
    db: Session = SessionLocal()
    
    try:
        # Validate status
        try:
            status_enum = NGOStatus(new_status.lower())
        except ValueError:
            print(f"❌ Invalid status: {new_status}")
            print(f"   Valid statuses: PENDING, APPROVED, REJECTED, SUSPENDED")
            return False
        
        # Find NGO by ID, name, or phone
        print(f"\nSearching for NGO: {identifier}")
        
        ngo = db.query(NGO).filter(
            (NGO.id == identifier) |
            (NGO.name.ilike(f"%{identifier}%")) |
            (NGO.phone_number == identifier)
        ).first()
        
        if not ngo:
            print(f"❌ NGO not found: {identifier}")
            print(f"\nTry:")
            print(f"  python manage_ngo_status.py --list")
            return False
        
        old_status = ngo.status
        
        print(f"\n✓ Found NGO: {ngo.name}")
        print(f"  ID: {ngo.id}")
        print(f"  Current Status: {old_status.value.upper()}")
        print(f"  New Status: {status_enum.value.upper()}")
        
        # Update status
        ngo.status = status_enum
        
        # Update verification timestamp if approving
        if status_enum == NGOStatus.APPROVED and old_status != NGOStatus.APPROVED:
            ngo.verified_at = date.today()
            print(f"  Verified At: {ngo.verified_at}")
        
        db.commit()
        
        print(f"\n✅ Status updated successfully!")
        
        # Show what this means
        print(f"\nWhat this means:")
        if status_enum == NGOStatus.APPROVED:
            print(f"  ✓ NGO will appear in search results")
            print(f"  ✓ Donors can donate to this NGO")
            print(f"  ✓ NGO can login and manage campaigns")
        elif status_enum == NGOStatus.PENDING:
            print(f"  ⏳ NGO is waiting for approval")
            print(f"  ⏳ Will not appear in search results")
            print(f"  ⏳ Cannot receive donations yet")
        elif status_enum == NGOStatus.REJECTED:
            print(f"  ❌ NGO application was rejected")
            print(f"  ❌ Will not appear in search results")
            print(f"  ❌ Cannot receive donations")
        elif status_enum == NGOStatus.SUSPENDED:
            print(f"  ⚠ NGO is temporarily suspended")
            print(f"  ⚠ Will not appear in search results")
            print(f"  ⚠ Cannot receive new donations")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


def approve_ngo(identifier: str):
    """Quick approve an NGO"""
    return change_ngo_status(identifier, "APPROVED")


def reject_ngo(identifier: str):
    """Quick reject an NGO"""
    return change_ngo_status(identifier, "REJECTED")


def suspend_ngo(identifier: str):
    """Quick suspend an NGO"""
    return change_ngo_status(identifier, "SUSPENDED")


def pending_ngo(identifier: str):
    """Set NGO back to pending"""
    return change_ngo_status(identifier, "PENDING")


def approve_all_ngos():
    """Approve all pending NGOs"""
    db: Session = SessionLocal()
    
    try:
        pending_ngos = db.query(NGO).filter(NGO.status == NGOStatus.PENDING).all()
        
        if not pending_ngos:
            print("No pending NGOs to approve.")
            return
        
        print(f"\nApproving {len(pending_ngos)} NGOs:")
        print("-" * 80)
        
        for ngo in pending_ngos:
            ngo.status = NGOStatus.APPROVED
            ngo.verified_at = date.today()
            print(f"  ✓ {ngo.name}")
        
        db.commit()
        
        print(f"\n✅ Approved {len(pending_ngos)} NGOs successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


def show_ngo_details(identifier: str):
    """Show detailed information about an NGO"""
    db: Session = SessionLocal()
    
    try:
        ngo = db.query(NGO).filter(
            (NGO.id == identifier) |
            (NGO.name.ilike(f"%{identifier}%")) |
            (NGO.phone_number == identifier)
        ).first()
        
        if not ngo:
            print(f"❌ NGO not found: {identifier}")
            return
        
        print("=" * 100)
        print(f"NGO Details: {ngo.name}")
        print("=" * 100)
        
        print(f"\nBasic Information:")
        print(f"  ID: {ngo.id}")
        print(f"  Name: {ngo.name}")
        print(f"  Registration Number: {ngo.registration_number}")
        print(f"  PAN: {ngo.pan}")
        print(f"  Status: {ngo.status.value.upper()}")
        
        print(f"\nContact:")
        print(f"  Phone: {ngo.phone_number}")
        print(f"  Email: {ngo.email or 'N/A'}")
        print(f"  Website: {ngo.website or 'N/A'}")
        
        print(f"\nLocation:")
        print(f"  Address: {ngo.address or 'N/A'}")
        print(f"  City: {ngo.city}")
        print(f"  State: {ngo.state}")
        
        print(f"\nCauses:")
        for cause in ngo.causes:
            print(f"  - {cause}")
        
        print(f"\nRatings:")
        print(f"  Overall: {ngo.rating_overall:.1f}/5.0")
        print(f"  Compliance: {ngo.rating_compliance:.1f}/5.0")
        print(f"  Efficiency: {ngo.rating_efficiency:.1f}/5.0")
        print(f"  Transparency: {ngo.rating_transparency:.1f}/5.0")
        print(f"  Legal History: {ngo.rating_legal_history:.1f}/5.0")
        
        if ngo.verified_at:
            print(f"\nVerification:")
            print(f"  Verified At: {ngo.verified_at}")
        
        print(f"\nTimestamps:")
        print(f"  Created: {ngo.created_at}")
        print(f"  Updated: {ngo.updated_at}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()


def print_usage():
    """Print usage instructions"""
    print("=" * 100)
    print("NGO Status Management Tool")
    print("=" * 100)
    print("\nUsage:")
    print("  python manage_ngo_status.py --list")
    print("  python manage_ngo_status.py --approve <ngo_id_or_name_or_phone>")
    print("  python manage_ngo_status.py --reject <ngo_id_or_name_or_phone>")
    print("  python manage_ngo_status.py --suspend <ngo_id_or_name_or_phone>")
    print("  python manage_ngo_status.py --pending <ngo_id_or_name_or_phone>")
    print("  python manage_ngo_status.py --status <ngo_id_or_name_or_phone> <status>")
    print("  python manage_ngo_status.py --approve-all")
    print("  python manage_ngo_status.py --details <ngo_id_or_name_or_phone>")
    
    print("\nExamples:")
    print("  # List all NGOs")
    print("  python manage_ngo_status.py --list")
    print()
    print("  # Approve an NGO by name")
    print("  python manage_ngo_status.py --approve \"Save the Children\"")
    print()
    print("  # Approve an NGO by phone")
    print("  python manage_ngo_status.py --approve +919876543210")
    print()
    print("  # Reject an NGO")
    print("  python manage_ngo_status.py --reject \"Bad NGO\"")
    print()
    print("  # Suspend an NGO")
    print("  python manage_ngo_status.py --suspend \"Suspicious NGO\"")
    print()
    print("  # Set status manually")
    print("  python manage_ngo_status.py --status \"NGO Name\" APPROVED")
    print()
    print("  # Approve all pending NGOs")
    print("  python manage_ngo_status.py --approve-all")
    print()
    print("  # Show NGO details")
    print("  python manage_ngo_status.py --details \"NGO Name\"")
    
    print("\nValid Statuses:")
    print("  - PENDING    : Waiting for approval")
    print("  - APPROVED   : Approved and visible in search")
    print("  - REJECTED   : Application rejected")
    print("  - SUSPENDED  : Temporarily suspended")
    
    print("\nNotes:")
    print("  - You can use NGO ID, name (partial match), or phone number")
    print("  - Only APPROVED NGOs appear in search results")
    print("  - Approving an NGO sets the verification date")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "--list":
        list_all_ngos()
    
    elif command == "--approve":
        if len(sys.argv) < 3:
            print("Error: NGO identifier required")
            print("Usage: python manage_ngo_status.py --approve <ngo_id_or_name_or_phone>")
            sys.exit(1)
        identifier = sys.argv[2]
        approve_ngo(identifier)
    
    elif command == "--reject":
        if len(sys.argv) < 3:
            print("Error: NGO identifier required")
            print("Usage: python manage_ngo_status.py --reject <ngo_id_or_name_or_phone>")
            sys.exit(1)
        identifier = sys.argv[2]
        reject_ngo(identifier)
    
    elif command == "--suspend":
        if len(sys.argv) < 3:
            print("Error: NGO identifier required")
            print("Usage: python manage_ngo_status.py --suspend <ngo_id_or_name_or_phone>")
            sys.exit(1)
        identifier = sys.argv[2]
        suspend_ngo(identifier)
    
    elif command == "--pending":
        if len(sys.argv) < 3:
            print("Error: NGO identifier required")
            print("Usage: python manage_ngo_status.py --pending <ngo_id_or_name_or_phone>")
            sys.exit(1)
        identifier = sys.argv[2]
        pending_ngo(identifier)
    
    elif command == "--status":
        if len(sys.argv) < 4:
            print("Error: NGO identifier and status required")
            print("Usage: python manage_ngo_status.py --status <ngo_id_or_name_or_phone> <status>")
            sys.exit(1)
        identifier = sys.argv[2]
        status = sys.argv[3]
        change_ngo_status(identifier, status)
    
    elif command == "--approve-all":
        approve_all_ngos()
    
    elif command == "--details":
        if len(sys.argv) < 3:
            print("Error: NGO identifier required")
            print("Usage: python manage_ngo_status.py --details <ngo_id_or_name_or_phone>")
            sys.exit(1)
        identifier = sys.argv[2]
        show_ngo_details(identifier)
    
    else:
        print(f"Unknown command: {command}")
        print()
        print_usage()
        sys.exit(1)
