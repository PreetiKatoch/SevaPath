"""Populate 20 test NGOs with diverse causes and states"""
from src.database import SessionLocal
from src.models.ngo import NGO, NGOStatus
from src.utils.auth import hash_password
import uuid
from datetime import datetime, date

# Indian states
STATES = [
    "Maharashtra", "Delhi", "Karnataka", "Tamil Nadu", "West Bengal",
    "Gujarat", "Rajasthan", "Uttar Pradesh", "Kerala", "Punjab"
]

# Cities by state
CITIES = {
    "Maharashtra": ["Mumbai", "Pune", "Nagpur"],
    "Delhi": ["New Delhi", "Delhi"],
    "Karnataka": ["Bangalore", "Mysore"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "West Bengal": ["Kolkata", "Siliguri"],
    "Gujarat": ["Ahmedabad", "Surat"],
    "Rajasthan": ["Jaipur", "Udaipur"],
    "Uttar Pradesh": ["Lucknow", "Varanasi"],
    "Kerala": ["Kochi", "Thiruvananthapuram"],
    "Punjab": ["Chandigarh", "Amritsar"]
}

# Causes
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

# Test NGO data
TEST_NGOS = [
    {
        "name": "Shiksha Foundation",
        "cause": "Education",
        "state": "Maharashtra",
        "description": "Providing quality education to underprivileged children in urban slums"
    },
    {
        "name": "Health for All Trust",
        "cause": "Healthcare",
        "state": "Delhi",
        "description": "Mobile healthcare clinics serving rural and urban poor communities"
    },
    {
        "name": "Green Earth Initiative",
        "cause": "Environment",
        "state": "Karnataka",
        "description": "Tree plantation and environmental conservation programs"
    },
    {
        "name": "Women's Empowerment Society",
        "cause": "Women Empowerment",
        "state": "Tamil Nadu",
        "description": "Skill development and entrepreneurship programs for women"
    },
    {
        "name": "Child Care Foundation",
        "cause": "Child Welfare",
        "state": "West Bengal",
        "description": "Orphanage and child protection services"
    },
    {
        "name": "Animal Rescue Center",
        "cause": "Animal Welfare",
        "state": "Gujarat",
        "description": "Rescue, rehabilitation and adoption of stray animals"
    },
    {
        "name": "Disaster Response Team",
        "cause": "Disaster Relief",
        "state": "Rajasthan",
        "description": "Emergency relief and rehabilitation during natural disasters"
    },
    {
        "name": "Rural Development Trust",
        "cause": "Rural Development",
        "state": "Uttar Pradesh",
        "description": "Infrastructure and livelihood programs in rural areas"
    },
    {
        "name": "Literacy Mission",
        "cause": "Education",
        "state": "Kerala",
        "description": "Adult literacy and vocational training programs"
    },
    {
        "name": "Community Health Center",
        "cause": "Healthcare",
        "state": "Punjab",
        "description": "Primary healthcare and preventive medicine services"
    },
    {
        "name": "Clean Water Project",
        "cause": "Environment",
        "state": "Maharashtra",
        "description": "Water conservation and clean drinking water initiatives"
    },
    {
        "name": "Women's Rights Collective",
        "cause": "Women Empowerment",
        "state": "Delhi",
        "description": "Legal aid and advocacy for women's rights"
    },
    {
        "name": "Children's Education Trust",
        "cause": "Child Welfare",
        "state": "Karnataka",
        "description": "Scholarships and educational support for poor children"
    },
    {
        "name": "Wildlife Conservation Society",
        "cause": "Animal Welfare",
        "state": "Tamil Nadu",
        "description": "Wildlife protection and habitat conservation"
    },
    {
        "name": "Flood Relief Foundation",
        "cause": "Disaster Relief",
        "state": "West Bengal",
        "description": "Flood relief and rehabilitation programs"
    },
    {
        "name": "Village Development Society",
        "cause": "Rural Development",
        "state": "Gujarat",
        "description": "Sustainable agriculture and rural infrastructure development"
    },
    {
        "name": "Digital Literacy Foundation",
        "cause": "Education",
        "state": "Rajasthan",
        "description": "Computer education and digital skills training"
    },
    {
        "name": "Mental Health Support",
        "cause": "Healthcare",
        "state": "Uttar Pradesh",
        "description": "Mental health awareness and counseling services"
    },
    {
        "name": "Renewable Energy Initiative",
        "cause": "Environment",
        "state": "Kerala",
        "description": "Solar energy and renewable power projects in rural areas"
    },
    {
        "name": "Girl Child Education",
        "cause": "Women Empowerment",
        "state": "Punjab",
        "description": "Promoting education and empowerment of girl children"
    }
]


def create_test_ngos():
    """Create 20 test NGOs"""
    db = SessionLocal()
    
    try:
        print("Creating 20 test NGOs...")
        print()
        
        created_count = 0
        
        for i, ngo_data in enumerate(TEST_NGOS, 1):
            # Generate unique identifiers
            reg_number = f"NGO{2024000 + i:06d}"
            pan_number = f"AABT{i:05d}C"
            
            # Get city for the state
            state = ngo_data["state"]
            city = CITIES[state][0]
            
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
                address=f"{i * 10} Main Street, {city}",
                city=city,
                state=state,
                phone_number=f"+91{9000000000 + i}",
                email=f"contact@{ngo_data['name'].lower().replace(' ', '').replace("'", '')}.org",
                website=f"https://www.{ngo_data['name'].lower().replace(' ', '').replace("'", '')}.org",
                password_hash=hash_password("password123"),
                is_active=True,
                causes=[ngo_data["cause"]],
                bank_account={
                    "account_number": f"1234567890{i:02d}",
                    "ifsc_code": f"SBIN000{i:04d}",
                    "bank_name": "State Bank of India",
                    "branch": f"{city} Branch"
                },
                rating_overall=3.5 + (i % 3) * 0.5,  # Ratings between 3.5 and 5.0
                rating_compliance=3.0 + (i % 4) * 0.5,
                rating_efficiency=3.5 + (i % 3) * 0.5,
                rating_transparency=4.0 + (i % 2) * 0.5,
                rating_legal_history=4.5 + (i % 2) * 0.5,
                rating_last_updated=date.today(),
                compliance_certificates=[
                    {
                        "type": "section_80g",
                        "number": f"80G/{2024}/{i:04d}",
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
            print(f"     Location: {city}, {state}")
            print(f"     Registration: {reg_number}")
            print(f"     PAN: {pan_number}")
            print(f"     Rating: {ngo.rating_overall:.1f}/5.0")
            print()
        
        # Commit all changes
        db.commit()
        
        print("=" * 60)
        print(f"Successfully created {created_count} NGOs")
        print()
        
        # Summary by cause
        print("Summary by Cause:")
        cause_counts = {}
        for ngo_data in TEST_NGOS:
            cause = ngo_data["cause"]
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        
        for cause, count in sorted(cause_counts.items()):
            print(f"  {cause}: {count} NGOs")
        
        print()
        
        # Summary by state
        print("Summary by State:")
        state_counts = {}
        for ngo_data in TEST_NGOS:
            state = ngo_data["state"]
            state_counts[state] = state_counts.get(state, 0) + 1
        
        for state, count in sorted(state_counts.items()):
            print(f"  {state}: {count} NGOs")
        
        print()
        print("All NGOs are APPROVED and ready to receive donations")
        print("Default password for all NGOs: password123")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_test_ngos()
