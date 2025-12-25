"""
Populate database with 20 Maharashtra-based NGOs
4 NGOs per category with ratings from good (4.0) to excellent (5.0)
All NGOs are tagged with 'TEST-MH-' for easy cleanup
"""

import sys
import uuid
from datetime import datetime, date
from sqlalchemy.orm import Session

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.utils.auth import hash_password

# Maharashtra cities
MH_CITIES = ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Thane", "Kolhapur", "Solapur"]

# Test NGO data - 4 NGOs per category, all in Maharashtra
MAHARASHTRA_NGOS = [
    # EDUCATION (4 NGOs)
    {
        "name": "Maharashtra Education Excellence Trust",
        "registration_number": "TEST-MH-EDU-001",
        "pan": "AABMH1001E",
        "description": "Transforming education in Maharashtra through innovative teaching methods and technology",
        "address": "Plot 45, Bandra West",
        "city": "Mumbai",
        "phone_number": "+919920000101",
        "email": "contact@mheducation.org",
        "website": "https://mheducation.org",
        "causes": ["education"],
        "rating_overall": 4.8,
        "rating_compliance": 4.9,
        "rating_efficiency": 4.7,
        "rating_transparency": 4.8,
        "rating_legal_history": 5.0,
    },
    {
        "name": "Pune Learning Foundation",
        "registration_number": "TEST-MH-EDU-002",
        "pan": "AABMH1002E",
        "description": "Building world-class educational infrastructure in Pune and surrounding areas",
        "address": "Koregaon Park, Lane 5",
        "city": "Pune",
        "phone_number": "+919920000102",
        "email": "info@punelearning.org",
        "website": "https://punelearning.org",
        "causes": ["education", "skill_development"],
        "rating_overall": 4.5,
        "rating_compliance": 4.6,
        "rating_efficiency": 4.4,
        "rating_transparency": 4.5,
        "rating_legal_history": 4.7,
    },
    {
        "name": "Vidarbha Education Initiative",
        "registration_number": "TEST-MH-EDU-003",
        "pan": "AABMH1003E",
        "description": "Empowering rural students in Vidarbha region with quality education",
        "address": "Sitabuldi Main Road",
        "city": "Nagpur",
        "phone_number": "+919920000103",
        "email": "support@vidarbhaedu.org",
        "website": "https://vidarbhaedu.org",
        "causes": ["education", "rural_development"],
        "rating_overall": 4.2,
        "rating_compliance": 4.3,
        "rating_efficiency": 4.1,
        "rating_transparency": 4.2,
        "rating_legal_history": 4.4,
    },
    {
        "name": "Nashik Scholars Trust",
        "registration_number": "TEST-MH-EDU-004",
        "pan": "AABMH1004E",
        "description": "Providing scholarships and mentorship to underprivileged students",
        "address": "College Road, Nashik Road",
        "city": "Nashik",
        "phone_number": "+919920000104",
        "email": "hello@nashikscholars.org",
        "website": "https://nashikscholars.org",
        "causes": ["education", "child_welfare"],
        "rating_overall": 4.0,
        "rating_compliance": 4.1,
        "rating_efficiency": 3.9,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.2,
    },
    
    # HEALTHCARE (4 NGOs)
    {
        "name": "Mumbai Medical Mission",
        "registration_number": "TEST-MH-HLT-001",
        "pan": "AABMH2001H",
        "description": "Providing free healthcare services to Mumbai's underprivileged communities",
        "address": "Andheri East, Medical Complex",
        "city": "Mumbai",
        "phone_number": "+919920000105",
        "email": "care@mumbaimedical.org",
        "website": "https://mumbaimedical.org",
        "causes": ["healthcare"],
        "rating_overall": 4.9,
        "rating_compliance": 5.0,
        "rating_efficiency": 4.8,
        "rating_transparency": 4.9,
        "rating_legal_history": 5.0,
    },
    {
        "name": "Pune Health & Wellness Foundation",
        "registration_number": "TEST-MH-HLT-002",
        "pan": "AABMH2002H",
        "description": "Comprehensive healthcare and wellness programs across Pune district",
        "address": "Shivajinagar, Hospital Road",
        "city": "Pune",
        "phone_number": "+919920000106",
        "email": "info@punehealthcare.org",
        "website": "https://punehealthcare.org",
        "causes": ["healthcare", "women_empowerment"],
        "rating_overall": 4.6,
        "rating_compliance": 4.7,
        "rating_efficiency": 4.5,
        "rating_transparency": 4.6,
        "rating_legal_history": 4.8,
    },
    {
        "name": "Thane Community Health Trust",
        "registration_number": "TEST-MH-HLT-003",
        "pan": "AABMH2003H",
        "description": "Mobile health clinics serving Thane and surrounding areas",
        "address": "Ghodbunder Road, Thane West",
        "city": "Thane",
        "phone_number": "+919920000107",
        "email": "support@thanehealthcare.org",
        "website": "https://thanehealthcare.org",
        "causes": ["healthcare", "rural_development"],
        "rating_overall": 4.3,
        "rating_compliance": 4.4,
        "rating_efficiency": 4.2,
        "rating_transparency": 4.3,
        "rating_legal_history": 4.5,
    },
    {
        "name": "Aurangabad Medical Relief",
        "registration_number": "TEST-MH-HLT-004",
        "pan": "AABMH2004H",
        "description": "Emergency medical services and health camps in Marathwada region",
        "address": "Jalna Road, Medical District",
        "city": "Aurangabad",
        "phone_number": "+919920000108",
        "email": "emergency@aurangabadmedical.org",
        "website": "https://aurangabadmedical.org",
        "causes": ["healthcare", "disaster_relief"],
        "rating_overall": 4.1,
        "rating_compliance": 4.2,
        "rating_efficiency": 4.0,
        "rating_transparency": 4.1,
        "rating_legal_history": 4.3,
    },
    
    # ENVIRONMENT (4 NGOs)
    {
        "name": "Maharashtra Green Initiative",
        "registration_number": "TEST-MH-ENV-001",
        "pan": "AABMH3001G",
        "description": "Large-scale tree plantation and environmental conservation across Maharashtra",
        "address": "Powai, Environmental Park",
        "city": "Mumbai",
        "phone_number": "+919920000109",
        "email": "contact@mhgreen.org",
        "website": "https://mhgreen.org",
        "causes": ["environment"],
        "rating_overall": 4.7,
        "rating_compliance": 4.8,
        "rating_efficiency": 4.6,
        "rating_transparency": 4.7,
        "rating_legal_history": 4.9,
    },
    {
        "name": "Pune Sustainable Development Trust",
        "registration_number": "TEST-MH-ENV-002",
        "pan": "AABMH3002G",
        "description": "Promoting sustainable practices and renewable energy in Pune",
        "address": "Aundh, Green Valley",
        "city": "Pune",
        "phone_number": "+919920000110",
        "email": "info@punesustainable.org",
        "website": "https://punesustainable.org",
        "causes": ["environment", "rural_development"],
        "rating_overall": 4.4,
        "rating_compliance": 4.5,
        "rating_efficiency": 4.3,
        "rating_transparency": 4.4,
        "rating_legal_history": 4.6,
    },
    {
        "name": "Kolhapur Water Conservation Society",
        "registration_number": "TEST-MH-ENV-003",
        "pan": "AABMH3003G",
        "description": "Water conservation and watershed management in Western Maharashtra",
        "address": "Rankala Lake Road",
        "city": "Kolhapur",
        "phone_number": "+919920000111",
        "email": "water@kolhapurconservation.org",
        "website": "https://kolhapurconservation.org",
        "causes": ["environment"],
        "rating_overall": 4.2,
        "rating_compliance": 4.3,
        "rating_efficiency": 4.1,
        "rating_transparency": 4.2,
        "rating_legal_history": 4.4,
    },
    {
        "name": "Solapur Wildlife Protection",
        "registration_number": "TEST-MH-ENV-004",
        "pan": "AABMH3004G",
        "description": "Protecting wildlife and natural habitats in Solapur district",
        "address": "Siddheshwar Road",
        "city": "Solapur",
        "phone_number": "+919920000112",
        "email": "protect@solapurwildlife.org",
        "website": "https://solapurwildlife.org",
        "causes": ["environment", "animal_welfare"],
        "rating_overall": 4.0,
        "rating_compliance": 4.1,
        "rating_efficiency": 3.9,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.2,
    },
    
    # POVERTY ALLEVIATION (4 NGOs)
    {
        "name": "Mumbai Livelihood Foundation",
        "registration_number": "TEST-MH-POV-001",
        "pan": "AABMH4001P",
        "description": "Creating employment opportunities and skill training for Mumbai's urban poor",
        "address": "Dharavi, Community Center",
        "city": "Mumbai",
        "phone_number": "+919920000113",
        "email": "jobs@mumbailivelihood.org",
        "website": "https://mumbailivelihood.org",
        "causes": ["poverty_alleviation", "skill_development"],
        "rating_overall": 4.8,
        "rating_compliance": 4.9,
        "rating_efficiency": 4.7,
        "rating_transparency": 4.8,
        "rating_legal_history": 5.0,
    },
    {
        "name": "Pune Microfinance Trust",
        "registration_number": "TEST-MH-POV-002",
        "pan": "AABMH4002P",
        "description": "Providing microloans and financial literacy to women entrepreneurs",
        "address": "Hadapsar, Finance Hub",
        "city": "Pune",
        "phone_number": "+919920000114",
        "email": "loans@punemicrofinance.org",
        "website": "https://punemicrofinance.org",
        "causes": ["poverty_alleviation", "women_empowerment"],
        "rating_overall": 4.5,
        "rating_compliance": 4.6,
        "rating_efficiency": 4.4,
        "rating_transparency": 4.5,
        "rating_legal_history": 4.7,
    },
    {
        "name": "Nagpur Housing Initiative",
        "registration_number": "TEST-MH-POV-003",
        "pan": "AABMH4003P",
        "description": "Building affordable housing for economically disadvantaged families",
        "address": "Kamptee Road, Housing Colony",
        "city": "Nagpur",
        "phone_number": "+919920000115",
        "email": "housing@nagpurhousing.org",
        "website": "https://nagpurhousing.org",
        "causes": ["poverty_alleviation"],
        "rating_overall": 4.3,
        "rating_compliance": 4.4,
        "rating_efficiency": 4.2,
        "rating_transparency": 4.3,
        "rating_legal_history": 4.5,
    },
    {
        "name": "Nashik Food Security Mission",
        "registration_number": "TEST-MH-POV-004",
        "pan": "AABMH4004P",
        "description": "Ensuring food security and nutrition for vulnerable populations",
        "address": "Panchavati, Community Kitchen",
        "city": "Nashik",
        "phone_number": "+919920000116",
        "email": "food@nashikfoodsecurity.org",
        "website": "https://nashikfoodsecurity.org",
        "causes": ["poverty_alleviation", "child_welfare"],
        "rating_overall": 4.1,
        "rating_compliance": 4.2,
        "rating_efficiency": 4.0,
        "rating_transparency": 4.1,
        "rating_legal_history": 4.3,
    },
    
    # WOMEN EMPOWERMENT (4 NGOs)
    {
        "name": "Maharashtra Women's Empowerment Trust",
        "registration_number": "TEST-MH-WOM-001",
        "pan": "AABMH5001W",
        "description": "Comprehensive women empowerment programs across Maharashtra",
        "address": "Dadar, Women's Center",
        "city": "Mumbai",
        "phone_number": "+919920000117",
        "email": "empower@mhwomen.org",
        "website": "https://mhwomen.org",
        "causes": ["women_empowerment"],
        "rating_overall": 4.9,
        "rating_compliance": 5.0,
        "rating_efficiency": 4.8,
        "rating_transparency": 4.9,
        "rating_legal_history": 5.0,
    },
    {
        "name": "Pune Women's Development Foundation",
        "registration_number": "TEST-MH-WOM-002",
        "pan": "AABMH5002W",
        "description": "Supporting women entrepreneurs and providing vocational training",
        "address": "Kothrud, Skill Center",
        "city": "Pune",
        "phone_number": "+919920000118",
        "email": "support@punewomen.org",
        "website": "https://punewomen.org",
        "causes": ["women_empowerment", "skill_development"],
        "rating_overall": 4.6,
        "rating_compliance": 4.7,
        "rating_efficiency": 4.5,
        "rating_transparency": 4.6,
        "rating_legal_history": 4.8,
    },
    {
        "name": "Thane Women's Rights Initiative",
        "registration_number": "TEST-MH-WOM-003",
        "pan": "AABMH5003W",
        "description": "Legal aid and support services for women in distress",
        "address": "Naupada, Legal Aid Center",
        "city": "Thane",
        "phone_number": "+919920000119",
        "email": "rights@thanewomen.org",
        "website": "https://thanewomen.org",
        "causes": ["women_empowerment"],
        "rating_overall": 4.4,
        "rating_compliance": 4.5,
        "rating_efficiency": 4.3,
        "rating_transparency": 4.4,
        "rating_legal_history": 4.6,
    },
    {
        "name": "Aurangabad Women's Cooperative",
        "registration_number": "TEST-MH-WOM-004",
        "pan": "AABMH5004W",
        "description": "Building women-led cooperatives for economic independence",
        "address": "Kranti Chowk, Cooperative Building",
        "city": "Aurangabad",
        "phone_number": "+919920000120",
        "email": "coop@aurangabadwomen.org",
        "website": "https://aurangabadwomen.org",
        "causes": ["women_empowerment", "poverty_alleviation"],
        "rating_overall": 4.2,
        "rating_compliance": 4.3,
        "rating_efficiency": 4.1,
        "rating_transparency": 4.2,
        "rating_legal_history": 4.4,
    },
]


def populate_maharashtra_ngos():
    """Populate database with Maharashtra NGOs"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("POPULATING MAHARASHTRA NGO DATA")
        print("=" * 80)
        print(f"\nCreating 20 Maharashtra-based NGOs across 5 categories...")
        print("All NGOs tagged with 'TEST-MH-' for easy cleanup\n")
        
        created_count = 0
        skipped_count = 0
        
        for ngo_data in MAHARASHTRA_NGOS:
            # Check if NGO already exists
            existing = db.query(NGO).filter(
                NGO.registration_number == ngo_data["registration_number"]
            ).first()
            
            if existing:
                print(f"⚠ Skipping {ngo_data['name']} - already exists")
                skipped_count += 1
                continue
            
            # Create NGO
            ngo = NGO(
                id=str(uuid.uuid4()),
                name=ngo_data["name"],
                registration_number=ngo_data["registration_number"],
                pan=ngo_data["pan"],
                description=ngo_data["description"],
                address=ngo_data["address"],
                city=ngo_data["city"],
                state="Maharashtra",
                phone_number=ngo_data["phone_number"],
                email=ngo_data["email"],
                website=ngo_data["website"],
                password_hash=hash_password("TestNGO123!"),  # Default password
                is_active=True,
                causes=ngo_data["causes"],
                bank_account={
                    "account_number": f"TESTMH{ngo_data['registration_number'][-3:]}",
                    "ifsc_code": "TESTMH01234",
                    "bank_name": "Test Bank Maharashtra",
                    "branch": f"{ngo_data['city']} Branch"
                },
                rating_overall=ngo_data["rating_overall"],
                rating_compliance=ngo_data["rating_compliance"],
                rating_efficiency=ngo_data["rating_efficiency"],
                rating_transparency=ngo_data["rating_transparency"],
                rating_legal_history=ngo_data["rating_legal_history"],
                rating_last_updated=date.today(),
                status=NGOStatus.APPROVED,  # All test NGOs are pre-approved
                verified_at=datetime.utcnow(),
                verified_by="TEST_SYSTEM_MH"
            )
            
            db.add(ngo)
            created_count += 1
            
            # Print with rating indicator
            rating = ngo_data["rating_overall"]
            if rating >= 4.5:
                risk = "EXCELLENT"
                emoji = "🌟"
            elif rating >= 4.0:
                risk = "GOOD"
                emoji = "✓"
            else:
                risk = "AVERAGE"
                emoji = "○"
            
            print(f"✓ Created: {ngo_data['name']}")
            print(f"  City: {ngo_data['city']}, Maharashtra")
            print(f"  Category: {', '.join(ngo_data['causes'])}")
            print(f"  Rating: {rating}/5.0 {emoji} {risk}")
            print()
        
        db.commit()
        
        print("=" * 80)
        print(f"✓ Successfully created {created_count} Maharashtra NGOs")
        if skipped_count > 0:
            print(f"⚠ Skipped {skipped_count} NGOs (already exist)")
        print("=" * 80)
        
        print("\nMaharashtra NGO Summary:")
        print(f"  Education: 4 NGOs")
        print(f"  Healthcare: 4 NGOs")
        print(f"  Environment: 4 NGOs")
        print(f"  Poverty Alleviation: 4 NGOs")
        print(f"  Women Empowerment: 4 NGOs")
        print(f"  Total: 20 NGOs")
        
        print("\nRating Distribution:")
        excellent = sum(1 for ngo in MAHARASHTRA_NGOS if ngo["rating_overall"] >= 4.5)
        good = sum(1 for ngo in MAHARASHTRA_NGOS if 4.0 <= ngo["rating_overall"] < 4.5)
        print(f"  🌟 Excellent (4.5+): {excellent} NGOs")
        print(f"  ✓ Good (4.0-4.4): {good} NGOs")
        
        print("\nCities Covered:")
        cities = set(ngo["city"] for ngo in MAHARASHTRA_NGOS)
        for city in sorted(cities):
            count = sum(1 for ngo in MAHARASHTRA_NGOS if ngo["city"] == city)
            print(f"  {city}: {count} NGOs")
        
        print("\nDefault Login Credentials:")
        print("  Phone: Any NGO phone number from above")
        print("  Password: TestNGO123!")
        
        print("\nCleanup Instructions:")
        print("  To remove all Maharashtra test NGOs, run:")
        print("  python cleanup_test_data.py")
        print("  (This will remove all NGOs with TEST- prefix)")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    try:
        success = populate_maharashtra_ngos()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
