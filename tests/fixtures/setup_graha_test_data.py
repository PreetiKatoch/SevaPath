"""
Test data setup for all 9 grahas (planets) integration testing

This script creates:
- 9 test donors (one for each graha Mahadasha)
- 13 test NGOs (one for each cause)

Requirements: 5.1
"""
from sqlalchemy.orm import Session
from datetime import date
from src.models.donor import Donor, LanguageEnum
from src.models.ngo import NGO, NGOStatus
import uuid


def create_graha_test_donors(db: Session) -> dict:
    """
    Create 9 test donors with birth details resulting in specific planet Mahadasha
    
    Returns:
        Dictionary mapping planet names to donor objects
    """
    donors = {}
    
    # Sun (Surya) donor
    sun_donor = Donor(
        id=str(uuid.uuid4()),
        name="Sun Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 1, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    sun_donor.pan = "SUNAA1234A"
    sun_donor.aadhaar = "111111111111"
    sun_donor.email = "sun@test.com"
    sun_donor.phone_number = "+919876543210"
    db.add(sun_donor)
    donors['Sun'] = sun_donor
    
    # Moon (Chandra) donor
    moon_donor = Donor(
        id=str(uuid.uuid4()),
        name="Moon Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 2, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    moon_donor.pan = "MONAA1234B"
    moon_donor.aadhaar = "222222222222"
    moon_donor.email = "moon@test.com"
    moon_donor.phone_number = "+919876543211"
    db.add(moon_donor)
    donors['Moon'] = moon_donor
    
    # Mars (Mangal) donor
    mars_donor = Donor(
        id=str(uuid.uuid4()),
        name="Mars Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 3, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    mars_donor.pan = "MARAA1234C"
    mars_donor.aadhaar = "333333333333"
    mars_donor.email = "mars@test.com"
    mars_donor.phone_number = "+919876543212"
    db.add(mars_donor)
    donors['Mars'] = mars_donor
    
    # Mercury (Budh) donor
    mercury_donor = Donor(
        id=str(uuid.uuid4()),
        name="Mercury Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 4, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    mercury_donor.pan = "MERAA1234D"
    mercury_donor.aadhaar = "444444444444"
    mercury_donor.email = "mercury@test.com"
    mercury_donor.phone_number = "+919876543213"
    db.add(mercury_donor)
    donors['Mercury'] = mercury_donor
    
    # Jupiter (Guru) donor
    jupiter_donor = Donor(
        id=str(uuid.uuid4()),
        name="Jupiter Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 5, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    jupiter_donor.pan = "JUPAA1234E"
    jupiter_donor.aadhaar = "555555555555"
    jupiter_donor.email = "jupiter@test.com"
    jupiter_donor.phone_number = "+919876543214"
    db.add(jupiter_donor)
    donors['Jupiter'] = jupiter_donor
    
    # Venus (Shukra) donor
    venus_donor = Donor(
        id=str(uuid.uuid4()),
        name="Venus Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 6, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    venus_donor.pan = "VENAA1234F"
    venus_donor.aadhaar = "666666666666"
    venus_donor.email = "venus@test.com"
    venus_donor.phone_number = "+919876543215"
    db.add(venus_donor)
    donors['Venus'] = venus_donor
    
    # Saturn (Shani) donor
    saturn_donor = Donor(
        id=str(uuid.uuid4()),
        name="Saturn Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 7, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    saturn_donor.pan = "SATAA1234G"
    saturn_donor.aadhaar = "777777777777"
    saturn_donor.email = "saturn@test.com"
    saturn_donor.phone_number = "+919876543216"
    db.add(saturn_donor)
    donors['Saturn'] = saturn_donor
    
    # Rahu donor
    rahu_donor = Donor(
        id=str(uuid.uuid4()),
        name="Rahu Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 8, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    rahu_donor.pan = "RAHAA1234H"
    rahu_donor.aadhaar = "888888888888"
    rahu_donor.email = "rahu@test.com"
    rahu_donor.phone_number = "+919876543217"
    db.add(rahu_donor)
    donors['Rahu'] = rahu_donor
    
    # Ketu donor
    ketu_donor = Donor(
        id=str(uuid.uuid4()),
        name="Ketu Dasha Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH,
        date_of_birth=date(1990, 9, 15),
        place_of_birth="Mumbai, India",
        birth_latitude=19.0760,
        birth_longitude=72.8777
    )
    ketu_donor.pan = "KETAA1234I"
    ketu_donor.aadhaar = "999999999999"
    ketu_donor.email = "ketu@test.com"
    ketu_donor.phone_number = "+919876543218"
    db.add(ketu_donor)
    donors['Ketu'] = ketu_donor
    
    db.commit()
    
    return donors


def create_cause_test_ngos(db: Session) -> dict:
    """
    Create 13 test NGOs covering all causes
    
    Returns:
        Dictionary mapping cause names to NGO objects
    """
    ngos = {}
    
    causes_list = [
        ("Orphanage", "Orphanage Care NGO", "Supporting orphaned children"),
        ("Temple_trust", "Temple Trust NGO", "Religious and spiritual services"),
        ("Old_age_home", "Old Age Home NGO", "Caring for elderly citizens"),
        ("Animal_care", "Animal Care NGO", "Animal welfare and rescue"),
        ("Cow_care", "Cow Care NGO", "Cow protection and care"),
        ("Stray_dogs", "Stray Dogs NGO", "Stray dog rescue and care"),
        ("Skill_development", "Skill Development NGO", "Vocational training programs"),
        ("Children_education", "Children Education NGO", "Education for underprivileged children"),
        ("Bird_care", "Bird Care NGO", "Bird rescue and conservation"),
        ("Children_nutrition", "Children Nutrition NGO", "Nutrition programs for children"),
        ("Women_skill", "Women Skill NGO", "Skill development for women"),
        ("Disability", "Disability Support NGO", "Support for persons with disabilities"),
        ("Sanitation", "Sanitation NGO", "Sanitation and hygiene programs")
    ]
    
    for i, (cause, name, description) in enumerate(causes_list):
        ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TEST{cause.upper()[:4]}{i:03d}",
            pan=f"NGO{cause.upper()[:2]}{i:04d}A",
            name=name,
            description=description,
            causes=[cause],
            city="Mumbai",
            state="Maharashtra",
            phone_number=f"98765432{i:02d}",
            email=f"{cause.lower()}@test.com",
            address=f"Test Address {i}",
            bank_account={
                "account_number": f"12345678{i:02d}",
                "ifsc": "SBIN0001234",
                "bank_name": "SBI"
            },
            status=NGOStatus.APPROVED,
            is_active=True,
            rating_overall=4.5,
            rating_compliance=4.5,
            rating_efficiency=4.5,
            rating_transparency=4.5,
            rating_legal_history=4.5,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        )
        db.add(ngo)
        ngos[cause] = ngo
    
    db.commit()
    
    return ngos


def setup_all_graha_test_data(db: Session) -> tuple:
    """
    Setup complete test data for all 9 grahas
    
    Returns:
        Tuple of (donors_dict, ngos_dict)
    """
    donors = create_graha_test_donors(db)
    ngos = create_cause_test_ngos(db)
    
    return donors, ngos
