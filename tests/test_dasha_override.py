"""
Tests for dasha override functionality (Task 8.1)
Requirements: BR-3
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, time
from src.main import app
from src.database import Base, get_db
from src.models.donor import Donor
from src.utils.auth import hash_password
import uuid


# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_dasha_override.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="function")
def setup_database():
    """Create test database and tables"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_donor(setup_database):
    """Create a test donor with birth details"""
    db = TestingSessionLocal()
    try:
        donor = Donor(
            id=str(uuid.uuid4()),
            name="Test Donor",
            password_hash=hash_password("test123"),
            address="123 Test St",
            date_of_birth=date(1990, 1, 1),
            time_of_birth=time(10, 30, 0),
            place_of_birth="Mumbai, India",
            birth_latitude=19.0760,
            birth_longitude=72.8777,
            current_mahadasha="Jupiter",
            current_antardasha="Venus",
            dasha_source="calculated",
            is_active=True,
            is_verified=True
        )
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.email = "testdonor@test.com"
        donor.phone_number = "9876543210"
        
        db.add(donor)
        db.commit()
        db.refresh(donor)
        return donor
    finally:
        db.close()


@pytest.fixture
def donor_token(test_donor):
    """Generate JWT token for test donor"""
    response = client.post(
        "/api/auth/donor/login",
        json={"phone_number": "9876543210", "password": "test123"}
    )
    if response.status_code == 200:
        return response.json()["access_token"]
    # Fallback: create token manually if login doesn't work
    from src.utils.auth import create_access_token
    token_data = {"sub": test_donor.id, "role": "donor"}
    return create_access_token(token_data)


def test_override_dasha_with_both_planets(test_donor, donor_token):
    """
    Test overriding dasha with both Mahadasha and Antardasha
    Requirements: BR-3.2, BR-3.3
    """
    response = client.post(
        "/api/donors/me/dasha/override",
        json={
            "antardasha_planet": "Mars",
            "mahadasha_planet": "Saturn"
        },
        headers={"Authorization": f"Bearer {donor_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["current_antardasha"] == "Mars"
    assert data["current_mahadasha"] == "Saturn"
    assert data["dasha_source"] == "manual_override"
    assert "successfully overridden" in data["message"].lower()


def test_override_dasha_antardasha_only(test_donor, donor_token):
    """
    Test overriding dasha with only Antardasha (Mahadasha optional)
    Requirements: BR-3.2
    """
    response = client.post(
        "/api/donors/me/dasha/override",
        json={
            "antardasha_planet": "Mercury"
        },
        headers={"Authorization": f"Bearer {donor_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["current_antardasha"] == "Mercury"
    assert data["current_mahadasha"] is None
    assert data["dasha_source"] == "manual_override"


def test_override_dasha_invalid_planet(donor_token):
    """
    Test overriding dasha with invalid planet name
    Requirements: BR-3.2
    """
    response = client.post(
        "/api/donors/me/dasha/override",
        json={
            "antardasha_planet": "InvalidPlanet"
        },
        headers={"Authorization": f"Bearer {donor_token}"}
    )
    
    assert response.status_code == 422  # Validation error
    assert "planet must be one of" in response.json()["detail"][0]["msg"].lower()


def test_override_dasha_clears_calculated_dates(test_donor, donor_token):
    """
    Test that override clears calculated dates
    Requirements: BR-3.3
    """
    # Verify donor has calculated dates before override
    db = TestingSessionLocal()
    try:
        donor = db.query(Donor).filter(Donor.id == test_donor.id).first()
        assert donor.current_mahadasha == "Jupiter"
        assert donor.current_antardasha == "Venus"
        assert donor.dasha_source == "calculated"
        
        # Override dasha
        response = client.post(
            "/api/donors/me/dasha/override",
            json={
                "antardasha_planet": "Sun",
                "mahadasha_planet": "Moon"
            },
            headers={"Authorization": f"Bearer {donor_token}"}
        )
        
        assert response.status_code == 200
        
        # Verify dates are cleared
        db.refresh(donor)
        assert donor.mahadasha_start_date is None
        assert donor.antardasha_start_date is None
        assert donor.mahadasha_end_date is None
        assert donor.antardasha_end_date is None
        assert donor.dasha_last_calculated is None
        assert donor.dasha_source == "manual_override"
    finally:
        db.close()


def test_clear_dasha_override(test_donor, donor_token):
    """
    Test clearing dasha override and recalculating
    Requirements: BR-3.5
    """
    # First override dasha
    client.post(
        "/api/donors/me/dasha/override",
        json={
            "antardasha_planet": "Rahu",
            "mahadasha_planet": "Ketu"
        },
        headers={"Authorization": f"Bearer {donor_token}"}
    )
    
    db = TestingSessionLocal()
    try:
        donor = db.query(Donor).filter(Donor.id == test_donor.id).first()
        assert donor.dasha_source == "manual_override"
        assert donor.current_antardasha == "Rahu"
        assert donor.current_mahadasha == "Ketu"
        
        # Clear override
        response = client.delete(
            "/api/donors/me/dasha/override",
            headers={"Authorization": f"Bearer {donor_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["dasha_source"] == "calculated"
        assert "recalculated" in data["message"].lower()
        
        # Verify dasha was recalculated
        db.refresh(donor)
        assert donor.dasha_source == "calculated"
        assert donor.current_mahadasha is not None
        assert donor.current_antardasha is not None
        assert donor.dasha_last_calculated is not None
    finally:
        db.close()


def test_clear_override_without_birth_details(setup_database, donor_token):
    """
    Test clearing override fails if birth details incomplete
    Requirements: BR-3.5
    """
    # Create donor without birth details
    db = TestingSessionLocal()
    try:
        donor = Donor(
            id=str(uuid.uuid4()),
            name="Test Donor No Birth",
            password_hash=hash_password("test123"),
            address="456 Test St",
            current_mahadasha="Jupiter",
            current_antardasha="Venus",
            dasha_source="manual_override",
            is_active=True,
            is_verified=True
        )
        donor.pan = "ABCDE1234G"
        donor.aadhaar = "123456789013"
        donor.email = "nobirth@test.com"
        donor.phone_number = "9876543211"
        
        db.add(donor)
        db.commit()
        db.refresh(donor)
        
        # Generate token for this donor
        from src.utils.auth import create_access_token
        token_data = {"sub": donor.id, "role": "donor"}
        token = create_access_token(token_data)
        
        # Try to clear override
        response = client.delete(
            "/api/donors/me/dasha/override",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 400
        assert "birth details incomplete" in response.json()["detail"].lower()
    finally:
        db.close()


def test_override_requires_authentication():
    """
    Test that override endpoint requires authentication
    Requirements: BR-3
    """
    response = client.post(
        "/api/donors/me/dasha/override",
        json={
            "antardasha_planet": "Mars"
        }
    )
    
    assert response.status_code == 401


def test_override_all_nine_planets(donor_token):
    """
    Test overriding with all nine Navagraha planets
    Requirements: BR-3.2
    """
    planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
    
    for planet in planets:
        response = client.post(
            "/api/donors/me/dasha/override",
            json={
                "antardasha_planet": planet
            },
            headers={"Authorization": f"Bearer {donor_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["current_antardasha"] == planet
        assert data["dasha_source"] == "manual_override"
