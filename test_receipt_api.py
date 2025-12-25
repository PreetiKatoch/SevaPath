"""Test receipt API directly"""
import sys
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.receipt import Receipt
from src.models.donor import Donor
from src.schemas.receipt import ReceiptResponse

db = SessionLocal()

# Find Kuttu
donors = [d for d in db.query(Donor).all() if 'kuttu' in d.name.lower()]
if not donors:
    print("Kuttu not found!")
    sys.exit(1)

kuttu = donors[0]
print(f"Found: {kuttu.name} (ID: {kuttu.id})")

# Get receipts
receipts = db.query(Receipt).filter(Receipt.donor_id == kuttu.id).all()
print(f"\nReceipts: {len(receipts)}")

for r in receipts:
    print(f"\nReceipt ID: {r.id}")
    print(f"  Transaction ID: {r.transaction_id}")
    print(f"  Donor PAN: {r.donor_pan}")
    print(f"  Donor Name: {r.donor_name}")
    print(f"  Amount: ₹{r.amount}")
    print(f"  Date: {r.donation_date}")
    print(f"  Financial Year: {r.financial_year}")
    
    # Try to serialize
    try:
        response = ReceiptResponse.from_orm(r)
        print(f"  ✓ Serialization successful")
    except Exception as e:
        print(f"  ✗ Serialization failed: {e}")

db.close()
