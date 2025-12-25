"""
Update planetary remedy mappings with detailed remedy items as per task 15.2

This script updates the existing planetary_remedy_mappings table with the
detailed remedy items specified in the requirements.
"""

from src.database import SessionLocal
from sqlalchemy import text
from datetime import datetime


def update_planetary_mappings():
    """Update planetary remedy mappings with detailed items"""
    db = SessionLocal()
    
    try:
        print("Updating planetary remedy mappings...")
        
        # Updated planetary data with detailed remedy items
        updates = [
            {
                'planet': 'Sun',
                'associated_causes': ['Education', 'Leadership Development'],
                'remedy_items': [
                    {'name': 'Wheat', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 100},
                    {'name': 'Copper Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 500},
                    {'name': 'School Bags', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 400},
                    {'name': 'Stationery Set', 'quantity': 1, 'unit': 'set', 'base_price_inr': 300},
                    {'name': 'Heaters for Winter in Schools', 'quantity': 1, 'unit': 'item', 'base_price_inr': 2000},
                    {'name': 'Roof Repair Materials for Schools', 'quantity': 1, 'unit': 'set', 'base_price_inr': 5000}
                ],
                'description': 'Sun (Surya) represents authority, leadership, and vitality. Donations support education and leadership causes.'
            },
            {
                'planet': 'Moon',
                'associated_causes': ['Healthcare', 'Women Empowerment', 'Child Welfare'],
                'remedy_items': [
                    {'name': 'White Rice', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 200},
                    {'name': 'Milk Products', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 300},
                    {'name': 'Silver Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 1000},
                    {'name': 'Winter Clothing for Children', 'quantity': 1, 'unit': 'set', 'base_price_inr': 800},
                    {'name': 'Cerelac/Child Nutrition', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 400},
                    {'name': 'New Mother Health Nutrition', 'quantity': 1, 'unit': 'package', 'base_price_inr': 600},
                    {'name': 'Women Sanitary Pads', 'quantity': 10, 'unit': 'packs', 'base_price_inr': 500}
                ],
                'description': 'Moon (Chandra) represents emotions, mind, and nurturing. Donations support healthcare for children and women causes including nutrition and sanitary products.'
            },
            {
                'planet': 'Mars',
                'associated_causes': ['Disaster Relief', 'Emergency Services'],
                'remedy_items': [
                    {'name': 'Red Lentils (Masoor Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 150},
                    {'name': 'Jaggery (Gur)', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 120},
                    {'name': 'Red Clothes/Jackets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 600},
                    {'name': 'Red Blankets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
                ],
                'description': 'Mars (Mangal) represents energy, courage, and action. Donations support emergency and disaster relief with red clothing items.'
            },
            {
                'planet': 'Mercury',
                'associated_causes': ['Education', 'Communication'],
                'remedy_items': [
                    {'name': 'Green Gram (Moong Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 180},
                    {'name': 'Emerald (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 3000},
                    {'name': 'Green Blankets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500},
                    {'name': 'Food at Temple Langar', 'quantity': 1, 'unit': 'meal service', 'base_price_inr': 1000},
                    {'name': 'Food at Community Centers', 'quantity': 1, 'unit': 'meal service', 'base_price_inr': 1000}
                ],
                'description': 'Mercury (Budh) represents intellect, communication, and learning. Donations support education and communication causes including community food services.'
            },
            {
                'planet': 'Jupiter',
                'associated_causes': ['Education', 'Child Welfare', 'Religious'],
                'remedy_items': [
                    {'name': 'Yellow Channa Dal (Bengal Gram)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 120},
                    {'name': 'Turmeric (Haldi)', 'quantity': 1, 'unit': 'kg', 'base_price_inr': 300},
                    {'name': 'Gold (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 5000}
                ],
                'description': 'Jupiter (Brihaspati/Guru) represents wisdom, knowledge, and spirituality. Donations support education, child welfare, and religious causes.'
            },
            {
                'planet': 'Venus',
                'associated_causes': ['Arts and Culture', 'Women Empowerment'],
                'remedy_items': [
                    {'name': 'White Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                    {'name': 'Sugar', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 100},
                    {'name': 'Diamond (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 10000}
                ],
                'description': 'Venus (Shukra) represents beauty, arts, and luxury. Donations support arts, culture, and women empowerment causes.'
            },
            {
                'planet': 'Saturn',
                'associated_causes': ['Labor Welfare', 'Elderly Care'],
                'remedy_items': [
                    {'name': 'Black Gram (Urad Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 160},
                    {'name': 'Iron Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 300},
                    {'name': 'Hospital Treatment for Elderly', 'quantity': 1, 'unit': 'service', 'base_price_inr': 5000},
                    {'name': 'Dentures for Elderly', 'quantity': 1, 'unit': 'set', 'base_price_inr': 3000},
                    {'name': 'Walking Sticks', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
                ],
                'description': 'Saturn (Shani) represents discipline, hard work, and service. Donations support labor welfare and elderly care including medical treatment and mobility aids.'
            },
            {
                'planet': 'Rahu',
                'associated_causes': ['Technology', 'Innovation', 'Infrastructure'],
                'remedy_items': [
                    {'name': 'Blue/Black Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                    {'name': 'Road Construction/Repair Donation', 'quantity': 1, 'unit': 'service', 'base_price_inr': 10000},
                    {'name': 'Eye Surgery for Poor and Elderly', 'quantity': 1, 'unit': 'surgery', 'base_price_inr': 15000}
                ],
                'description': 'Rahu represents innovation, technology, and unconventional paths. Donations support technology, road infrastructure, and eye surgery for the poor and elderly.'
            },
            {
                'planet': 'Ketu',
                'associated_causes': ['Spiritual Development', 'Disability Support'],
                'remedy_items': [
                    {'name': 'Multi-colored Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                    {'name': 'Wheelchair for Disabled', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 8000},
                    {'name': 'Crutches', 'quantity': 1, 'unit': 'pair', 'base_price_inr': 1000},
                    {'name': 'Walking Sticks for Disabled', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
                ],
                'description': 'Ketu represents spirituality, detachment, and liberation. Donations support spiritual causes and help disabled people with mobility aids.'
            }
        ]
        
        # Update each planet
        for update_data in updates:
            planet = update_data['planet']
            print(f"\nUpdating {planet}...")
            
            # Update the record
            import json
            db.execute(
                text("""
                    UPDATE planetary_remedy_mappings
                    SET associated_causes = CAST(:causes AS jsonb),
                        remedy_items = CAST(:items AS jsonb),
                        description = :description,
                        updated_at = :updated_at
                    WHERE planet = :planet
                """),
                {
                    'planet': planet,
                    'causes': json.dumps(update_data['associated_causes']),
                    'items': json.dumps(update_data['remedy_items']),
                    'description': update_data['description'],
                    'updated_at': datetime.utcnow()
                }
            )
            
            print(f"  ✓ Updated {planet} with {len(update_data['remedy_items'])} remedy items")
        
        db.commit()
        print("\n✓ All planetary mappings updated successfully!")
        
        # Verify the updates
        print("\nVerifying updates...")
        result = db.execute(text("""
            SELECT planet, 
                   jsonb_array_length(remedy_items) as item_count,
                   jsonb_array_length(associated_causes) as cause_count
            FROM planetary_remedy_mappings
            ORDER BY planet
        """))
        
        print("\nPlanet Summary:")
        print("-" * 60)
        for row in result:
            print(f"  {row[0]:<10} - {row[1]} remedy items, {row[2]} causes")
        
    except Exception as e:
        print(f"\n✗ Error updating planetary mappings: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    update_planetary_mappings()
