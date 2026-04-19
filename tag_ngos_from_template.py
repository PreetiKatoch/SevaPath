"""Tag NGOs with dasha tags based on template"""
import json
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.ngo import NGO
from src.services.planetary_mapping_service import PlanetaryMappingService


def load_template():
    """Load NGO tags template from JSON file"""
    with open('ngo_tags_template.json', 'r', encoding='utf-8') as f:
        return json.load(f)


def tag_ngos_from_template(db: Session):
    """
    Tag NGOs with dasha tags based on their causes matching template tags
    
    Args:
        db: Database session
    """
    template = load_template()
    service = PlanetaryMappingService(db)
    
    # Get all approved NGOs
    ngos = db.query(NGO).filter(NGO.status == 'approved').all()
    
    print(f"Found {len(ngos)} approved NGOs")
    print("Tagging NGOs based on template...")
    
    # Build reverse mapping: tag -> planets
    tag_to_planets = {}
    for planet_data in template['planets']:
        planet_name = planet_data['name']
        for tag in planet_data['ngo_tags']:
            tag_normalized = tag.lower().replace('_', ' ').strip()
            if tag_normalized not in tag_to_planets:
                tag_to_planets[tag_normalized] = []
            tag_to_planets[tag_normalized].append(planet_name)
    
    tagged_count = 0
    
    for ngo in ngos:
        ngo_causes = ngo.causes or []
        matched_planets = set()
        
        # Check each cause against template tags
        for cause in ngo_causes:
            cause_normalized = cause.lower().replace('_', ' ').strip()
            
            # Check for exact match
            if cause_normalized in tag_to_planets:
                matched_planets.update(tag_to_planets[cause_normalized])
            else:
                # Check for partial match
                for tag, planets in tag_to_planets.items():
                    if tag in cause_normalized or cause_normalized in tag:
                        matched_planets.update(planets)
        
        # Tag NGO with matched planets
        if matched_planets:
            print(f"  {ngo.name}: {', '.join(matched_planets)}")
            for planet in matched_planets:
                try:
                    # Get remedy types from template
                    planet_data = next(p for p in template['planets'] if p['name'] == planet)
                    remedy_types = planet_data['ngo_tags']
                    
                    service.tag_ngo_with_dasha(
                        ngo_id=ngo.id,
                        planet=planet,
                        remedy_types=remedy_types
                    )
                    tagged_count += 1
                except Exception as e:
                    print(f"    Error tagging {ngo.name} with {planet}: {e}")
    
    print(f"✓ Tagged {tagged_count} NGO-planet associations")


def main():
    """Main execution"""
    db = SessionLocal()
    try:
        tag_ngos_from_template(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
