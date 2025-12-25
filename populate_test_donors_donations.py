"""
Populate database with 120 test donors and 150 donations
Donations will be distributed across at least 30 NGOs (20 Maharashtra + 10 outside Maharashtra)
Receipts will be automatically generated for all completed donations
"""

import sys
import uuid
import random
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.donor import Donor, LanguageEnum
from src.models.ngo import NGO, NGOStatus
from src.models.donation import Donation, PaymentMethod, DonationStatus
from src.models.receipt import Receipt
from src.utils.auth import hash_password
from src.models.base import encryption_helper

# Indian first names
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Arnav", "Ayaan", "Krishna", "Ishaan",
    "Shaurya", "Atharv", "Advik", "Pranav", "Reyansh", "Aadhya", "Ananya", "Pari", "Anika", "Ira",
    "Diya", "Saanvi", "Myra", "Sara", "Navya", "Kiara", "Prisha", "Aarohi", "Riya", "Anvi",
    "Rohan", "Aryan", "Kabir", "Dhruv", "Karan", "Yash", "Harsh", "Varun", "Rahul", "Amit",
    "Priya", "Neha", "Pooja", "Anjali", "Sneha", "Divya", "Kavya", "Shreya", "Tanvi", "Ishita",
    "Rajesh", "Suresh", "Mahesh", "Ramesh", "Dinesh", "Ganesh", "Mukesh", "Naresh", "Hitesh", "Jitesh",
    "Sunita", "Geeta", "Meera", "Seema", "Reema", "Veena", "Leela", "Sheela", "Neeta", "Rita",
    "Vikram", "Akash", "Nikhil", "Vishal", "Kunal", "Siddharth", "Abhishek", "Aakash", "Deepak", "Pankaj",
    "Swati", "Nisha", "Rekha", "Usha", "Asha", "Lata", "Mala", "Kamala", "Shanti", "Parvati",
    "Manish", "Ashish", "Rakesh", "Yogesh", "Santosh", "Prakash", "Subhash", "Avinash", "Umesh", "Lokesh",
    "Radha", "Sita", "Gita", "Nita", "Anita", "Sunita", "Kavita", "Lalita", "Savita", "Mamta",
    "Sachin", "Sourav", "Virat", "Rohit", "Ajay", "Vijay", "Sanjay", "Manoj", "Anil", "Sunil"
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Kumar", "Singh", "Gupta", "Reddy", "Rao", "Nair", "Iyer",
    "Joshi", "Desai", "Mehta", "Shah", "Agarwal", "Banerjee", "Chatterjee", "Mukherjee", "Das", "Bose",
    "Kapoor", "Malhotra", "Khanna", "Chopra", "Sethi", "Bhatia", "Arora", "Suri", "Kaur", "Gill",
    "Menon", "Pillai", "Krishnan", "Raman", "Swamy", "Naidu", "Chowdhury", "Ghosh", "Sen", "Dutta",
    "Pandey", "Mishra", "Tiwari", "Dubey", "Shukla", "Yadav", "Thakur", "Chauhan", "Rathore", "Rajput"
]

CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad",
    "Jaipur", "Lucknow", "Kanpur", "Nagpur", "Indore", "Bhopal", "Patna", "Vadodara",
    "Ludhiana", "Agra", "Nashik", "Faridabad", "Meerut", "Rajkot", "Varanasi", "Srinagar"
]

STATES = [
    "Maharashtra", "Delhi", "Karnataka", "Telangana", "Tamil Nadu", "West Bengal", "Gujarat",
    "Rajasthan", "Uttar Pradesh", "Madhya Pradesh", "Bihar", "Punjab", "Haryana"
]

PAYMENT_METHODS = [
    PaymentMethod.GOOGLE_PAY,
    PaymentMethod.PAYTM,
    PaymentMethod.UPI_VPA,
    PaymentMethod.CREDIT_CARD,
    PaymentMethod.DEBIT_CARD,
    PaymentMethod.NET_BANKING
]

# Donation amount ranges (in INR)
DONATION_AMOUNTS = [
    100, 200, 500, 1000, 1500, 2000, 2500, 3000, 5000, 7500, 10000,
    15000, 20000, 25000, 50000, 75000, 100000
]


def generate_phone_number():
    """Generate a random Indian phone number"""
    return f"+919{random.randint(100000000, 999999999)}"


def generate_pan():
    """Generate a random PAN number"""
    letters = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=5))
    digits = ''.join(random.choices('0123456789', k=4))
    last_letter = random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    return f"{letters[:3]}{letters[3]}{letters[4]}{digits}{last_letter}"


def generate_aadhaar():
    """Generate a random Aadhaar number"""
    return ''.join(random.choices('0123456789', k=12))


def create_test_donor(db: Session, index: int) -> Donor:
    """Create a single test donor"""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    name = f"{first_name} {last_name}"
    
    phone = generate_phone_number()
    email = f"testdonor{index}@example.com"
    pan = generate_pan()
    aadhaar = generate_aadhaar()
    
    city = random.choice(CITIES)
    state = random.choice(STATES)
    
    donor = Donor(
        id=str(uuid.uuid4()),
        name=name,
        address=f"{random.randint(1, 999)} Test Street, {city}",
        password_hash=hash_password("TestDonor123!"),
        preferred_language=random.choice(list(LanguageEnum)),
        share_contact_with_ngos=random.choice([True, False]),
        share_contact_with_third_parties=False,
        allow_marketing_communications=random.choice([True, False]),
        is_active=True,
        is_verified=True,  # All test donors are pre-verified
        created_at=datetime.utcnow() - timedelta(days=random.randint(1, 365))
    )
    
    # Set encrypted fields
    donor.pan = pan
    donor.aadhaar = aadhaar
    donor.email = email
    donor.phone_number = phone
    
    return donor


def create_donation(
    db: Session,
    donor: Donor,
    ngo: NGO,
    donation_date: date
) -> tuple[Donation, Receipt]:
    """Create a donation and its receipt"""
    
    # Generate transaction ID
    transaction_id = f"TXN{uuid.uuid4().hex[:12].upper()}"
    
    # Random amount
    amount = random.choice(DONATION_AMOUNTS)
    
    # Random payment method
    payment_method = random.choice(PAYMENT_METHODS)
    
    # Create donation
    donation = Donation(
        id=str(uuid.uuid4()),
        transaction_id=transaction_id,
        donor_id=donor.id,
        ngo_id=ngo.id,
        campaign_id=None,
        recurring_donation_id=None,
        amount=amount,
        currency="INR",
        payment_method=payment_method,
        payment_gateway="test_gateway",
        payment_gateway_transaction_id=f"PG{uuid.uuid4().hex[:10].upper()}",
        status=DonationStatus.COMPLETED,
        is_recurring=False,
        is_anonymous=random.choice([True, False]),
        payment_metadata={
            "test_data": True,
            "payment_method": payment_method.value
        },
        completed_at=donation_date,
        created_at=datetime.combine(donation_date, datetime.min.time())
    )
    
    # Calculate financial year
    if donation_date.month >= 4:
        financial_year = f"{donation_date.year}-{str(donation_date.year + 1)[2:]}"
    else:
        financial_year = f"{donation_date.year - 1}-{str(donation_date.year)[2:]}"
    
    # Create receipt
    receipt = Receipt(
        id=str(uuid.uuid4()),
        transaction_id=transaction_id,
        donor_id=donor.id,
        ngo_id=ngo.id,
        donor_pan=donor.pan,
        donor_name=donor.name,
        ngo_name=ngo.name,
        ngo_registration=ngo.registration_number,
        section_80g_number=f"80G/{random.randint(1000, 9999)}/TEST",
        section_12a_number=f"12A/{random.randint(1000, 9999)}/TEST",
        amount=amount,
        currency="INR",
        donation_date=donation_date,
        financial_year=financial_year,
        receipt_file_url=f"/receipts/receipt_{transaction_id}.pdf",
        receipt_file_path=f"/storage/receipts/receipt_{transaction_id}.pdf",
        template_id=None,
        language="en",
        created_at=datetime.combine(donation_date, datetime.min.time())
    )
    
    # Link receipt to donation
    donation.receipt_id = receipt.id
    
    return donation, receipt


def populate_test_donors_and_donations():
    """Main function to populate test data"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("POPULATING TEST DONORS AND DONATIONS")
        print("=" * 80)
        print()
        
        # Step 1: Get NGOs (20 Maharashtra + 10 outside Maharashtra)
        print("Step 1: Fetching NGOs...")
        
        # Get Maharashtra NGOs
        maharashtra_ngos = db.query(NGO).filter(
            NGO.state == "Maharashtra",
            NGO.status == NGOStatus.APPROVED
        ).all()
        
        # Get non-Maharashtra NGOs
        other_ngos = db.query(NGO).filter(
            NGO.state != "Maharashtra",
            NGO.status == NGOStatus.APPROVED
        ).all()
        
        print(f"  Found {len(maharashtra_ngos)} Maharashtra NGOs")
        print(f"  Found {len(other_ngos)} non-Maharashtra NGOs")
        
        if len(maharashtra_ngos) < 20:
            print(f"  ⚠ Warning: Only {len(maharashtra_ngos)} Maharashtra NGOs available (need 20)")
        
        if len(other_ngos) < 10:
            print(f"  ⚠ Warning: Only {len(other_ngos)} non-Maharashtra NGOs available (need 10)")
        
        # Select NGOs for donations
        selected_maharashtra = maharashtra_ngos[:20] if len(maharashtra_ngos) >= 20 else maharashtra_ngos
        selected_other = other_ngos[:10] if len(other_ngos) >= 10 else other_ngos
        selected_ngos = selected_maharashtra + selected_other
        
        if len(selected_ngos) < 30:
            print(f"  ⚠ Warning: Only {len(selected_ngos)} NGOs available (need 30)")
            print(f"  Proceeding with available NGOs...")
        
        print(f"  [OK] Selected {len(selected_ngos)} NGOs for donations")
        print(f"    - Maharashtra: {len(selected_maharashtra)}")
        print(f"    - Other states: {len(selected_other)}")
        print()
        
        # Step 2: Create 120 test donors
        print("Step 2: Creating 120 test donors...")
        donors = []
        
        for i in range(1, 121):
            donor = create_test_donor(db, i)
            db.add(donor)
            donors.append(donor)
            
            if i % 20 == 0:
                print(f"  Created {i}/120 donors...")
        
        db.commit()
        print(f"  [OK] Successfully created 120 test donors")
        print()
        
        # Step 3: Create 150 donations
        print("Step 3: Creating 150 donations with receipts...")
        
        donations_created = 0
        receipts_created = 0
        
        # Ensure each NGO gets at least one donation
        print(f"  Ensuring each of {len(selected_ngos)} NGOs receives at least 1 donation...")
        
        for ngo in selected_ngos:
            # Pick a random donor
            donor = random.choice(donors)
            
            # Random date in the last 365 days
            days_ago = random.randint(1, 365)
            donation_date = date.today() - timedelta(days=days_ago)
            
            # Create donation and receipt
            donation, receipt = create_donation(db, donor, ngo, donation_date)
            db.add(donation)
            db.add(receipt)
            
            donations_created += 1
            receipts_created += 1
        
        db.commit()
        print(f"  [OK] Created {donations_created} donations (1 per NGO)")
        
        # Create remaining donations randomly
        remaining = 150 - donations_created
        print(f"  Creating {remaining} additional random donations...")
        
        for i in range(remaining):
            # Pick random donor and NGO
            donor = random.choice(donors)
            ngo = random.choice(selected_ngos)
            
            # Random date in the last 365 days
            days_ago = random.randint(1, 365)
            donation_date = date.today() - timedelta(days=days_ago)
            
            # Create donation and receipt
            donation, receipt = create_donation(db, donor, ngo, donation_date)
            db.add(donation)
            db.add(receipt)
            
            donations_created += 1
            receipts_created += 1
            
            if (i + 1) % 30 == 0:
                print(f"  Created {donations_created}/150 donations...")
        
        db.commit()
        print(f"  [OK] Successfully created 150 donations with receipts")
        print()
        
        # Step 4: Generate statistics
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print()
        
        # Donor statistics
        total_donors = len(donors)
        print(f"[OK] Test Donors Created: {total_donors}")
        print()
        
        # Donation statistics
        total_donations = db.query(func.count(Donation.id)).filter(
            Donation.payment_gateway == "test_gateway"
        ).scalar()
        
        total_amount = db.query(func.sum(Donation.amount)).filter(
            Donation.payment_gateway == "test_gateway",
            Donation.status == DonationStatus.COMPLETED
        ).scalar() or 0
        
        print(f"[OK] Donations Created: {total_donations}")
        print(f"  Total Amount: Rs.{total_amount:,.2f}")
        print(f"  Average Amount: Rs.{total_amount/total_donations:,.2f}")
        print()
        
        # Receipt statistics
        total_receipts = db.query(func.count(Receipt.id)).filter(
            Receipt.section_80g_number.like("%/TEST")
        ).scalar()
        print(f"[OK] Receipts Generated: {total_receipts}")
        print()
        
        # NGO distribution
        print("NGO Distribution:")
        print(f"  Maharashtra NGOs: {len(selected_maharashtra)}")
        print(f"  Other State NGOs: {len(selected_other)}")
        print(f"  Total NGOs: {len(selected_ngos)}")
        print()
        
        # Payment method distribution
        print("Payment Method Distribution:")
        for method in PAYMENT_METHODS:
            count = db.query(func.count(Donation.id)).filter(
                Donation.payment_method == method,
                Donation.payment_gateway == "test_gateway"
            ).scalar()
            print(f"  {method.value}: {count} donations")
        print()
        
        print("=" * 80)
        print("Test Donor Login Credentials:")
        print("  Email: testdonor1@example.com to testdonor120@example.com")
        print("  Password: TestDonor123!")
        print()
        print("Cleanup Instructions:")
        print("  To remove all test data, you'll need to delete:")
        print("  - Donors with email like 'testdonor%@example.com'")
        print("  - Donations with payment_metadata containing 'test_data': true")
        print("  - Receipts with transaction_id like 'TXN%'")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    try:
        success = populate_test_donors_and_donations()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
