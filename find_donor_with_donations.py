"""Find a donor that has donations"""
import sys
sys.path.insert(0, 'src')

from database import SessionLocal
from models.donation import Donation
from models.donor import Donor
from sqlalchemy import func

db = SessionLocal()

# Find donors with donations
result = db.query(
    Donor.id,
    Donor.name,
    Donor.phone_number,
    func.count(Donation.id).label('donation_count')
).join(Donation, Donor.id == Donation.donor_id).group_by(
    Donor.id, Donor.name, Donor.phone_number
).order_by(func.count(Donation.id).desc()).limit(5).all()

print("=== Donors with Donations ===\n")
for donor_id, name, phone, count in result:
    print(f"Name: {name}")
    print(f"Phone: {phone}")
    print(f"Donations: {count}")
    print(f"ID: {donor_id}")
    print()

db.close()
