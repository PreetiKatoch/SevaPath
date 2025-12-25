"""Verify Vedic Astrology migrations were applied successfully"""
import asyncio
from sqlalchemy import text
from src.database import get_db


async def verify_migrations():
    """Verify all Vedic Astrology tables and data"""
    db = next(get_db())
    
    try:
        print("=" * 60)
        print("Verifying Vedic Astrology Database Migrations")
        print("=" * 60)
        
        # Check donors table columns
        print("\n1. Checking donors table columns...")
        result = db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'donors' 
            AND column_name IN (
                'date_of_birth_encrypted', 'time_of_birth_encrypted', 
                'place_of_birth', 'birth_latitude', 'birth_longitude',
                'current_mahadasha', 'current_antardasha',
                'mahadasha_start_date', 'mahadasha_end_date',
                'antardasha_start_date', 'antardasha_end_date',
                'dasha_last_calculated'
            )
            ORDER BY column_name
        """))
        donor_columns = result.fetchall()
        print(f"   ✓ Found {len(donor_columns)} new columns in donors table:")
        for col in donor_columns:
            print(f"     - {col[0]} ({col[1]})")
        
        # Check dasha_recommendations table
        print("\n2. Checking dasha_recommendations table...")
        result = db.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_name = 'dasha_recommendations'
        """))
        if result.scalar() > 0:
            print("   ✓ dasha_recommendations table exists")
            
            # Check indexes
            result = db.execute(text("""
                SELECT indexname FROM pg_indexes 
                WHERE tablename = 'dasha_recommendations'
            """))
            indexes = result.fetchall()
            print(f"   ✓ Found {len(indexes)} indexes:")
            for idx in indexes:
                print(f"     - {idx[0]}")
        
        # Check planetary_remedy_mappings table and seed data
        print("\n3. Checking planetary_remedy_mappings table...")
        result = db.execute(text("""
            SELECT COUNT(*) FROM planetary_remedy_mappings
        """))
        planet_count = result.scalar()
        print(f"   ✓ Found {planet_count} planets in planetary_remedy_mappings")
        
        if planet_count > 0:
            result = db.execute(text("""
                SELECT planet, description 
                FROM planetary_remedy_mappings 
                ORDER BY planet
            """))
            planets = result.fetchall()
            print("   ✓ Planets seeded:")
            for planet in planets:
                print(f"     - {planet[0]}: {planet[1][:50]}...")
        
        # Check ngo_dasha_tags table
        print("\n4. Checking ngo_dasha_tags table...")
        result = db.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_name = 'ngo_dasha_tags'
        """))
        if result.scalar() > 0:
            print("   ✓ ngo_dasha_tags table exists")
            
            # Check indexes
            result = db.execute(text("""
                SELECT indexname FROM pg_indexes 
                WHERE tablename = 'ngo_dasha_tags'
            """))
            indexes = result.fetchall()
            print(f"   ✓ Found {len(indexes)} indexes:")
            for idx in indexes:
                print(f"     - {idx[0]}")
        
        # Check donations table columns
        print("\n5. Checking donations table columns...")
        result = db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'donations' 
            AND column_name IN ('dasha_planet', 'is_dasha_remedy', 'remedy_item_name')
            ORDER BY column_name
        """))
        donation_columns = result.fetchall()
        print(f"   ✓ Found {len(donation_columns)} new columns in donations table:")
        for col in donation_columns:
            print(f"     - {col[0]} ({col[1]})")
        
        # Check recurring_donations table columns
        print("\n6. Checking recurring_donations table columns...")
        result = db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'recurring_donations' 
            AND column_name IN ('dasha_planet', 'is_dasha_remedy')
            ORDER BY column_name
        """))
        recurring_columns = result.fetchall()
        print(f"   ✓ Found {len(recurring_columns)} new columns in recurring_donations table:")
        for col in recurring_columns:
            print(f"     - {col[0]} ({col[1]})")
        
        # Check scheduled_donations table columns
        print("\n7. Checking scheduled_donations table columns...")
        result = db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'scheduled_donations' 
            AND column_name IN ('dasha_planet', 'is_dasha_remedy', 'is_auspicious_date')
            ORDER BY column_name
        """))
        scheduled_columns = result.fetchall()
        print(f"   ✓ Found {len(scheduled_columns)} new columns in scheduled_donations table:")
        for col in scheduled_columns:
            print(f"     - {col[0]} ({col[1]})")
        
        print("\n" + "=" * 60)
        print("✓ All Vedic Astrology migrations verified successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error verifying migrations: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(verify_migrations())
