"""Verify Kuttu's receipts"""
import sys
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.receipt import Receipt
from src.models.donation import Donation

db = SessionLocal()

# Find Kuttu
print("Looking for Kuttu...")
all_donors = db.query(Donor).all()
kuttu = None

for donor in all_donors:
    try:
        if 'kuttu' in donor.name.lower():
            kuttu = donor
            print(f"✓ Found: {donor.name}")
            break
    except:
        continue

if not kuttu:
    print("✗ Kuttu not found!")
    db.close()
    sys.exit(1)

# Check donations
donations = db.query(Donation).filter(Donation.donor_id == kuttu.id).all()
print(f"\n📋 Donations: {len(donations)}")
for d in donations:
    print(f"  - ₹{d.amount} ({d.status}) - Receipt ID: {d.receipt_id}")

# Check receipts
receipts = db.query(Receipt).filter(Receipt.donor_id == kuttu.id).all()
print(f"\n🧾 Receipts: {len(receipts)}")
for r in receipts:
    print(f"  - ₹{r.amount} on {r.donation_date} (ID: {r.id[:8]}...)")

if len(receipts) > 0:
    print(f"\n✓ SUCCESS: Kuttu has {len(receipts)} receipt(s) in the database!")
else:
    print("\n✗ WARNING: No receipts found for Kuttu!")

db.close()
