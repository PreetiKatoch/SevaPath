#!/usr/bin/env python3
"""
Data Migration Script: Migrate from dual-matching to admin-centric approach

This script:
1. Migrates REMEDY_TO_CAUSES_MAPPING constant to remedies table
2. Migrates ngo_dasha_tags to ngo_remedy_mappings
3. Updates existing donations: set fulfillment_status='completed'
4. Updates existing donors: set dasha_source='calculated'

Requirements: BR-2.2
"""
import sys
import os
from decimal import Decimal
import uuid

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from src.database import SessionLocal, engine
from src.models.remedy import Remedy
from src.models.ngo_remedy_mapping import NGORemedyMapping
from src.models.ngo_dasha_tag import NGODashaTag
from src.models.donation import Donation
from src.models.donor import Donor
from src.models.ngo import NGO


# REMEDY_TO_CAUSES_MAPPING from planetary_mapping_service.py
REMEDY_TO_CAUSES_MAPPING = {
    # Jupiter remedies
    'yellow chana dal': ['Children_education', 'Children_nutrition'],
    'chana dal': ['Children_education', 'Children_nutrition'],
    'channa dal': ['Children_education', 'Children_nutrition'],
    'turmeric': ['Children_education', 'Children_nutrition'],
    'bananas': ['Children_nutrition'],
    'books': ['Children_education'],
    
    # Sun remedies
    'wheat': ['Orphanage'],
    'jaggery': ['Orphanage'],
    'copper vessel': ['Temple_trust'],
    'red cloth': ['Temple_trust'],
    
    # Moon remedies
    'rice': ['Old_age_home'],
    'milk': ['Animal_care'],
    'white sweets': ['Old_age_home'],
    'water pot': ['Old_age_home'],
    'cow': ['Cow_care', 'Animal_care'],
    'dog': ['Stray_dogs', 'Animal_care'],
    
    # Mars remedies
    'red lentils': ['Orphanage'],
    'masoor': ['Orphanage'],
    'tools': ['Skill_development'],
    'hammer': ['Skill_development'],
    'brown dog': ['Animal_care'],
    
    # Mercury remedies
    'stationery': ['Children_education'],
    'birds': ['Bird_care'],
    'moong dal': ['Temple_trust', 'Bird_care'],
    'grains': ['Temple_trust', 'Bird_care'],
    
    # Venus remedies
    'white clothes': ['Women_skill'],
    'stitching': ['Women_skill'],
    'perfume': ['Women_skill'],
    'peda': ['Cow_care'],
    'roti': ['Cow_care', 'Stray_dogs'],
    
    # Saturn remedies
    'black sesame': ['Old_age_home'],
    'mustard oil': ['Old_age_home'],
    'footwear': ['Disability'],
    'blankets': ['Old_age_home', 'Disability'],
    'wheelchair': ['Disability'],
    'walking sticks': ['Disability'],
    'hearing aids': ['Disability'],
    'prosthetics': ['Disability'],
    'audio books': ['Disability'],
    'braille books': ['Disability'],
    'physiotherapy': ['Disability'],
    'black dog': ['Stray_dogs'],
    
    # Rahu remedies
    'black gram': ['Orphanage'],
    'urad': ['Orphanage'],
    'coconut': ['Temple_trust'],
    'electronics recycling': ['Skill_development'],
    'waste management': ['Sanitation', 'Skill_development'],
    
    # Ketu remedies
    'mixed grains': ['Old_age_home', 'Animal_care'],
    'brown blankets': ['Old_age_home'],
    'spiritual books': ['Old_age_home'],
    'mixed color dogs': ['Stray_dogs'],
}

# Planet to remedy mapping (reverse engineered from the causes)
PLANET_REMEDY_MAPPING = {
    'Jupiter': ['yellow chana dal', 'chana dal', 'channa dal', 'turmeric', 'bananas', 'books'],
    'Sun': ['wheat', 'jaggery', 'copper vessel', 'red cloth'],
    'Moon': ['rice', 'milk', 'white sweets', 'water pot', 'cow', 'dog'],
    'Mars': ['red lentils', 'masoor', 'tools', 'hammer', 'brown dog'],
    'Mercury': ['stationery', 'birds', 'moong dal', 'grains'],
    'Venus': ['white clothes', 'stitching', 'perfume', 'peda', 'roti'],
    'Saturn': ['black sesame', 'mustard oil', 'footwear', 'blankets', 'wheelchair', 
                'walking sticks', 'hearing aids', 'prosthetics', 'audio books', 
                'braille books', 'physiotherapy', 'black dog'],
    'Rahu': ['black gram', 'urad', 'coconut', 'electronics recycling', 'waste management'],
    'Ketu': ['mixed grains', 'brown blankets', 'spiritual books', 'mixed color dogs'],
}

# Base prices for remedies (estimated in INR)
BASE_PRICES = {
    'yellow chana dal': 100, 'chana dal': 100, 'channa dal': 100,
    'turmeric': 50, 'bananas': 50, 'books': 200,
    'wheat': 100, 'jaggery': 80, 'copper vessel': 500, 'red cloth': 150,
    'rice': 100, 'milk': 60, 'white sweets': 100, 'water pot': 200,
    'cow': 5000, 'dog': 2000,
    'red lentils': 120, 'masoor': 120, 'tools': 500, 'hammer': 300, 'brown dog': 2000,
    'stationery': 150, 'birds': 500, 'moong dal': 100, 'grains': 80,
    'white clothes': 300, 'stitching': 200, 'perfume': 150, 'peda': 100, 'roti': 50,
    'black sesame': 80, 'mustard oil': 100, 'footwear': 300, 'blankets': 400,
    'wheelchair': 5000, 'walking sticks': 500, 'hearing aids': 3000,
    'prosthetics': 10000, 'audio books': 300, 'braille books': 500,
    'physiotherapy': 1000, 'black dog': 2000,
    'black gram': 100, 'urad': 100, 'coconut': 50,
    'electronics recycling': 500, 'waste management': 1000,
    'mixed grains': 100, 'brown blankets': 400, 'spiritual books': 200,
    'mixed color dogs': 2000,
}


def migrate_remedies_to_table(db: Session) -> dict:
    """
    Migrate REMEDY_TO_CAUSES_MAPPING to remedies table
    
    Returns:
        Dictionary mapping (planet, item) to remedy_id
    """
    print("\n=== Step 1: Migrating REMEDY_TO_CAUSES_MAPPING to remedies table ===")
    
    remedy_map = {}
    created_count = 0
    skipped_count = 0
    
    for planet, remedy_items in PLANET_REMEDY_MAPPING.items():
        for item in remedy_items:
            # Check if remedy already exists
            existing = db.query(Remedy).filter(
                Remedy.planet == planet,
                Remedy.item == item
            ).first()
            
            if existing:
                print(f"  ⏭️  Skipping existing remedy: {planet} - {item}")
                remedy_map[(planet, item)] = existing.id
                skipped_count += 1
                continue
            
            # Create new remedy
            remedy_id = str(uuid.uuid4())
            base_price = Decimal(str(BASE_PRICES.get(item, 100)))
            
            remedy = Remedy(
                id=remedy_id,
                planet=planet,
                item=item,
                quantity='1',
                unit='unit',
                base_price_inr=base_price,
                priority=1,
                is_active=True
            )
            
            db.add(remedy)
            remedy_map[(planet, item)] = remedy_id
            created_count += 1
            print(f"  ✅ Created remedy: {planet} - {item} (₹{base_price})")
    
    db.commit()
    print(f"\n✅ Remedies migration complete: {created_count} created, {skipped_count} skipped")
    return remedy_map


def migrate_ngo_dasha_tags(db: Session, remedy_map: dict) -> None:
    """
    Migrate ngo_dasha_tags to ngo_remedy_mappings
    
    Args:
        remedy_map: Dictionary mapping (planet, item) to remedy_id
    """
    print("\n=== Step 2: Migrating ngo_dasha_tags to ngo_remedy_mappings ===")
    
    # Get all ngo_dasha_tags
    dasha_tags = db.query(NGODashaTag).all()
    print(f"Found {len(dasha_tags)} dasha tags to migrate")
    
    created_count = 0
    skipped_count = 0
    
    for tag in dasha_tags:
        planet = tag.planet
        ngo_id = tag.ngo_id
        
        # Verify NGO exists
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            print(f"  ⚠️  Warning: NGO {ngo_id} not found, skipping tag {tag.id}")
            continue
        
        # Get all remedies for this planet
        planet_remedies = PLANET_REMEDY_MAPPING.get(planet, [])
        
        if not planet_remedies:
            print(f"  ⚠️  Warning: No remedies found for planet {planet}")
            continue
        
        # Create ngo_remedy_mapping for each remedy of this planet
        for item in planet_remedies:
            remedy_id = remedy_map.get((planet, item))
            
            if not remedy_id:
                print(f"  ⚠️  Warning: Remedy not found for {planet} - {item}")
                continue
            
            # Check if mapping already exists
            existing = db.query(NGORemedyMapping).filter(
                NGORemedyMapping.ngo_id == ngo_id,
                NGORemedyMapping.remedy_id == remedy_id
            ).first()
            
            if existing:
                skipped_count += 1
                continue
            
            # Create new mapping
            mapping = NGORemedyMapping(
                id=str(uuid.uuid4()),
                ngo_id=ngo_id,
                remedy_id=remedy_id,
                status='approved',
                mapping_reason='Migrated from dasha tags',
                is_active=True
            )
            
            db.add(mapping)
            created_count += 1
        
        print(f"  ✅ Migrated tag for NGO {ngo.name} ({planet})")
    
    db.commit()
    print(f"\n✅ NGO dasha tags migration complete: {created_count} mappings created, {skipped_count} skipped")


def update_existing_donations(db: Session) -> None:
    """
    Update existing donations:
    - Set fulfillment_status='completed' for all existing donations
    - Set dasha_source='calculated' if NULL
    """
    print("\n=== Step 3: Updating existing donations ===")
    
    # Check if fulfillment_status column exists
    from sqlalchemy import inspect
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('donations')]
    
    if 'fulfillment_status' not in columns:
        print("  ⚠️  Warning: fulfillment_status column not found in donations table")
        print("  ℹ️  Run migration 016 first to add this column")
        return
    
    # Update donations
    donations = db.query(Donation).all()
    updated_count = 0
    
    for donation in donations:
        # Set fulfillment_status if not already set
        if not hasattr(donation, 'fulfillment_status') or donation.fulfillment_status is None:
            donation.fulfillment_status = 'completed'
            updated_count += 1
        
        # Set dasha_source if NULL
        if not hasattr(donation, 'dasha_source') or donation.dasha_source is None:
            donation.dasha_source = 'calculated'
    
    db.commit()
    print(f"✅ Updated {updated_count} donations with fulfillment_status='completed'")


def update_existing_donors(db: Session) -> None:
    """
    Update existing donors:
    - Set dasha_source='calculated' for all donors where NULL
    """
    print("\n=== Step 4: Updating existing donors ===")
    
    donors = db.query(Donor).filter(
        (Donor.dasha_source == None) | (Donor.dasha_source == '')
    ).all()
    
    updated_count = 0
    for donor in donors:
        donor.dasha_source = 'calculated'
        updated_count += 1
    
    db.commit()
    print(f"✅ Updated {updated_count} donors with dasha_source='calculated'")


def main():
    """Main migration function"""
    print("=" * 70)
    print("DATA MIGRATION: Dual-matching → Admin-centric approach")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Step 1: Migrate remedies
        remedy_map = migrate_remedies_to_table(db)
        
        # Step 2: Migrate ngo_dasha_tags
        migrate_ngo_dasha_tags(db, remedy_map)
        
        # Step 3: Update donations
        update_existing_donations(db)
        
        # Step 4: Update donors
        update_existing_donors(db)
        
        print("\n" + "=" * 70)
        print("✅ MIGRATION COMPLETED SUCCESSFULLY")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ ERROR: Migration failed: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
