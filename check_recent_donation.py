"""Check the most recent donation status and receipt"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from src.models.donation import Donation
from src.models.receipt import Receipt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get database URL
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in environment")
    sys.exit(1)

# Create engine and session
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    # Get the most recent donation
    recent_donation = db.query(Donation).order_by(desc(Donation.created_at)).first()
    
    if not recent_donation:
        print("No donations found in database")
    else:
        print(f"\n=== MOST RECENT DONATION ===")
        print(f"ID: {recent_donation.id}")
        print(f"Transaction ID: {recent_donation.transaction_id}")
        print(f"Status: {recent_donation.status}")
        print(f"Amount: {recent_donation.amount}")
        print(f"Created: {recent_donation.created_at}")
        print(f"Completed: {recent_donation.completed_at}")
        print(f"Receipt ID: {recent_donation.receipt_id}")
        
        # Check if receipt exists
        if recent_donation.receipt_id:
            receipt = db.query(Receipt).filter(Receipt.id == recent_donation.receipt_id).first()
            if receipt:
                print(f"\n=== RECEIPT INFO ===")
                print(f"Receipt ID: {receipt.id}")
                print(f"File Path: {receipt.receipt_file_path}")
                print(f"File Exists: {os.path.exists(receipt.receipt_file_path) if receipt.receipt_file_path else False}")
            else:
                print(f"\nWARNING: Receipt ID {recent_donation.receipt_id} not found in database")
        else:
            print("\nNo receipt generated yet for this donation")
        
        # Get last 5 donations for context
        print(f"\n=== LAST 5 DONATIONS ===")
        recent_donations = db.query(Donation).order_by(desc(Donation.created_at)).limit(5).all()
        for i, d in enumerate(recent_donations, 1):
            print(f"{i}. ID: {d.id[:8]}... | Status: {d.status} | Amount: {d.amount} | Receipt: {'Yes' if d.receipt_id else 'No'}")

finally:
    db.close()
