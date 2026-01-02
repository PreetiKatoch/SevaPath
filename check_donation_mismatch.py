"""Check for donation/recurring setup mismatches"""
from src.database import SessionLocal
from src.models.donation import Donation, RecurringDonation
from sqlalchemy import desc
from datetime import datetime, timedelta

db = SessionLocal()

print("=" * 60)
print("CHECKING FOR DONATION/RECURRING SETUP PAIRS")
print("=" * 60)

# Get all recent recurring setups
recent_recurring = db.query(RecurringDonation).order_by(
    desc(RecurringDonation.created_at)
).limit(5).all()

for recurring in recent_recurring:
    print(f"\n📋 Recurring Setup:")
    print(f"   ID: {recurring.id[:8]}...")
    print(f"   Donor: {recurring.donor_id[:8]}...")
    print(f"   NGO: {recurring.ngo_id[:8]}...")
    print(f"   Amount: ₹{recurring.amount}")
    print(f"   Created: {recurring.created_at}")
    
    # Look for donations from same donor within 5 minutes
    time_start = recurring.created_at - timedelta(minutes=5)
    time_end = recurring.created_at + timedelta(minutes=5)
    
    nearby_donations = db.query(Donation).filter(
        Donation.donor_id == recurring.donor_id,
        Donation.created_at >= time_start,
        Donation.created_at <= time_end
    ).order_by(Donation.created_at).all()
    
    if nearby_donations:
        print(f"\n   💰 Found {len(nearby_donations)} donation(s) within ±5 minutes:")
        for d in nearby_donations:
            time_diff = abs((d.created_at - recurring.created_at).total_seconds())
            amount_match = "✅" if abs(d.amount - recurring.amount) < 1 else "❌"
            ngo_match = "✅" if d.ngo_id == recurring.ngo_id else "❌"
            
            print(f"      - ID: {d.id[:8]}...")
            print(f"        Amount: ₹{d.amount} {amount_match}")
            print(f"        NGO Match: {ngo_match}")
            print(f"        Time diff: {time_diff:.1f}s")
            print(f"        is_recurring: {d.is_recurring}")
            print(f"        recurring_donation_id: {d.recurring_donation_id}")
    else:
        print(f"\n   ❌ No donations found within ±5 minutes")

db.close()
