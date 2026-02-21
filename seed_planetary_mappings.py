"""Seed planetary mappings from template file"""
import json
import uuid
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping


def load_template():
    """Load NGO tags template from JSON file"""
    with open('ngo_tags_template.json', 'r', encoding='utf-8') as f:
        return json.load(f)


def seed_planetary_mappings(db: Session):
    """
    Seed planetary remedy mappings from template
    
    Args:
        db: Database session
    """
    template = load_template()
    
    print("Seeding planetary remedy mappings...")
    
    for planet_data in template['planets']:
        # Check if mapping already exists
        existing = db.query(PlanetaryRemedyMapping).filter(
            PlanetaryRemedyMapping.planet == planet_data['name']
        ).first()
        
        if existing:
            print(f"  Updating {planet_data['name']}...")
            # Update existing mapping
            existing.associated_causes = planet_data['ngo_tags']
            existing.remedy_items = [
                {
                    'name': item,
                    'quantity': 1,
                    'unit': 'item',
                    'base_price_inr': 0
                }
                for item in planet_data['donation_items']
            ]
            existing.description = f"{planet_data['sanskrit_name']} - {planet_data['modern_interpretation']}"
        else:
            print(f"  Creating {planet_data['name']}...")
            # Create new mapping
            mapping = PlanetaryRemedyMapping(
                id=str(uuid.uuid4()),
                planet=planet_data['name'],
                associated_causes=planet_data['ngo_tags'],
                remedy_items=[
                    {
                        'name': item,
                        'quantity': 1,
                        'unit': 'item',
                        'base_price_inr': 0
                    }
                    for item in planet_data['donation_items']
                ],
                description=f"{planet_data['sanskrit_name']} - {planet_data['modern_interpretation']}"
            )
            db.add(mapping)
    
    db.commit()
    print("✓ Planetary mappings seeded successfully")


def main():
    """Main execution"""
    db = SessionLocal()
    try:
        seed_planetary_mappings(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
