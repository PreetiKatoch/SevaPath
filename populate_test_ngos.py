"""
Populate database with 20 test NGOs across different categories and risk ratings
All NGOs are tagged with 'TEST_DATA' for easy cleanup
"""

import sys
import uuid
from datetime import datetime, date
from sqlalchemy.orm import Session

sys.path.insert(0, '.')

from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.utils.auth import hash_password

# Test NGO data - 5 NGOs per category
TEST_NGOS = [
    # EDUCATION (5 NGOs)
    {
        "name": "Bright Future Education Trust",
        "registration_number": "TEST-EDU-001",
        "pan": "AABCT1234E",
        "description": "Providing quality education to underprivileged children in rural areas",
        "address": "123 Education Lane, Sector 15",
        "city": "Bangalore",
        "state": "Karnataka",
        "phone_number": "+919900000001",
        "email": "contact@brightfuture.org",
        "website": "https://brightfuture.org",
        "causes": ["education", "child_welfare"],
        "rating_overall": 4.5,
        "rating_compliance": 4.8,
        "rating_efficiency": 4.3,
        "rating_transparency": 4.6,
        "rating_legal_history": 5.0,
    },
    {
        "name": "Knowledge Foundation",
        "registration_number": "TEST-EDU-002",
        "pan": "AABCT1235E",
        "description": "Building schools and providing scholarships for meritorious students",
        "address": "456 Learning Street",
        "city": "Mumbai",
        "state": "Maharashtra",
        "phone_number": "+919900000002",
        "email": "info@knowledge.org",
        "website": "https://knowledge.org",
        "causes": ["education"],
        "rating_overall": 4.2,
        "rating_compliance": 4.5,
        "rating_efficiency": 4.0,
        "rating_transparency": 4.1,
        "rating_legal_history": 4.5,
    },
    {
        "name": "Digital Literacy Mission",
        "registration_number": "TEST-EDU-003",
        "pan": "AABCT1236E",
        "description": "Teaching computer skills and digital literacy to youth",
        "address": "789 Tech Park",
        "city": "Pune",
        "state": "Maharashtra",
        "phone_number": "+919900000003",
        "email": "hello@digitalliteracy.org",
        "website": "https://digitalliteracy.org",
        "causes": ["education", "skill_development"],
        "rating_overall": 3.8,
        "rating_compliance": 4.0,
        "rating_efficiency": 3.5,
        "rating_transparency": 3.9,
        "rating_legal_history": 4.2,
    },
    {
        "name": "Rural Education Initiative",
        "registration_number": "TEST-EDU-004",
        "pan": "AABCT1237E",
        "description": "Establishing learning centers in remote villages",
        "address": "321 Village Road",
        "city": "Jaipur",
        "state": "Rajasthan",
        "phone_number": "+919900000004",
        "email": "support@ruraledu.org",
        "website": "https://ruraledu.org",
        "causes": ["education", "rural_development"],
        "rating_overall": 4.0,
        "rating_compliance": 4.2,
        "rating_efficiency": 3.8,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.3,
    },
    {
        "name": "Girls Education Trust",
        "registration_number": "TEST-EDU-005",
        "pan": "AABCT1238E",
        "description": "Empowering girls through education and skill training",
        "address": "555 Empowerment Avenue",
        "city": "Delhi",
        "state": "Delhi",
        "phone_number": "+919900000005",
        "email": "contact@girlsedu.org",
        "website": "https://girlsedu.org",
        "causes": ["education", "women_empowerment"],
        "rating_overall": 4.7,
        "rating_compliance": 4.9,
        "rating_efficiency": 4.6,
        "rating_transparency": 4.7,
        "rating_legal_history": 4.8,
    },
    
    # HEALTHCARE (5 NGOs)
    {
        "name": "Health For All Foundation",
        "registration_number": "TEST-HLT-001",
        "pan": "AABCT2234H",
        "description": "Providing free medical care and health camps in underserved areas",
        "address": "100 Medical Plaza",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "phone_number": "+919900000006",
        "email": "care@healthforall.org",
        "website": "https://healthforall.org",
        "causes": ["healthcare"],
        "rating_overall": 4.6,
        "rating_compliance": 4.7,
        "rating_efficiency": 4.5,
        "rating_transparency": 4.6,
        "rating_legal_history": 4.8,
    },
    {
        "name": "Mobile Medical Mission",
        "registration_number": "TEST-HLT-002",
        "pan": "AABCT2235H",
        "description": "Operating mobile clinics in rural and tribal areas",
        "address": "200 Healthcare Street",
        "city": "Hyderabad",
        "state": "Telangana",
        "phone_number": "+919900000007",
        "email": "info@mobilemedical.org",
        "website": "https://mobilemedical.org",
        "causes": ["healthcare", "rural_development"],
        "rating_overall": 4.3,
        "rating_compliance": 4.4,
        "rating_efficiency": 4.2,
        "rating_transparency": 4.3,
        "rating_legal_history": 4.5,
    },
    {
        "name": "Mental Health Support Network",
        "registration_number": "TEST-HLT-003",
        "pan": "AABCT2236H",
        "description": "Providing mental health counseling and awareness programs",
        "address": "300 Wellness Center",
        "city": "Bangalore",
        "state": "Karnataka",
        "phone_number": "+919900000008",
        "email": "support@mentalhealth.org",
        "website": "https://mentalhealth.org",
        "causes": ["healthcare"],
        "rating_overall": 4.1,
        "rating_compliance": 4.3,
        "rating_efficiency": 3.9,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.4,
    },
    {
        "name": "Nutrition & Wellness Trust",
        "registration_number": "TEST-HLT-004",
        "pan": "AABCT2237H",
        "description": "Fighting malnutrition through food distribution and nutrition education",
        "address": "400 Nutrition Lane",
        "city": "Kolkata",
        "state": "West Bengal",
        "phone_number": "+919900000009",
        "email": "hello@nutrition.org",
        "website": "https://nutrition.org",
        "causes": ["healthcare", "child_welfare"],
        "rating_overall": 3.9,
        "rating_compliance": 4.1,
        "rating_efficiency": 3.7,
        "rating_transparency": 3.8,
        "rating_legal_history": 4.2,
    },
    {
        "name": "Emergency Medical Response",
        "registration_number": "TEST-HLT-005",
        "pan": "AABCT2238H",
        "description": "Providing emergency medical services and ambulance support",
        "address": "500 Emergency Road",
        "city": "Mumbai",
        "state": "Maharashtra",
        "phone_number": "+919900000010",
        "email": "emergency@medresponse.org",
        "website": "https://medresponse.org",
        "causes": ["healthcare", "disaster_relief"],
        "rating_overall": 4.8,
        "rating_compliance": 4.9,
        "rating_efficiency": 4.7,
        "rating_transparency": 4.8,
        "rating_legal_history": 5.0,
    },
    
    # ENVIRONMENT (5 NGOs)
    {
        "name": "Green Earth Initiative",
        "registration_number": "TEST-ENV-001",
        "pan": "AABCT3234G",
        "description": "Tree plantation drives and environmental conservation projects",
        "address": "100 Green Park",
        "city": "Dehradun",
        "state": "Uttarakhand",
        "phone_number": "+919900000011",
        "email": "contact@greenearth.org",
        "website": "https://greenearth.org",
        "causes": ["environment"],
        "rating_overall": 4.4,
        "rating_compliance": 4.6,
        "rating_efficiency": 4.3,
        "rating_transparency": 4.4,
        "rating_legal_history": 4.5,
    },
    {
        "name": "Clean Water Foundation",
        "registration_number": "TEST-ENV-002",
        "pan": "AABCT3235G",
        "description": "Providing clean drinking water and sanitation facilities",
        "address": "200 Water Works",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "phone_number": "+919900000012",
        "email": "info@cleanwater.org",
        "website": "https://cleanwater.org",
        "causes": ["environment", "rural_development"],
        "rating_overall": 4.2,
        "rating_compliance": 4.4,
        "rating_efficiency": 4.0,
        "rating_transparency": 4.2,
        "rating_legal_history": 4.3,
    },
    {
        "name": "Wildlife Protection Society",
        "registration_number": "TEST-ENV-003",
        "pan": "AABCT3236G",
        "description": "Protecting endangered species and their habitats",
        "address": "300 Forest Avenue",
        "city": "Bhopal",
        "state": "Madhya Pradesh",
        "phone_number": "+919900000013",
        "email": "protect@wildlife.org",
        "website": "https://wildlife.org",
        "causes": ["environment", "animal_welfare"],
        "rating_overall": 4.0,
        "rating_compliance": 4.2,
        "rating_efficiency": 3.8,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.1,
    },
    {
        "name": "Renewable Energy Mission",
        "registration_number": "TEST-ENV-004",
        "pan": "AABCT3237G",
        "description": "Promoting solar energy and sustainable power solutions",
        "address": "400 Solar Street",
        "city": "Gandhinagar",
        "state": "Gujarat",
        "phone_number": "+919900000014",
        "email": "solar@renewable.org",
        "website": "https://renewable.org",
        "causes": ["environment"],
        "rating_overall": 3.7,
        "rating_compliance": 3.9,
        "rating_efficiency": 3.5,
        "rating_transparency": 3.7,
        "rating_legal_history": 4.0,
    },
    {
        "name": "Ocean Conservation Trust",
        "registration_number": "TEST-ENV-005",
        "pan": "AABCT3238G",
        "description": "Protecting marine life and cleaning coastal areas",
        "address": "500 Beach Road",
        "city": "Visakhapatnam",
        "state": "Andhra Pradesh",
        "phone_number": "+919900000015",
        "email": "ocean@conservation.org",
        "website": "https://oceanconservation.org",
        "causes": ["environment"],
        "rating_overall": 4.5,
        "rating_compliance": 4.7,
        "rating_efficiency": 4.4,
        "rating_transparency": 4.5,
        "rating_legal_history": 4.6,
    },
    
    # POVERTY ALLEVIATION (5 NGOs)
    {
        "name": "Hope & Livelihood Foundation",
        "registration_number": "TEST-POV-001",
        "pan": "AABCT4234P",
        "description": "Providing vocational training and employment opportunities",
        "address": "100 Hope Street",
        "city": "Lucknow",
        "state": "Uttar Pradesh",
        "phone_number": "+919900000016",
        "email": "hope@livelihood.org",
        "website": "https://livelihood.org",
        "causes": ["poverty_alleviation", "skill_development"],
        "rating_overall": 4.3,
        "rating_compliance": 4.5,
        "rating_efficiency": 4.2,
        "rating_transparency": 4.3,
        "rating_legal_history": 4.4,
    },
    {
        "name": "Microfinance Empowerment Trust",
        "registration_number": "TEST-POV-002",
        "pan": "AABCT4235P",
        "description": "Providing microloans and financial literacy to women",
        "address": "200 Finance Plaza",
        "city": "Patna",
        "state": "Bihar",
        "phone_number": "+919900000017",
        "email": "loans@microfinance.org",
        "website": "https://microfinance.org",
        "causes": ["poverty_alleviation", "women_empowerment"],
        "rating_overall": 4.1,
        "rating_compliance": 4.3,
        "rating_efficiency": 3.9,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.2,
    },
    {
        "name": "Food Security Mission",
        "registration_number": "TEST-POV-003",
        "pan": "AABCT4236P",
        "description": "Distributing food to homeless and economically disadvantaged",
        "address": "300 Community Center",
        "city": "Indore",
        "state": "Madhya Pradesh",
        "phone_number": "+919900000018",
        "email": "food@security.org",
        "website": "https://foodsecurity.org",
        "causes": ["poverty_alleviation"],
        "rating_overall": 3.8,
        "rating_compliance": 4.0,
        "rating_efficiency": 3.6,
        "rating_transparency": 3.8,
        "rating_legal_history": 4.1,
    },
    {
        "name": "Shelter & Housing Trust",
        "registration_number": "TEST-POV-004",
        "pan": "AABCT4237P",
        "description": "Building affordable housing for slum dwellers",
        "address": "400 Housing Colony",
        "city": "Nagpur",
        "state": "Maharashtra",
        "phone_number": "+919900000019",
        "email": "shelter@housing.org",
        "website": "https://housing.org",
        "causes": ["poverty_alleviation"],
        "rating_overall": 4.0,
        "rating_compliance": 4.2,
        "rating_efficiency": 3.8,
        "rating_transparency": 4.0,
        "rating_legal_history": 4.1,
    },
    {
        "name": "Rural Livelihood Development",
        "registration_number": "TEST-POV-005",
        "pan": "AABCT4238P",
        "description": "Creating sustainable livelihood opportunities in villages",
        "address": "500 Rural Hub",
        "city": "Ranchi",
        "state": "Jharkhand",
        "phone_number": "+919900000020",
        "email": "rural@livelihood.org",
        "website": "https://rurallivelihood.org",
        "causes": ["poverty_alleviation", "rural_development"],
        "rating_overall": 4.6,
        "rating_compliance": 4.8,
        "rating_efficiency": 4.5,
        "rating_transparency": 4.6,
        "rating_legal_history": 4.7,
    },
]


def populate_test_ngos():
    """Populate database with test NGOs"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("POPULATING TEST NGO DATA")
        print("=" * 80)
        print(f"\nCreating 20 test NGOs across 4 categories...")
        print("All NGOs tagged with 'TEST_DATA' for easy cleanup\n")
        
        created_count = 0
        skipped_count = 0
        
        for ngo_data in TEST_NGOS:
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
                state=ngo_data["state"],
                phone_number=ngo_data["phone_number"],
                email=ngo_data["email"],
                website=ngo_data["website"],
                password_hash=hash_password("TestNGO123!"),  # Default password
                is_active=True,
                causes=ngo_data["causes"],
                bank_account={
                    "account_number": f"TEST{ngo_data['registration_number'][-3:]}",
                    "ifsc_code": "TEST0001234",
                    "bank_name": "Test Bank",
                    "branch": "Test Branch"
                },
                rating_overall=ngo_data["rating_overall"],
                rating_compliance=ngo_data["rating_compliance"],
                rating_efficiency=ngo_data["rating_efficiency"],
                rating_transparency=ngo_data["rating_transparency"],
                rating_legal_history=ngo_data["rating_legal_history"],
                rating_last_updated=date.today(),
                status=NGOStatus.APPROVED,  # All test NGOs are pre-approved
                verified_at=datetime.utcnow(),
                verified_by="TEST_SYSTEM"
            )
            
            db.add(ngo)
            created_count += 1
            
            # Print with rating indicator
            rating = ngo_data["rating_overall"]
            if rating >= 4.5:
                risk = "LOW RISK"
                emoji = "🟢"
            elif rating >= 4.0:
                risk = "MEDIUM RISK"
                emoji = "🟡"
            else:
                risk = "HIGH RISK"
                emoji = "🔴"
            
            print(f"✓ Created: {ngo_data['name']}")
            print(f"  Category: {', '.join(ngo_data['causes'])}")
            print(f"  Rating: {rating}/5.0 {emoji} {risk}")
            print(f"  Location: {ngo_data['city']}, {ngo_data['state']}")
            print()
        
        db.commit()
        
        print("=" * 80)
        print(f"✓ Successfully created {created_count} test NGOs")
        if skipped_count > 0:
            print(f"⚠ Skipped {skipped_count} NGOs (already exist)")
        print("=" * 80)
        
        print("\nTest NGO Summary:")
        print(f"  Education: 5 NGOs")
        print(f"  Healthcare: 5 NGOs")
        print(f"  Environment: 5 NGOs")
        print(f"  Poverty Alleviation: 5 NGOs")
        print(f"  Total: 20 NGOs")
        
        print("\nRisk Distribution:")
        low_risk = sum(1 for ngo in TEST_NGOS if ngo["rating_overall"] >= 4.5)
        medium_risk = sum(1 for ngo in TEST_NGOS if 4.0 <= ngo["rating_overall"] < 4.5)
        high_risk = sum(1 for ngo in TEST_NGOS if ngo["rating_overall"] < 4.0)
        print(f"  🟢 Low Risk (4.5+): {low_risk} NGOs")
        print(f"  🟡 Medium Risk (4.0-4.4): {medium_risk} NGOs")
        print(f"  🔴 High Risk (<4.0): {high_risk} NGOs")
        
        print("\nDefault Login Credentials:")
        print("  Phone: Any NGO phone number from above")
        print("  Password: TestNGO123!")
        
        print("\nCleanup Instructions:")
        print("  To remove all test NGOs, run:")
        print("  python cleanup_test_data.py")
        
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
        success = populate_test_ngos()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
