"""
Populate Navgraha (Nine Planets) NGO Tags

This script tags existing NGOs with planetary associations for Vedic astrology
remediation recommendations.

Usage:
    python populate_navgraha_ngos.py
"""

import sys
import uuid
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.models.ngo_dasha_tag import NGODashaTag
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping

# Navgraha (Nine Planets) in Sanskrit
NAVAGRAHAS = [
    "Surya",    # Sun
    "Chandra",  # Moon
    "Mangal",   # Mars
    "Budh",     # Mercury
    "Guru",     # Jupiter
    "Shukra",   # Venus
    "Shani",    # Saturn
    "Rahu",     # North Node
    "Ketu"      # South Node
]

# Cause to Planet mapping
# This maps NGO causes to planets that benefit from donations to those causes
CAUSE_PLANET_MAPPING = {
    "Education": ["Budh", "Guru"],  # Mercury (intellect), Jupiter (wisdom)
    "Healthcare": ["Surya", "Chandra"],  # Sun (vitality), Moon (health)
    "Environment": ["Shukra", "Chandra"],  # Venus (nature), Moon (water)
    "Animal Welfare": ["Shukra", "Guru"],  # Venus (compassion), Jupiter (dharma)
    "Women Empowerment": ["Chandra", "Shukra"],  # Moon (feminine), Venus (beauty/arts)
    "Child Welfare": ["Chandra", "Guru"],  # Moon (nurturing), Jupiter (growth)
    "Elderly Care": ["Shani", "Guru"],  # Saturn (elders), Jupiter (wisdom)
    "Disaster Relief": ["Mangal", "Surya"],  # Mars (courage), Sun (strength)
    "Poverty Alleviation": ["Guru", "Shani"],  # Jupiter (prosperity), Saturn (karma)
    "Arts & Culture": ["Shukra", "Budh"],  # Venus (arts), Mercury (communication)
}

# Additional planet associations for specific NGO characteristics
# These can be used for NGOs that don't fit standard causes
PLANET_CHARACTERISTICS = {
    "Surya": ["leadership", "government", "authority", "health", "vitality"],
    "Chandra": ["mental health", "water", "agriculture", "women", "children"],
    "Mangal": ["sports", "military", "police", "surgery", "emergency"],
    "Budh": ["education", "communication", "technology", "youth", "commerce"],
    "Guru": ["religion", "philosophy", "law", "teaching", "counseling"],
    "Shukra": ["arts", "music", "beauty", "luxury", "relationships"],
    "Shani": ["labor", "mining", "elderly", "chronic illness", "karma"],
    "Rahu": ["innovation", "foreign", "unconventional", "research", "mystery"],
    "Ketu": ["spirituality", "moksha", "isolation", "occult", "liberation"]
}


def populate_navgraha_tags(db: Session):
    """Populate NGO Dasha Tags for existing NGOs"""
    
    print("🔮 Starting Navgraha NGO Tag Population...")
    print("=" * 60)
    
    # Get all approved NGOs
    ngos = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED).all()
    
    if not ngos:
        print("❌ No approved NGOs found in database!")
        print("   Please run populate_himachal_ngos.py or populate_test_ngos.py first")
        return
    
    print(f"📊 Found {len(ngos)} approved NGOs")
    print()
    
    tags_created = 0
    ngos_tagged = 0
    
    for ngo in ngos:
        ngo_planets = set()
        
        # Map based on primary cause (causes is a JSON array)
        if ngo.causes and isinstance(ngo.causes, list) and len(ngo.causes) > 0:
            primary_cause = ngo.causes[0]  # Use first cause as primary
            if primary_cause in CAUSE_PLANET_MAPPING:
                planets = CAUSE_PLANET_MAPPING[primary_cause]
                ngo_planets.update(planets)
                print(f"✓ {ngo.name[:40]:40} | Cause: {primary_cause:20} → {', '.join(planets)}")
        
        # If no planets assigned yet, assign based on name/description keywords
        if not ngo_planets:
            ngo_text = f"{ngo.name} {ngo.description or ''}".lower()
            
            for planet, keywords in PLANET_CHARACTERISTICS.items():
                if any(keyword in ngo_text for keyword in keywords):
                    ngo_planets.add(planet)
            
            if ngo_planets:
                print(f"✓ {ngo.name[:40]:40} | Keywords → {', '.join(ngo_planets)}")
        
        # If still no planets, assign Guru (Jupiter) as default (universal benefic)
        if not ngo_planets:
            ngo_planets.add("Guru")
            print(f"✓ {ngo.name[:40]:40} | Default → Guru")
        
        # Create tags for each planet
        for planet in ngo_planets:
            # Check if tag already exists
            existing_tag = db.query(NGODashaTag).filter(
                NGODashaTag.ngo_id == ngo.id,
                NGODashaTag.planet == planet
            ).first()
            
            if not existing_tag:
                tag = NGODashaTag(
                    id=str(uuid.uuid4()),
                    ngo_id=ngo.id,
                    planet=planet
                )
                db.add(tag)
                tags_created += 1
        
        ngos_tagged += 1
    
    # Commit all tags
    try:
        db.commit()
        print()
        print("=" * 60)
        print(f"✅ Successfully created {tags_created} Navgraha tags")
        print(f"✅ Tagged {ngos_tagged} NGOs")
        print()
        
        # Show summary by planet
        print("📊 Tags by Planet:")
        print("-" * 60)
        for planet in NAVAGRAHAS:
            count = db.query(NGODashaTag).filter(NGODashaTag.planet == planet).count()
            print(f"   {planet:10} : {count:3} NGOs")
        
        print()
        print("🎉 Navgraha NGO tagging complete!")
        print()
        print("You can now query NGOs by planet:")
        print("   GET /search/ngos?dasha_planet=Mangal")
        print("   GET /search/ngos?dasha_planet=Guru")
        print("   etc.")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error committing tags: {e}")
        raise


def verify_tags(db: Session):
    """Verify that tags were created correctly"""
    print()
    print("🔍 Verifying Navgraha tags...")
    print("-" * 60)
    
    total_tags = db.query(NGODashaTag).count()
    print(f"Total tags in database: {total_tags}")
    
    if total_tags == 0:
        print("⚠️  No tags found!")
        return False
    
    # Check each planet
    for planet in NAVAGRAHAS:
        count = db.query(NGODashaTag).filter(NGODashaTag.planet == planet).count()
        if count > 0:
            # Get one example NGO
            tag = db.query(NGODashaTag).filter(NGODashaTag.planet == planet).first()
            ngo = db.query(NGO).filter(NGO.id == tag.ngo_id).first()
            print(f"✓ {planet:10} : {count:3} NGOs (e.g., {ngo.name[:30]})")
    
    print()
    print("✅ Verification complete!")
    return True


def main():
    """Main function"""
    print()
    print("=" * 60)
    print("  NAVGRAHA NGO TAG POPULATION SCRIPT")
    print("=" * 60)
    print()
    
    db = SessionLocal()
    
    try:
        # Populate tags
        populate_navgraha_tags(db)
        
        # Verify
        verify_tags(db)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()
    
    print()
    print("=" * 60)
    print("  SCRIPT COMPLETE")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
