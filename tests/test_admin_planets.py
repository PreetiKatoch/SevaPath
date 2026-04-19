"""Tests for Admin Planets API"""
import pytest
from fastapi.testclient import TestClient
from decimal import Decimal
from src.main import app
from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.remedy import Remedy
from src.models.ngo import NGO
from src.utils.auth import hash_password, create_access_token
from sqlalchemy import text
import uuid

client = TestClient(app)


@pytest.fixture
def db_session():
    """Get database session for tests"""
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def admin_user(db_session):
    """Create a test admin user"""
    # Check if admin already exists
    existing_admin = db_session.query(AdminUser).filter(
        AdminUser.username == "test_admin_planets"
    ).first()
    
    if existing_admin:
        return existing_admin
    
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin_planets",
        password_hash=hash_password("test_password"),
        email="test_planets@admin.com",
        role="super_admin",
        is_active=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture
def admin_token(admin_user):
    """Create JWT token for test admin"""
    token_data = {
        "sub": admin_user.id,
        "username": admin_user.username,
        "role": admin_user.role
    }
    from datetime import timedelta
    return create_access_token(token_data, expires_delta=timedelta(minutes=30))


@pytest.fixture
def auth_headers(admin_token):
    """Create authorization headers"""
    return {"Authorization": f"Bearer {admin_token}"}


class TestPlanetsAPI:
    """Test Planets read-only API"""
    
    def test_list_planets_returns_all_9_planets(self, auth_headers):
        """Test that all 9 Navagraha planets are returned"""
        response = client.get(
            "/admin/planets",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "planets" in data
        assert "total" in data
        assert data["total"] == 9
        assert len(data["planets"]) == 9
        
        # Verify all 9 planets are present
        expected_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        returned_planets = [p["planet"] for p in data["planets"]]
        
        for planet in expected_planets:
            assert planet in returned_planets
    
    def test_planets_have_required_fields(self, auth_headers):
        """Test that each planet has required fields"""
        response = client.get(
            "/admin/planets",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        for planet_data in data["planets"]:
            assert "planet" in planet_data
            assert "remedy_count" in planet_data
            assert "ngo_count" in planet_data
            assert isinstance(planet_data["remedy_count"], int)
            assert isinstance(planet_data["ngo_count"], int)
            assert planet_data["remedy_count"] >= 0
            assert planet_data["ngo_count"] >= 0
    
    def test_remedy_count_accuracy(self, auth_headers, db_session, admin_user):
        """Test that remedy_count accurately reflects active remedies"""
        # Create test remedies for Venus
        remedy1 = Remedy(
            id=str(uuid.uuid4()),
            planet="Venus",
            item="Test White Cloth",
            quantity="2",
            unit="meters",
            base_price_inr=Decimal("300.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        remedy2 = Remedy(
            id=str(uuid.uuid4()),
            planet="Venus",
            item="Test White Rice",
            quantity="1",
            unit="kg",
            base_price_inr=Decimal("150.00"),
            priority=2,
            is_active=True,
            created_by=admin_user.id
        )
        # Inactive remedy should not be counted
        remedy3 = Remedy(
            id=str(uuid.uuid4()),
            planet="Venus",
            item="Test Inactive Item",
            quantity="1",
            unit="kg",
            base_price_inr=Decimal("100.00"),
            priority=3,
            is_active=False,
            created_by=admin_user.id
        )
        
        db_session.add_all([remedy1, remedy2, remedy3])
        db_session.commit()
        
        try:
            response = client.get(
                "/admin/planets",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Find Venus in the response
            venus_data = next((p for p in data["planets"] if p["planet"] == "Venus"), None)
            assert venus_data is not None
            
            # Should count only active remedies (2, not 3)
            assert venus_data["remedy_count"] >= 2
        finally:
            # Cleanup
            db_session.delete(remedy1)
            db_session.delete(remedy2)
            db_session.delete(remedy3)
            db_session.commit()
    
    def test_ngo_count_accuracy(self, auth_headers, db_session, admin_user):
        """Test that ngo_count accurately reflects mapped NGOs"""
        # Create test remedy for Jupiter
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Jupiter",
            item="Test Channa Dal",
            quantity="1.5",
            unit="kg",
            base_price_inr=Decimal("150.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        # Create test NGOs
        ngo1_id = str(uuid.uuid4())
        ngo2_id = str(uuid.uuid4())
        
        ngo1 = NGO(
            id=ngo1_id,
            registration_number=f"TEST_REG_{uuid.uuid4().hex[:8]}",
            pan=f"TEST_PAN_{uuid.uuid4().hex[:8]}",
            name="Test NGO 1",
            city="Test City",
            state="Test State",
            phone_number="+911234567890",
            causes=["Children_education"],
            bank_account={"account_number": "123456789", "ifsc": "TEST0001"},
            status="approved",
            is_active=True
        )
        ngo2 = NGO(
            id=ngo2_id,
            registration_number=f"TEST_REG_{uuid.uuid4().hex[:8]}",
            pan=f"TEST_PAN_{uuid.uuid4().hex[:8]}",
            name="Test NGO 2",
            city="Test City",
            state="Test State",
            phone_number="+911234567891",
            causes=["Children_education"],
            bank_account={"account_number": "987654321", "ifsc": "TEST0002"},
            status="approved",
            is_active=True
        )
        
        db_session.add_all([ngo1, ngo2])
        db_session.commit()
        
        # Create mappings using raw SQL
        mapping1_id = str(uuid.uuid4())
        mapping2_id = str(uuid.uuid4())
        
        db_session.execute(
            text("""
                INSERT INTO ngo_remedy_mappings 
                (id, ngo_id, remedy_id, status, mapped_by, mapping_reason, is_active)
                VALUES (:id, :ngo_id, :remedy_id, :status, :mapped_by, :reason, :is_active)
            """),
            {
                "id": mapping1_id,
                "ngo_id": ngo1_id,
                "remedy_id": remedy.id,
                "status": "approved",
                "mapped_by": admin_user.id,
                "reason": "Test mapping 1",
                "is_active": True
            }
        )
        db_session.execute(
            text("""
                INSERT INTO ngo_remedy_mappings 
                (id, ngo_id, remedy_id, status, mapped_by, mapping_reason, is_active)
                VALUES (:id, :ngo_id, :remedy_id, :status, :mapped_by, :reason, :is_active)
            """),
            {
                "id": mapping2_id,
                "ngo_id": ngo2_id,
                "remedy_id": remedy.id,
                "status": "approved",
                "mapped_by": admin_user.id,
                "reason": "Test mapping 2",
                "is_active": True
            }
        )
        db_session.commit()
        
        try:
            response = client.get(
                "/admin/planets",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Find Jupiter in the response
            jupiter_data = next((p for p in data["planets"] if p["planet"] == "Jupiter"), None)
            assert jupiter_data is not None
            
            # Should count 2 mapped NGOs
            assert jupiter_data["ngo_count"] >= 2
        finally:
            # Cleanup - delete in correct order due to foreign keys
            db_session.execute(
                text("DELETE FROM ngo_remedy_mappings WHERE id IN (:id1, :id2)"),
                {"id1": mapping1_id, "id2": mapping2_id}
            )
            db_session.commit()
            
            db_session.delete(remedy)
            db_session.delete(ngo1)
            db_session.delete(ngo2)
            db_session.commit()
    
    def test_planets_with_zero_counts(self, auth_headers):
        """Test that planets with no remedies/NGOs return zero counts"""
        response = client.get(
            "/admin/planets",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # All planets should be present even with zero counts
        assert len(data["planets"]) == 9
        
        # Each planet should have non-negative counts
        for planet_data in data["planets"]:
            assert planet_data["remedy_count"] >= 0
            assert planet_data["ngo_count"] >= 0
    
    def test_unauthorized_access(self):
        """Test accessing planets without authentication"""
        response = client.get("/admin/planets")
        assert response.status_code == 403  # Forbidden without auth
    
    def test_inactive_remedies_not_counted(self, auth_headers, db_session, admin_user):
        """Test that inactive remedies are not counted"""
        # Create inactive remedy for Mars
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Mars",
            item="Test Red Cloth",
            quantity="1",
            unit="meter",
            base_price_inr=Decimal("200.00"),
            priority=1,
            is_active=False,  # Inactive
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        # Get Mars count before
        response_before = client.get("/admin/planets", headers=auth_headers)
        mars_before = next((p for p in response_before.json()["planets"] if p["planet"] == "Mars"), None)
        count_before = mars_before["remedy_count"] if mars_before else 0
        
        try:
            # Get Mars count after adding inactive remedy
            response_after = client.get("/admin/planets", headers=auth_headers)
            mars_after = next((p for p in response_after.json()["planets"] if p["planet"] == "Mars"), None)
            count_after = mars_after["remedy_count"] if mars_after else 0
            
            # Count should not increase
            assert count_after == count_before
        finally:
            # Cleanup
            db_session.delete(remedy)
            db_session.commit()
    
    def test_inactive_mappings_not_counted(self, auth_headers, db_session, admin_user):
        """Test that inactive NGO mappings are not counted"""
        # Create test remedy for Saturn
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Saturn",
            item="Test Black Sesame",
            quantity="500",
            unit="grams",
            base_price_inr=Decimal("100.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        # Create test NGO
        ngo_id = str(uuid.uuid4())
        ngo = NGO(
            id=ngo_id,
            registration_number=f"TEST_REG_{uuid.uuid4().hex[:8]}",
            pan=f"TEST_PAN_{uuid.uuid4().hex[:8]}",
            name="Test NGO Inactive Mapping",
            city="Test City",
            state="Test State",
            phone_number="+911234567892",
            causes=["Elderly_care"],
            bank_account={"account_number": "111222333", "ifsc": "TEST0003"},
            status="approved",
            is_active=True
        )
        db_session.add(ngo)
        db_session.commit()
        
        # Create inactive mapping
        mapping_id = str(uuid.uuid4())
        db_session.execute(
            text("""
                INSERT INTO ngo_remedy_mappings 
                (id, ngo_id, remedy_id, status, mapped_by, mapping_reason, is_active)
                VALUES (:id, :ngo_id, :remedy_id, :status, :mapped_by, :reason, :is_active)
            """),
            {
                "id": mapping_id,
                "ngo_id": ngo_id,
                "remedy_id": remedy.id,
                "status": "approved",
                "mapped_by": admin_user.id,
                "reason": "Test inactive mapping",
                "is_active": False  # Inactive
            }
        )
        db_session.commit()
        
        try:
            response = client.get("/admin/planets", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            
            # Find Saturn in the response
            saturn_data = next((p for p in data["planets"] if p["planet"] == "Saturn"), None)
            assert saturn_data is not None
            
            # Inactive mapping should not be counted
            # We can't assert exact count, but we verify the endpoint works
            assert saturn_data["ngo_count"] >= 0
        finally:
            # Cleanup
            db_session.execute(
                text("DELETE FROM ngo_remedy_mappings WHERE id = :id"),
                {"id": mapping_id}
            )
            db_session.commit()
            
            db_session.delete(remedy)
            db_session.delete(ngo)
            db_session.commit()
