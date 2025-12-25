"""
Find donor by email address
"""
import sys
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor


def find_donor_by_email(email: str):
    """Find donor by email address"""
    db: Session = SessionLocal()
    
    try:
        print(f"Searching for donor with email: {email}")
        print("=" * 80)
        
        # Get all donors and decrypt emails to search
        all_donors = db.query(Donor).all()
        print(f"Total donors in database: {len(all_donors)}")
        print()
        
        found_donors = []
        
        for donor in all_donors:
            try:
                donor_email = donor.email
                if email.lower() in donor_email.lower() or donor_email.lower() in email.lower():
                    found_donors.append(donor)
                    print(f"Found match:")
                    print(f"  ID: {donor.id}")
                    print(f"  Name: {donor.name}")
                    print(f"  Email: {donor_email}")
                    print(f"  Phone: {donor.phone_number}")
                    print(f"  Verified: {donor.is_verified}")
                    print(f"  Active: {donor.is_active}")
                    print("-" * 80)
            except Exception as e:
                # Skip donors with decryption errors
                continue
        
        if not found_donors:
            print(f"No donors found with email containing: {email}")
            print()
            print("Showing first 10 donors for reference:")
            for i, donor in enumerate(all_donors[:10]):
                try:
                    print(f"{i+1}. {donor.name} - {donor.email}")
                except:
                    print(f"{i+1}. {donor.name} - [email decryption error]")
        else:
            print(f"\nTotal matches found: {len(found_donors)}")
        
        return found_donors
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return []
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        email = sys.argv[1]
    else:
        email = input("Enter email to search: ").strip()
    
    find_donor_by_email(email)
