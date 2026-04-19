"""Tests for Admin Remedies API"""
import pytest
from fastapi.testclient import TestClient
from decimal import Decimal
from src.main import app
from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.remedy import Remedy
from src.utils.auth import hash_password, create_access_token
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
        AdminUser.username == "test_admin"
    ).first()
    
    if existing_admin:
        return existing_admin
    
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin",
        password_hash=hash_password("test_password"),
        email="test@admin.com",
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


class TestRemedyCRUD:
    """Test Remedy CRUD operations"""
    
    def test_create_remedy_success(self, auth_headers, db_session):
        """Test creating a remedy successfully"""
        remedy_data = {
            "planet": "Venus",
            "item": "White Cloth",
            "quantity": "2",
            "unit": "meters",
            "recipient_type": "women",
            "base_price_inr": 300.00,
            "priority": 1
        }
        
        response = client.post(
            "/admin/remedies",
            json=remedy_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["planet"] == "Venus"
        assert data["item"] == "White Cloth"
        assert data["base_price_inr"] == 300.00
        assert data["priority"] == 1
        assert data["is_active"] is True
        
        # Cleanup
        remedy = db_session.query(Remedy).filter(Remedy.id == data["id"]).first()
        if remedy:
            db_session.delete(remedy)
            db_session.commit()
    
    def test_create_remedy_invalid_planet(self, auth_headers):
        """Test creating a remedy with invalid planet"""
        remedy_data = {
            "planet": "InvalidPlanet",
            "item": "Test Item",
            "quantity": "1",
            "unit": "kg",
            "base_price_inr": 100.00,
            "priority": 1
        }
        
        response = client.post(
            "/admin/remedies",
            json=remedy_data,
            headers=auth_headers
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_create_remedy_invalid_price(self, auth_headers):
        """Test creating a remedy with invalid price"""
        remedy_data = {
            "planet": "Jupiter",
            "item": "Test Item",
            "quantity": "1",
            "unit": "kg",
            "base_price_inr": -100.00,
            "priority": 1
        }
        
        response = client.post(
            "/admin/remedies",
            json=remedy_data,
            headers=auth_headers
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_create_remedy_invalid_priority(self, auth_headers):
        """Test creating a remedy with invalid priority"""
        remedy_data = {
            "planet": "Mars",
            "item": "Test Item",
            "quantity": "1",
            "unit": "kg",
            "base_price_inr": 100.00,
            "priority": 100  # Out of range (1-99)
        }
        
        response = client.post(
            "/admin/remedies",
            json=remedy_data,
            headers=auth_headers
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_list_remedies(self, auth_headers, db_session, admin_user):
        """Test listing remedies"""
        # Create test remedies
        remedy1 = Remedy(
            id=str(uuid.uuid4()),
            planet="Sun",
            item="Red Cloth",
            quantity="1",
            unit="meter",
            base_price_inr=Decimal("200.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        remedy2 = Remedy(
            id=str(uuid.uuid4()),
            planet="Moon",
            item="White Rice",
            quantity="1",
            unit="kg",
            base_price_inr=Decimal("150.00"),
            priority=2,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add_all([remedy1, remedy2])
        db_session.commit()
        
        try:
            response = client.get(
                "/admin/remedies",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "remedies" in data
            assert "total" in data
            assert len(data["remedies"]) >= 2
        finally:
            # Cleanup
            db_session.delete(remedy1)
            db_session.delete(remedy2)
            db_session.commit()
    
    def test_list_remedies_filter_by_planet(self, auth_headers, db_session, admin_user):
        """Test listing remedies filtered by planet"""
        # Create test remedy
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Saturn",
            item="Black Sesame",
            quantity="500",
            unit="grams",
            base_price_inr=Decimal("100.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        try:
            response = client.get(
                "/admin/remedies?planet=Saturn",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert all(r["planet"] == "Saturn" for r in data["remedies"])
        finally:
            # Cleanup
            db_session.delete(remedy)
            db_session.commit()
    
    def test_get_remedy_by_id(self, auth_headers, db_session, admin_user):
        """Test getting a remedy by ID"""
        # Create test remedy
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Mercury",
            item="Green Cloth",
            quantity="1",
            unit="meter",
            base_price_inr=Decimal("250.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        try:
            response = client.get(
                f"/admin/remedies/{remedy.id}",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == remedy.id
            assert data["planet"] == "Mercury"
            assert data["item"] == "Green Cloth"
        finally:
            # Cleanup
            db_session.delete(remedy)
            db_session.commit()
    
    def test_update_remedy(self, auth_headers, db_session, admin_user):
        """Test updating a remedy"""
        # Create test remedy
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Jupiter",
            item="Yellow Cloth",
            quantity="1",
            unit="meter",
            base_price_inr=Decimal("300.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        try:
            # Update remedy
            update_data = {
                "base_price_inr": 350.00,
                "priority": 2
            }
            
            response = client.put(
                f"/admin/remedies/{remedy.id}",
                json=update_data,
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["base_price_inr"] == 350.00
            assert data["priority"] == 2
        finally:
            # Cleanup
            db_session.delete(remedy)
            db_session.commit()
    
    def test_delete_remedy(self, auth_headers, db_session, admin_user):
        """Test soft deleting a remedy"""
        # Create test remedy
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet="Rahu",
            item="Black Cloth",
            quantity="1",
            unit="meter",
            base_price_inr=Decimal("200.00"),
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy)
        db_session.commit()
        
        try:
            # Delete remedy
            response = client.delete(
                f"/admin/remedies/{remedy.id}",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            
            # Verify soft delete
            db_session.refresh(remedy)
            assert remedy.is_active is False
        finally:
            # Cleanup
            db_session.delete(remedy)
            db_session.commit()
    
    def test_unauthorized_access(self):
        """Test accessing remedies without authentication"""
        response = client.get("/admin/remedies")
        assert response.status_code == 403  # Forbidden without auth
