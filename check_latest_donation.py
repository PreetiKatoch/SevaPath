"""Check the latest donation details"""
from src.database import SessionLocal
from src.models.donation import Donation, RecurringDonation
from sqlalchemy import desc

db = SessionLocal()

print('=== LATEST DONATION (₹11) ===')
donation = db.query(Donation).order_by(desc(Donation.created_at)).first()
print(f'ID: {donation.id}')
print(f'Amount: ₹{donation.amount}')
print(f'recurring_donation_id: {donation.recurring_donation_id}')
print(f'is_recurring: {donation.is_recurring}')
print(f'Status: {donation.status}')
print(f'Created: {donation.created_at}')

if donation.recurring_donation_id:
    print('\n=== LINKED RECURRING SETUP ===')
    recurring = db.query(RecurringDonation).filter(
        RecurringDonation.id == donation.recurring_donation_id
    ).first()
    if recurring:
        print(f'✅ Found recurring setup!')
        print(f'ID: {recurring.id}')
        print(f'Amount: ₹{recurring.amount}')
        print(f'Status: {recurring.status}')
    else:
        print('❌ Recurring setup NOT found in database!')
else:
    print('\n❌ recurring_donation_id is NULL - not linked!')

db.close()
