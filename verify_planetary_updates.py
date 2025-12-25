"""Verify planetary remedy mappings updates"""

from src.database import SessionLocal
from sqlalchemy import text
import json


def verify_updates():
    """Verify the planetary remedy mappings have been updated"""
    db = SessionLocal()
    
    try:
        print("\nVerifying Planetary Remedy Mappings Updates")
        print("=" * 80)
        
        # Get all planets
        result = db.execute(text("""
            SELECT planet, associated_causes, remedy_items, description
            FROM planetary_remedy_mappings
            ORDER BY planet
        """))
        
        for row in result:
            planet = row[0]
            causes = json.loads(row[1]) if isinstance(row[1], str) else row[1]
            items = json.loads(row[2]) if isinstance(row[2], str) else row[2]
            description = row[3]
            
            print(f"\n{planet}")
            print("-" * 80)
            print(f"Description: {description}")
            print(f"\nAssociated Causes ({len(causes)}):")
            for cause in causes:
                print(f"  • {cause}")
            
            print(f"\nRemedy Items ({len(items)}):")
            for item in items:
                print(f"  • {item['name']} ({item['quantity']} {item['unit']}) - ₹{item['base_price_inr']}")
        
        print("\n" + "=" * 80)
        print("✓ Verification complete!")
        
    finally:
        db.close()


if __name__ == "__main__":
    verify_updates()
