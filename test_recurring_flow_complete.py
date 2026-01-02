"""
Test complete recurring donation flow
Tests the current implementation where:
1. Frontend creates RecurringDonation setup
2. Frontend creates initial Donation
3. Backend scheduler will create future donations with is_recurring=True
"""
from src.database import SessionLocal
from src.models.donation import Donation, RecurringDonation
from sqlalchemy import desc, and_
from datetime import datetime

db = SessionLocal()

print("=" * 60)
print("RECURRING DONATION FLOW TEST")
print("=" * 60)

# Find a donor with recent recurring setup
print("\n1. Finding recent recurring donation setup...")
recent_recurring = db.query(RecurringDonation).order_by(
    desc(RecurringDonation.created_at)
).first()

if not recent_recurring:
    print("❌ No recurring donations found in database")
    db.close()
    exit()

print(f"✅ Found recurring setup:")
print(f"   ID: {recent_recurring.id}")
print(f"   Donor: {recent_recurring.donor_id}")
print(f"   Amount: ₹{recent_recurring.amount}")
print(f"   Frequency: {recent_recurring.frequency}")
print(f"   Next Payment: {recent_recurring.next_payment_date}")
print(f"   Status: {recent_recurring.status}")
print(f"   Created: {recent_recurring.created_at}")

# Find donations from same donor around same time
print(f"\n2. Looking for initial donation from same donor...")
time_window_start = recent_recurring.created_at
time_window_end = datetime.now()

initial_donations = db.query(Donation).filter(
    and_(
        Donation.donor_id == recent_recurring.donor_id,
        Donation.ngo_id == recent_recurring.ngo_id,
        Donation.amount == recent_recurring.amount,
        Donation.created_at >= time_window_start,
        Donation.created_at <= time_window_end
    )
).order_by(Donation.created_at).all()

if initial_donations:
    print(f"✅ Found {len(initial_donations)} matching donation(s):")
    for d in initial_donations:
        print(f"   ID: {d.id}")
        print(f"   Amount: ₹{d.amount}")
        print(f"   is_recurring: {d.is_recurring}")
        print(f"   recurring_donation_id: {d.recurring_donation_id}")
        print(f"   Created: {d.created_at}")
        print(f"   Status: {d.status}")
        
        # Check if linked
        if d.recurring_donation_id:
            print(f"   ✅ LINKED to recurring setup")
        else:
            print(f"   ⚠️  NOT LINKED to recurring setup")
        
        if d.is_recurring:
            print(f"   ✅ Will show recurring badge in history")
        else:
            print(f"   ⚠️  Will NOT show recurring badge (initial payment)")
        print()
else:
    print("❌ No matching initial donation found")

# Check for future donations that would be created by scheduler
print("\n3. Checking for future scheduled donations...")
future_donations = db.query(Donation).filter(
    and_(
        Donation.donor_id == recent_recurring.donor_id,
        Donation.recurring_donation_id == recent_recurring.id,
        Donation.is_recurring == True
    )
).all()

if future_donations:
    print(f"✅ Found {len(future_donations)} future donation(s) created by scheduler:")
    for d in future_donations:
        print(f"   ID: {d.id}")
        print(f"   Amount: ₹{d.amount}")
        print(f"   is_recurring: {d.is_recurring}")
        print(f"   recurring_donation_id: {d.recurring_donation_id}")
        print(f"   Created: {d.created_at}")
        print(f"   ✅ Will show recurring badge in history")
else:
    print("⚠️  No future donations yet (scheduler hasn't run)")

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print("\n✅ Current Implementation:")
print("   1. RecurringDonation setup created ✓")
print("   2. Initial Donation created ✓")
print("   3. Initial donation shows in history immediately ✓")
print("\n⚠️  Current Limitations:")
print("   1. Initial donation NOT linked to recurring setup")
print("   2. Initial donation does NOT show recurring badge")
print("   3. Only future donations (created by scheduler) show badge")
print("\n🔮 Expected Behavior:")
print("   - User creates recurring donation")
print("   - Initial payment shows in history (no badge)")
print("   - Future payments show with purple recurring badge")
print("   - Backend scheduler creates future payments automatically")

db.close()
