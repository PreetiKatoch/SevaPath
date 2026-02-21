"""Pytest configuration and fixtures"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base, get_db
from src.config import settings

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database dependency override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def seed_planetary_mappings(db_session):
    """Seed planetary remedy mappings for testing"""
    from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
    import uuid
    
    mappings_data = [
        {
            "planet": "Sun",
            "remedy_items": [
                {"name": "Wheat", "quantity": 1, "unit": "kg", "base_price_inr": 40},
                {"name": "Jaggery", "quantity": 1, "unit": "kg", "base_price_inr": 60}
            ],
            "associated_causes": ["Orphanage"]
        },
        {
            "planet": "Moon",
            "remedy_items": [
                {"name": "Rice", "quantity": 1, "unit": "kg", "base_price_inr": 50},
                {"name": "White cloth", "quantity": 1, "unit": "piece", "base_price_inr": 100}
            ],
            "associated_causes": ["Old_age_home"]
        },
        {
            "planet": "Mars",
            "remedy_items": [
                {"name": "Red lentils", "quantity": 1, "unit": "kg", "base_price_inr": 80},
                {"name": "Tools", "quantity": 1, "unit": "set", "base_price_inr": 500}
            ],
            "associated_causes": ["Skill_development"]
        },
        {
            "planet": "Mercury",
            "remedy_items": [
                {"name": "Green moong dal", "quantity": 1, "unit": "kg", "base_price_inr": 100},
                {"name": "Books", "quantity": 1, "unit": "piece", "base_price_inr": 200}
            ],
            "associated_causes": ["Children_education"]
        },
        {
            "planet": "Jupiter",
            "remedy_items": [
                {"name": "Channa dal", "quantity": 1, "unit": "kg", "base_price_inr": 90},
                {"name": "Yellow cloth", "quantity": 1, "unit": "piece", "base_price_inr": 150}
            ],
            "associated_causes": ["Children_education", "Children_nutrition"]
        },
        {
            "planet": "Venus",
            "remedy_items": [
                {"name": "White rice", "quantity": 1, "unit": "kg", "base_price_inr": 60},
                {"name": "Stitching", "quantity": 1, "unit": "service", "base_price_inr": 300}
            ],
            "associated_causes": ["Women_skill"]
        },
        {
            "planet": "Saturn",
            "remedy_items": [
                {"name": "Black sesame", "quantity": 1, "unit": "kg", "base_price_inr": 120},
                {"name": "Wheelchair", "quantity": 1, "unit": "piece", "base_price_inr": 5000}
            ],
            "associated_causes": ["Disability"]
        },
        {
            "planet": "Rahu",
            "remedy_items": [
                {"name": "Mustard oil", "quantity": 1, "unit": "liter", "base_price_inr": 150},
                {"name": "Waste management", "quantity": 1, "unit": "service", "base_price_inr": 1000}
            ],
            "associated_causes": ["Sanitation", "Skill_development"]
        },
        {
            "planet": "Ketu",
            "remedy_items": [
                {"name": "Mixed grains", "quantity": 1, "unit": "kg", "base_price_inr": 70},
                {"name": "Blanket", "quantity": 1, "unit": "piece", "base_price_inr": 400}
            ],
            "associated_causes": ["Old_age_home", "Animal_care"]
        }
    ]
    
    for mapping_data in mappings_data:
        mapping = PlanetaryRemedyMapping(
            id=str(uuid.uuid4()),
            planet=mapping_data["planet"],
            remedy_items=mapping_data["remedy_items"],
            associated_causes=mapping_data["associated_causes"]
        )
        db_session.add(mapping)
    
    db_session.commit()
    return True


@pytest.fixture
def sample_donor_data():
    """Sample donor registration data for testing"""
    return {
        "pan": "ABCDE1234F",
        "aadhaar": "123456789012",
        "name": "Test Donor",
        "email": "donor@example.com",
        "phoneNumber": "+919876543210",
        "address": "123 Test Street, Test City"
    }


@pytest.fixture
def sample_ngo_data():
    """Sample NGO registration data for testing"""
    return {
        "registrationNumber": "NGO12345",
        "pan": "ABCDE1234N",
        "name": "Test NGO",
        "description": "A test NGO for charitable purposes",
        "causes": ["education", "healthcare"],
        "city": "Mumbai",
        "state": "Maharashtra",
        "phoneNumber": "+919876543210",
        "address": "456 NGO Street, Mumbai"
    }



@pytest.fixture
def donor(db_session):
    """Create a test donor"""
    from src.models.donor import Donor, LanguageEnum
    import uuid
    
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street, Test City",
        password_hash="hashed_password",
        is_active=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    # Set encrypted fields
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    donor.email = "donor@example.com"
    donor.phone_number = "+919876543210"
    
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def ngo(db_session):
    """Create a test NGO"""
    from src.models.ngo import NGO, NGOStatus
    from datetime import date
    import uuid
    
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="NGO12345",
        pan="ABCDE1234N",
        name="Test NGO",
        description="A test NGO for charitable purposes",
        causes=["education", "healthcare"],
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="ngo@example.com",
        address="456 NGO Street, Mumbai",
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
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
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


@pytest.fixture
def sample_ngos(db_session):
    """Create sample NGOs for testing search functionality"""
    from src.models.ngo import NGO, NGOStatus
    from datetime import date
    import uuid
    
    ngos = [
        NGO(
            id=str(uuid.uuid4()),
            registration_number="EDU001",
            pan="EDUAA1234A",
            name="Education for All Foundation",
            description="Providing quality education to underprivileged children across India",
            city="Mumbai",
            state="Maharashtra",
            phone_number="9876543210",
            email="contact@educationforall.org",
            causes=["Education", "Child Welfare"],
            bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
            status=NGOStatus.APPROVED,
            rating_overall=4.5,
            rating_compliance=4.8,
            rating_efficiency=4.2,
            rating_transparency=4.6,
            rating_legal_history=4.4,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        ),
        NGO(
            id=str(uuid.uuid4()),
            registration_number="HEALTH001",
            pan="HEAAA1234B",
            name="Healthcare Trust Mumbai",
            description="Providing free healthcare services to rural communities",
            city="Mumbai",
            state="Maharashtra",
            phone_number="9876543211",
            email="contact@healthcaretrust.org",
            causes=["Healthcare", "Rural Development"],
            bank_account={"account_number": "987654321", "ifsc": "HDFC0001234", "bank_name": "HDFC"},
            status=NGOStatus.APPROVED,
            rating_overall=4.2,
            rating_compliance=4.5,
            rating_efficiency=4.0,
            rating_transparency=4.3,
            rating_legal_history=4.0,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        ),
        NGO(
            id=str(uuid.uuid4()),
            registration_number="ENV001",
            pan="ENVAA1234C",
            name="Green Earth Foundation",
            description="Environmental conservation and tree plantation initiatives",
            city="Bangalore",
            state="Karnataka",
            phone_number="9876543212",
            email="contact@greenearth.org",
            causes=["Environment", "Animal Welfare"],
            bank_account={"account_number": "456789123", "ifsc": "ICIC0001234", "bank_name": "ICICI"},
            status=NGOStatus.APPROVED,
            rating_overall=4.7,
            rating_compliance=4.9,
            rating_efficiency=4.5,
            rating_transparency=4.8,
            rating_legal_history=4.6,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        ),
        NGO(
            id=str(uuid.uuid4()),
            registration_number="WOMEN001",
            pan="WOMAA1234D",
            name="Women Empowerment Society",
            description="Empowering women through skill development and education",
            city="Delhi",
            state="Delhi",
            phone_number="9876543213",
            email="contact@womenempowerment.org",
            causes=["Women Empowerment", "Skill Development", "Education"],
            bank_account={"account_number": "789123456", "ifsc": "AXIS0001234", "bank_name": "Axis"},
            status=NGOStatus.APPROVED,
            rating_overall=4.3,
            rating_compliance=4.4,
            rating_efficiency=4.2,
            rating_transparency=4.3,
            rating_legal_history=4.4,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        ),
        NGO(
            id=str(uuid.uuid4()),
            registration_number="CHILD001",
            pan="CHIAA1234E",
            name="Child Care Foundation",
            description="Supporting orphaned and underprivileged children with education and care",
            city="Chennai",
            state="Tamil Nadu",
            phone_number="9876543214",
            email="contact@childcare.org",
            causes=["Child Welfare", "Education"],
            bank_account={"account_number": "321654987", "ifsc": "SBIN0005678", "bank_name": "SBI"},
            status=NGOStatus.APPROVED,
            rating_overall=4.6,
            rating_compliance=4.7,
            rating_efficiency=4.5,
            rating_transparency=4.6,
            rating_legal_history=4.6,
            rating_last_updated=date.today(),
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        )
    ]
    
    for ngo in ngos:
        db_session.add(ngo)
    
    db_session.commit()
    
    return ngos
