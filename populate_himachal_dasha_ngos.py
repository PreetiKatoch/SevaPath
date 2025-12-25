"""
Populate 20 NGOs in Himachal Pradesh with Dasha Remedy Tags
Each NGO is tagged with specific planets based on their cause
"""
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.models.ngo_dasha_tag import NGODashaTag
from src.utils.auth import hash_password
import uuid
from datetime import date

# Planet-Cause Mappings (based on Vedic Astrology)
PLANET_CAUSE_MAPPING = {
    "Sun": ["Education", "Leadership Development", "Government Relations"],
    "Moon": ["Healthcare", "Mental Health", "Women Empowerment"],
    "Mars": ["Disaster Relief", "Emergency Services", "Sports"],
    "Mercury": ["Education", "Communication", "Technology"],
    "Jupiter": ["Religious", "Spiritual Development", "Education"],
    "Venus": ["Arts & Culture", "Women Empowerment", "Environment"],
    "Saturn": ["Rural Development", "Labor Welfare", "Infrastructure"],
    "Rahu": ["Technology", "Innovation", "Modern Healthcare"],
    "Ketu": ["Spiritual Development", "Animal Welfare", "Meditation"]
}

# Himachal Pradesh NGOs with Dasha Tags
HP_DASHA_NGOS = [
    {
        "name": "Himalayan Wisdom Academy",
        "cause": "Education",
        "planets": ["Sun", "Mercury", "Jupiter"],
        "city": "Shimla",
        "description": "Providing quality education and leadership training to mountain children"
    },
    {
        "name": "Mountain Mother Healthcare",
        "cause": "Healthcare",
        "planets": ["Moon", "Rahu"],
        "city": "Dharamshala",
        "description": "Maternal and child healthcare services in remote Himalayan villages"
    },
    {
        "name": "Himalayan Emergency Response",
        "cause": "Disaster Relief",
        "planets": ["Mars"],
        "city": "Manali",
        "description": "24/7 emergency response for landslides, earthquakes, and natural disasters"
    },
    {
        "name": "Hill Women Artisans Collective",
        "cause": "Women Empowerment",
        "planets": ["Moon", "Venus"],
        "city": "Kullu",
        "description": "Empowering hill women through traditional crafts and entrepreneurship"
    },
    {
        "name": "Sacred Himalayan Temples Trust",
        "cause": "Religious",
        "planets": ["Jupiter"],
        "city": "Mandi",
        "description": "Preservation and maintenance of ancient Himalayan temples"
    },
    {
        "name": "Himalayan Wildlife Sanctuary",
        "cause": "Animal Welfare",
        "planets": ["Ketu"],
        "city": "Solan",
        "description": "Protection and rehabilitation of endangered Himalayan wildlife"
    },
    {
        "name": "Mountain Village Development",
        "cause": "Rural Development",
        "planets": ["Saturn"],
        "city": "Hamirpur",
        "description": "Infrastructure and livelihood programs for remote hill villages"
    },
    {
        "name": "Himalayan Arts & Culture Foundation",
        "cause": "Arts & Culture",
        "planets": ["Venus"],
        "city": "Una",
        "description": "Preserving and promoting traditional Himalayan arts and culture"
    },
    {
        "name": "Digital Himalaya Initiative",
        "cause": "Technology",
        "planets": ["Mercury", "Rahu"],
        "city": "Bilaspur",
        "description": "Bringing digital literacy and technology to mountain communities"
    },
    {
        "name": "Himalayan Meditation Center",
        "cause": "Spiritual Development",
        "planets": ["Jupiter", "Ketu"],
        "city": "Chamba",
        "description": "Teaching meditation and spiritual practices in the Himalayas"
    },
    {
        "name": "Mountain School Network",
        "cause": "Education",
        "planets": ["Sun", "Mercury"],
        "city": "Shimla",
        "description": "Network of schools providing quality education in remote mountain areas"
    },
    {
        "name": "Ayurveda Wellness Himachal",
        "cause": "Healthcare",
        "planets": ["Moon"],
        "city": "Dharamshala",
        "description": "Traditional Ayurvedic healthcare and wellness programs"
    },
    {
        "name": "Himalayan Forest Conservation",
        "cause": "Environment",
        "planets": ["Venus"],
        "city": "Manali",
        "description": "Forest conservation and biodiversity protection in the Himalayas"
    },
    {
        "name": "Girl Child Education Himachal",
        "cause": "Women Empowerment",
        "planets": ["Moon", "Venus"],
        "city": "Kullu",
        "description": "Education and empowerment programs specifically for girl children"
    },
    {
        "name": "Himalayan Spiritual Retreat",
        "cause": "Spiritual Development",
        "planets": ["Jupiter", "Ketu"],
        "city": "Mandi",
        "description": "Spiritual retreats and yoga programs in the Himalayan foothills"
    },
    {
        "name": "Snow Leopard Conservation Trust",
        "cause": "Animal Welfare",
        "planets": ["Ketu"],
        "city": "Solan",
        "description": "Conservation of snow leopards and their natural habitat"
    },
    {
        "name": "Hill Farmers Cooperative",
        "cause": "Rural Development",
        "planets": ["Saturn"],
        "city": "Hamirpur",
        "description": "Supporting hill farmers with modern agricultural techniques"
    },
    {
        "name": "Himalayan Folk Music Academy",
        "cause": "Arts & Culture",
        "planets": ["Venus"],
        "city": "Una",
        "description": "Preserving traditional Himalayan folk music and dance"
    },
    {
        "name": "Tech for Hills Foundation",
        "cause": "Technology",
        "planets": ["Mercury", "Rahu"],
        "city": "Bilaspur",
        "description": "Technology education and digital infrastructure for hill communities"
    },
    {
        "name": "Himalayan Yoga & Wellness",
        "cause": "Spiritual Development",
        "planets": ["Jupiter", "Ketu"],
        "city": "Chamba",
        "description": "Yoga, meditation, and holistic wellness programs in the mountains"
    }
]


def create_himachal_dasha_ngos():
    """Create 20 NGOs in Himachal Pradesh with Dasha tags"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("Creating 20 NGOs in Himachal Pradesh with Dasha Remedy Tags")
        print("=" * 80)
        print()
        
        # Get the current max registration number
        existing_ngos = db.query(NGO).all()
        max_reg_num = 2024040  # Start after previous NGOs
        
        for existing in existing_ngos:
            if existing.registration_number.startswith("NGO"):
                try:
                    num = int(existing.registration_number.replace("NGO", ""))
                    max_reg_num = max(max_reg_num, num)
                except:
                    pass
        
        created_count = 0
        tag_count = 0
        
        for i, ngo_data in enumerate(HP_DASHA_NGOS, 1):
            # Generate unique identifiers
            reg_number = f"NGO{max_reg_num + i:06d}"
            pan_number = f"AAHD{i:05d}C"  # D for Dasha
            
            # Check if NGO already exists
            existing = db.query(NGO).filter(
                (NGO.registration_number == reg_number) | (NGO.pan == pan_number)
            ).first()
            
            if existing:
                print(f"[SKIP] {i}. {ngo_data['name']} - Already exists")
                continue
            
            # Create NGO
            ngo_id = str(uuid.uuid4())
            ngo = NGO(
                id=ngo_id,
                registration_number=reg_number,
                pan=pan_number,
                name=ngo_data["name"],
                description=ngo_data["description"],
                address=f"{i * 10} Temple Road, {ngo_data['city']}",
                city=ngo_data["city"],
                state="Himachal Pradesh",
                phone_number=f"+91{9200000000 + i}",
                email=f"contact@{ngo_data['name'].lower().replace(' ', '').replace('&', 'and')}hp.org",
                website=f"https://www.{ngo_data['name'].lower().replace(' ', '').replace('&', 'and')}hp.org",
                password_hash=hash_password("password123"),
                is_active=True,
                causes=[ngo_data["cause"]],
                bank_account={
                    "account_number": f"1234567890{i:02d}",
                    "ifsc_code": f"HPGB000{i:04d}",
                    "bank_name": "Himachal Pradesh Gramin Bank",
                    "branch": f"{ngo_data['city']} Main Branch"
                },
                rating_overall=4.0 + (i % 3) * 0.3,  # Ratings between 4.0 and 4.9
                rating_compliance=4.0 + (i % 4) * 0.25,
                rating_efficiency=4.0 + (i % 3) * 0.3,
                rating_transparency=4.5 + (i % 2) * 0.25,
                rating_legal_history=4.5 + (i % 2) * 0.25,
                rating_last_updated=date.today(),
                compliance_certificates=[
                    {
                        "type": "section_80g",
                        "number": f"80G/HP/DASHA/2024/{i:04d}",
                        "valid_from": "2024-01-01",
                        "valid_until": "2025-12-31"
                    },
                    {
                        "type": "section_12a",
                        "number": f"12A/HP/DASHA/2024/{i:04d}",
                        "valid_from": "2024-01-01",
                        "valid_until": "2025-12-31"
                    }
                ],
                legal_disputes=[],
                status=NGOStatus.APPROVED,
                verified_at=date.today(),
                verified_by="system",
                official_qr_codes=[f"QR{reg_number}"],
                official_vpas=[f"{ngo_data['name'].lower().replace(' ', '').replace('&', 'and')}@hpupi"]
            )
            
            db.add(ngo)
            db.flush()  # Flush to get the NGO ID
            
            # Create Dasha Tags for this NGO
            ngo_planets = []
            for planet in ngo_data["planets"]:
                tag = NGODashaTag(
                    id=str(uuid.uuid4()),
                    ngo_id=ngo_id,
                    planet=planet,
                    remedy_types=["donations", "food_grains", "clothing", "education_materials"]
                )
                db.add(tag)
                ngo_planets.append(planet)
                tag_count += 1
            
            created_count += 1
            
            print(f"[OK] {i}. {ngo_data['name']}")
            print(f"     Cause: {ngo_data['cause']}")
            print(f"     Location: {ngo_data['city']}, Himachal Pradesh")
            print(f"     Registration: {reg_number}")
            print(f"     PAN: {pan_number}")
            print(f"     Rating: {ngo.rating_overall:.1f}/5.0")
            print(f"     Dasha Tags: {', '.join(ngo_planets)}")
            print()
        
        # Commit all changes
        db.commit()
        
        print("=" * 80)
        print(f"Successfully created {created_count} NGOs with {tag_count} Dasha tags")
        print("=" * 80)
        print()
        
        # Summary by cause
        print("Summary by Cause:")
        cause_counts = {}
        for ngo_data in HP_DASHA_NGOS:
            cause = ngo_data["cause"]
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        
        for cause, count in sorted(cause_counts.items()):
            print(f"  {cause}: {count} NGOs")
        
        print()
        
        # Summary by planet
        print("Summary by Planet (Dasha Tags):")
        planet_counts = {}
        for ngo_data in HP_DASHA_NGOS:
            for planet in ngo_data["planets"]:
                planet_counts[planet] = planet_counts.get(planet, 0) + 1
        
        for planet, count in sorted(planet_counts.items()):
            print(f"  {planet}: {count} NGOs")
        
        print()
        
        # Summary by city
        print("Summary by City:")
        city_counts = {}
        for ngo_data in HP_DASHA_NGOS:
            city = ngo_data["city"]
            city_counts[city] = city_counts.get(city, 0) + 1
        
        for city, count in sorted(city_counts.items()):
            print(f"  {city}: {count} NGOs")
        
        print()
        print("All NGOs are APPROVED and ready to receive donations")
        print("Default password for all NGOs: password123")
        print()
        print("Dasha Remedy Matching:")
        print("  - Donors with specific Mahadasha/Antardasha will see these NGOs")
        print("  - NGOs are tagged with planets matching their cause")
        print("  - Example: Moon dasha → Healthcare & Women Empowerment NGOs")
        
        # Total count
        total_ngos = db.query(NGO).count()
        total_tags = db.query(NGODashaTag).count()
        print()
        print(f"Total NGOs in database: {total_ngos}")
        print(f"Total Dasha tags in database: {total_tags}")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_himachal_dasha_ngos()
