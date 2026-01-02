"""Check recurring donation status in database"""
from src.database import SessionLocal
from src.models.donation import Donation, RecurringDonation
from sqlalchemy import desc

db = SessionLocal()

# Get recent donations
print('=== RECENT DONATIONS ===')
donations = db.query(Donation).order_by(desc(Donation.created_at)).limit(5).all()
for d in donations:
    print(f'ID: {d.id[:8]}... | Amount: {d.amount} | is_recurring: {d.is_recurring} | recurring_donation_id: {d.recurring_donation_id} | Created: {d.created_at}')

print('\n=== RECENT RECURRING SETUPS ===')
recurring = db.query(RecurringDonation).order_by(desc(RecurringDonation.created_at)).limit(5).all()
for r in recurring:
    print(f'ID: {r.id[:8]}... | Amount: {r.amount} | Frequency: {r.frequency} | Next: {r.next_payment_date} | Status: {r.status}')

db.close()
