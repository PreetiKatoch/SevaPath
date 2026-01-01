"""
Populate planetary remedy mappings - Docker version
Run this inside Docker container
"""
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from decimal import Decimal
import uuid
import json

def populate_remedies():
    db = SessionLocal()
    try:
        # Check if we have any remedy mappings
        count = db.query(PlanetaryRemedyMapping).count()
        print(f"Found {count} planetary remedy mappings in database")
        
        if count > 0:
            print("\n✅ Remedy mappings already exist")
            # Show sample
            print("\nSample remedy mappings:")
            samples = db.query(PlanetaryRemedyMapping).limit(5).all()
            for remedy in samples:
                print(f"  - {remedy.planet}: {json.dumps(remedy.remedy_items)}")
            return
        
        print("\nNo remedy mappings found. Populating with data...")
        
        # Planetary remedy mappings with causes and remedy items
        mappings = [
            {
                "id": str(uuid.uuid4()),
                "planet": "Sun",
                "associated_causes": ["Education", "Health"],
                "remedy_items": [
                    {"name": "Wheat", "quantity": 1.0, "unit": "kg", "base_price_inr": 50},
                    {"name": "Jaggery", "quantity": 0.5, "unit": "kg", "base_price_inr": 40}
                ],
                "description": "Sun represents authority, leadership, and vitality."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Moon",
                "associated_causes": ["Food Security", "Child Welfare"],
                "remedy_items": [
                    {"name": "White Rice", "quantity": 1.0, "unit": "kg", "base_price_inr": 60},
                    {"name": "Milk", "quantity": 1.0, "unit": "liter", "base_price_inr": 50}
                ],
                "description": "Moon governs emotions, mind, and nurturing."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Mars",
                "associated_causes": ["Food Security", "Health"],
                "remedy_items": [
                    {"name": "Red Lentils", "quantity": 1.0, "unit": "kg", "base_price_inr": 80},
                    {"name": "Jaggery", "quantity": 0.5, "unit": "kg", "base_price_inr": 40}
                ],
                "description": "Mars symbolizes energy, courage, and action."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Mercury",
                "associated_causes": ["Education"],
                "remedy_items": [
                    {"name": "Green Moong Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": 100},
                    {"name": "Books", "quantity": 5.0, "unit": "books", "base_price_inr": 200}
                ],
                "description": "Mercury rules communication, intellect, and commerce."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Jupiter",
                "associated_causes": ["Education", "Health"],
                "remedy_items": [
                    {"name": "Yellow Channa Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": 90},
                    {"name": "Turmeric", "quantity": 0.25, "unit": "kg", "base_price_inr": 100}
                ],
                "description": "Jupiter represents wisdom, expansion, and spirituality."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Venus",
                "associated_causes": ["Arts & Culture", "Women Empowerment"],
                "remedy_items": [
                    {"name": "White Sugar", "quantity": 1.0, "unit": "kg", "base_price_inr": 45},
                    {"name": "White Cloth", "quantity": 1.0, "unit": "meter", "base_price_inr": 150}
                ],
                "description": "Venus governs love, beauty, and creativity."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Saturn",
                "associated_causes": ["Elderly Care", "Food Security"],
                "remedy_items": [
                    {"name": "Black Sesame Seeds", "quantity": 0.5, "unit": "kg", "base_price_inr": 120},
                    {"name": "Mustard Oil", "quantity": 1.0, "unit": "liter", "base_price_inr": 150}
                ],
                "description": "Saturn symbolizes discipline, responsibility, and karma."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Rahu",
                "associated_causes": ["Food Security", "Disaster Relief"],
                "remedy_items": [
                    {"name": "Black Urad Dal", "quantity": 1.0, "unit": "kg", "base_price_inr": 110},
                    {"name": "Blanket", "quantity": 1.0, "unit": "piece", "base_price_inr": 300}
                ],
                "description": "Rahu represents worldly desires and material success."
            },
            {
                "id": str(uuid.uuid4()),
                "planet": "Ketu",
                "associated_causes": ["Food Security", "Health"],
                "remedy_items": [
                    {"name": "Horse Gram", "quantity": 1.0, "unit": "kg", "base_price_inr": 70},
                    {"name": "Sesame Oil", "quantity": 0.5, "unit": "liter", "base_price_inr": 100}
                ],
                "description": "Ketu symbolizes spirituality and detachment."
            }
        ]
        
        for mapping_data in mappings:
            mapping = PlanetaryRemedyMapping(**mapping_data)
            db.add(mapping)
        
        db.commit()
        print(f"✅ Added {len(mappings)} planetary remedy mappings")
        
        # Verify
        new_count = db.query(PlanetaryRemedyMapping).count()
        print(f"Total remedy mappings now: {new_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_remedies()
