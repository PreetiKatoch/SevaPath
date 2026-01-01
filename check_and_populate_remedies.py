"""
Check if planetary remedy mappings exist and populate if needed
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from decimal import Decimal

def check_and_populate():
    db = SessionLocal()
    try:
        # Check if we have any remedy mappings
        count = db.query(PlanetaryRemedyMapping).count()
        print(f"Found {count} planetary remedy mappings in database")
        
        if count == 0:
            print("\nNo remedy mappings found. Populating with sample data...")
            
            # Sample remedy mappings for each planet
            remedies = [
                # Sun
                {"planet": "Sun", "remedy_item": "Wheat", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("50"), "associated_cause": "Education"},
                {"planet": "Sun", "remedy_item": "Jaggery", "quantity": 0.5, "unit": "kg", "base_price_inr": Decimal("40"), "associated_cause": "Health"},
                
                # Moon
                {"planet": "Moon", "remedy_item": "White Rice", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("60"), "associated_cause": "Food Security"},
                {"planet": "Moon", "remedy_item": "Milk", "quantity": 1.0, "unit": "liter", "base_price_inr": Decimal("50"), "associated_cause": "Child Welfare"},
                
                # Mars
                {"planet": "Mars", "remedy_item": "Red Lentils", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("80"), "associated_cause": "Food Security"},
                {"planet": "Mars", "remedy_item": "Jaggery", "quantity": 0.5, "unit": "kg", "base_price_inr": Decimal("40"), "associated_cause": "Health"},
                
                # Mercury
                {"planet": "Mercury", "remedy_item": "Green Moong Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("100"), "associated_cause": "Education"},
                {"planet": "Mercury", "remedy_item": "Books", "quantity": 5.0, "unit": "books", "base_price_inr": Decimal("200"), "associated_cause": "Education"},
                
                # Jupiter
                {"planet": "Jupiter", "remedy_item": "Yellow Channa Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("90"), "associated_cause": "Education"},
                {"planet": "Jupiter", "remedy_item": "Turmeric", "quantity": 0.25, "unit": "kg", "base_price_inr": Decimal("100"), "associated_cause": "Health"},
                
                # Venus
                {"planet": "Venus", "remedy_item": "White Sugar", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("45"), "associated_cause": "Arts & Culture"},
                {"planet": "Venus", "remedy_item": "White Cloth", "quantity": 1.0, "unit": "meter", "base_price_inr": Decimal("150"), "associated_cause": "Women Empowerment"},
                
                # Saturn
                {"planet": "Saturn", "remedy_item": "Black Sesame Seeds", "quantity": 0.5, "unit": "kg", "base_price_inr": Decimal("120"), "associated_cause": "Elderly Care"},
                {"planet": "Saturn", "remedy_item": "Mustard Oil", "quantity": 1.0, "unit": "liter", "base_price_inr": Decimal("150"), "associated_cause": "Food Security"},
                
                # Rahu
                {"planet": "Rahu", "remedy_item": "Black Urad Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("110"), "associated_cause": "Food Security"},
                {"planet": "Rahu", "remedy_item": "Blanket", "quantity": 1.0, "unit": "piece", "base_price_inr": Decimal("300"), "associated_cause": "Disaster Relief"},
                
                # Ketu
                {"planet": "Ketu", "remedy_item": "Horse Gram", "quantity": 1.0, "unit": "kg", "base_price_inr": Decimal("70"), "associated_cause": "Food Security"},
                {"planet": "Ketu", "remedy_item": "Sesame Oil", "quantity": 0.5, "unit": "liter", "base_price_inr": Decimal("100"), "associated_cause": "Health"},
            ]
            
            for remedy_data in remedies:
                remedy = PlanetaryRemedyMapping(**remedy_data)
                db.add(remedy)
            
            db.commit()
            print(f"✅ Added {len(remedies)} remedy mappings")
            
            # Verify
            new_count = db.query(PlanetaryRemedyMapping).count()
            print(f"Total remedy mappings now: {new_count}")
        else:
            print("\n✅ Remedy mappings already exist")
            
            # Show sample
            print("\nSample remedy mappings:")
            samples = db.query(PlanetaryRemedyMapping).limit(5).all()
            for remedy in samples:
                print(f"  - {remedy.planet}: {remedy.remedy_item} ({remedy.quantity} {remedy.unit}) - ₹{remedy.base_price_inr}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    check_and_populate()
