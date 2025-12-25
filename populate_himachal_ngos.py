"""Populate 20 NGOs in Himachal Pradesh with diverse causes"""
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.utils.auth import hash_password
import uuid
from datetime import datetime, date

# Himachal Pradesh cities
HP_CITIES = [
    "Shimla", "Dharamshala", "Manali", "Kullu", "Mandi",
    "Solan", "Hamirpur", "Una", "Bilaspur", "Chamba"
]

# All causes
CAUSES = [
    "Education",
    "Healthcare",
    "Environment",
    "Women Empowerment",
    "Child Welfare",
    "Animal Welfare",
    "Disaster Relief",
    "Rural Development"
]

# Himachal Pradesh specific NGOs
HP_NGOS = [
    {
        "name": "Himalayan Education Trust",
        "cause": "Education",
        "city": "Shimla",
        "description": "Providing quality education to children in remote Himalayan villages"
    },
    {
        "name": "Mountain Healthcare Foundation",
        "cause": "Healthcare",
        "city": "Dharamshala",
        "description": "Mobile medical units serving remote mountain communities"
    },
    {
        "name": "Himalayan Forest Conservation",
        "cause": "Environment",
        "city": "Manali",
        "description": "Forest conservation and biodiversity protection in the Himalayas"
    },
    {
        "name": "Hill Women Empowerment Society",
        "cause": "Women Empowerment",
        "city": "Kullu",
        "description": "Skill development and economic empowerment for hill women"
    },
    {
        "name": "Mountain Children Welfare",
        "cause": "Child Welfare",
        "city": "Mandi",
        "description": "Education and healthcare for underprivileged mountain children"
    },
    {
        "name": "Himalayan Wildlife Protection",
        "cause": "Animal Welfare",
        "city": "Solan",
        "description": "Protection of endangered Himalayan wildlife species"
    },
    {
        "name": "Landslide Relief Foundation",
        "cause": "Disaster Relief",
        "city": "Hamirpur",
        "description": "Emergency response and rehabilitation for landslide victims"
    },
    {
        "name": "Hill Village Development Trust",
        "cause": "Rural Development",
        "city": "Una",
        "description": "Infrastructure and livelihood programs in hill villages"
    },
    {
        "name": "Tribal Education Initiative",
        "cause": "Education",
        "city": "Bilaspur",
        "description": "Educational programs for tribal communities in Himachal"
    },
    {
        "name": "Alpine Health Services",
        "cause": "Healthcare",
        "city": "Chamba",
        "description": "Primary healthcare services in high-altitude areas"
    },
    {
        "name": "Clean Himalaya Project",
        "cause": "Environment",
        "city": "Shimla",
        "description": "Waste management and cleanliness drives in tourist areas"
    },
    {
        "name": "Women Artisans Collective",
        "cause": "Women Empowerment",
        "city": "Dharamshala",
        "description": "Supporting traditional handicraft artisans and women entrepreneurs"
    },
    {
        "name": "Orphan Care Himachal",
        "cause": "Child Welfare",
        "city": "Manali",
        "description": "Residential care and education for orphaned children"
    },
    {
        "name": "Snow Leopard Conservation",
        "cause": "Animal Welfare",
        "city": "Kullu",
        "description": "Conservation of snow leopards and their habitat"
    },
    {
        "name": "Earthquake Response Team HP",
        "cause": "Disaster Relief",
        "city": "Mandi",
        "description": "Earthquake preparedness and emergency response services"
    },
    {
        "name": "Apple Farmers Cooperative",
        "cause": "Rural Development",
        "city": "Solan",
        "description": "Supporting apple farmers with modern farming techniques"
    },
    {
        "name": "Mountain School Network",
        "cause": "Education",
        "city": "Hamirpur",
        "description": "Network of schools providing quality education in remote areas"
    },
    {
        "name": "Ayurveda Health Center",
        "cause": "Healthcare",
        "city": "Una",
        "description": "Traditional Ayurvedic healthcare and wellness programs"
    },
    {
        "name": "River Conservation Society",
        "cause": "Environment",
        "city": "Bilaspur",
        "description": "Protection and conservation of Himalayan rivers and water sources"
    },
    {
        "name": "Girl Child Empowerment HP",
        "cause": "Women Empowerment",
        "city": "Chamba",
        "description": "Education and empowerment programs for girl children in hills"
    }
]


def create_himachal_ngos():
    """Create 20 NGOs in Himachal Pradesh"""
    db = SessionLocal()
    
    try:
        print("Creating 20 NGOs in Himachal Pradesh...")
        print()
        
        # Get the current max registration number
        existing_ngos = db.query(NGO).all()
        max_reg_num = 2024020  # Start after the previous 20
        
        for existing in existing_ngos:
            if existing.registration_number.startswith("NGO"):
                try:
                    num = int(existing.registration_number.replace("NGO", ""))
                    max_reg_num = max(max_reg_num, num)
                except:
                    pass
        
        created_count = 0
        
        for i, ngo_data in enumerate(HP_NGOS, 1):
            # Generate unique identifiers
            reg_number = f"NGO{max_reg_num + i:06d}"
            pan_number = f"AAHP{i:05d}C"
            
            # Check if NGO already exists
            existing = db.query(NGO).filter(
                (NGO.registration_number == reg_number) | (NGO.pan == pan_number)
            ).first()
            
            if existing:
                print(f"[SKIP] {i}. {ngo_data['name']} - Already exists")
                continue
            
            # Create NGO
            ngo = NGO(
                id=str(uuid.uuid4()),
                registration_number=reg_number,
                pan=pan_number,
                name=ngo_data["name"],
                description=ngo_data["description"],
                address=f"{i * 5} Mall Road, {ngo_data['city']}",
                city=ngo_data["city"],
                state="Himachal Pradesh",
                phone_number=f"+91{9100000000 + i}",
                email=f"contact@{ngo_data['name'].lower().replace(' ', '').replace("'", '')}.org",
                website=f"https://www.{ngo_data['name'].lower().replace(' ', '').replace("'", '')}.org",
                password_hash=hash_password("password123"),
                is_active=True,
                causes=[ngo_data["cause"]],
                bank_account={
                    "account_number": f"9876543210{i:02d}",
                    "ifsc_code": f"HPGB000{i:04d}",
                    "bank_name": "Himachal Pradesh Gramin Bank",
                    "branch": f"{ngo_data['city']} Branch"
                },
                rating_overall=3.5 + (i % 4) * 0.5,  # Ratings between 3.5 and 5.0
                rating_compliance=3.0 + (i % 5) * 0.5,
                rating_efficiency=3.5 + (i % 4) * 0.5,
                rating_transparency=4.0 + (i % 3) * 0.5,
                rating_legal_history=4.0 + (i % 3) * 0.5,
                rating_last_updated=date.today(),
                compliance_certificates=[
                    {
                        "type": "section_80g",
                        "number": f"80G/HP/2024/{i:04d}",
                        "valid_from": "2024-01-01",
                        "valid_until": "2025-12-31"
                    }
                ],
                legal_disputes=[],
                status=NGOStatus.APPROVED,
                verified_at=date.today(),
                verified_by="system",
                official_qr_codes=[f"QR{reg_number}"],
                official_vpas=[f"{ngo_data['name'].lower().replace(' ', '').replace("'", '')}@upi"]
            )
            
            db.add(ngo)
            created_count += 1
            
            print(f"[OK] {i}. {ngo_data['name']}")
            print(f"     Cause: {ngo_data['cause']}")
            print(f"     Location: {ngo_data['city']}, Himachal Pradesh")
            print(f"     Registration: {reg_number}")
            print(f"     PAN: {pan_number}")
            print(f"     Rating: {ngo.rating_overall:.1f}/5.0")
            print()
        
        # Commit all changes
        db.commit()
        
        print("=" * 60)
        print(f"Successfully created {created_count} NGOs in Himachal Pradesh")
        print()
        
        # Summary by cause
        print("Summary by Cause:")
        cause_counts = {}
        for ngo_data in HP_NGOS:
            cause = ngo_data["cause"]
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        
        for cause, count in sorted(cause_counts.items()):
            print(f"  {cause}: {count} NGOs")
        
        print()
        
        # Summary by city
        print("Summary by City (Himachal Pradesh):")
        city_counts = {}
        for ngo_data in HP_NGOS:
            city = ngo_data["city"]
            city_counts[city] = city_counts.get(city, 0) + 1
        
        for city, count in sorted(city_counts.items()):
            print(f"  {city}: {count} NGOs")
        
        print()
        print("All NGOs are APPROVED and ready to receive donations")
        print("Default password for all NGOs: password123")
        
        # Total count
        total_ngos = db.query(NGO).count()
        print()
        print(f"Total NGOs in database: {total_ngos}")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_himachal_ngos()
