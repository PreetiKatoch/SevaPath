"""Tests for Admin Causes API"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database import Base, get_db
from src.main import app
from src.models.admin_user import AdminUser
from src.models.ngo_cause import NGOCause
from src.utils.auth import hash_password, create_access_token
import uuid
from datetime import datetime, timedelta

# Test database setup
TEST_DATABASE_URL = "sqlite:///./test_admin_causes.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    # Import all models to ensure they're registered with Base.metadata
    import src.models
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database override"""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    # Override the database dependency BEFORE creating the client
    app.dependency_overrides[get_db] = override_get_db
    
    # Create client with the app that has overridden dependencies
    with TestClient(app) as test_client:
        yield test_client
    
    # Clear overrides after test
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db):
    """Create a test admin user"""
    admin_id = str(uuid.uuid4())
    admin = AdminUser(
        id=admin_id,
        username="testadmin",
        password_hash=hash_password("password123"),
        email="admin@test.com",
        role="super_admin",
        is_active=True
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def admin_token(admin_user):
    """Generate JWT token for admin user"""
    token_data = {
        "sub": admin_user.id,
        "username": admin_user.username,
        "role": admin_user.role
    }
    token = create_access_token(token_data, expires_delta=timedelta(minutes=30))
    return token


@pytest.fixture
def auth_headers(admin_token):
    """Create authorization headers"""
    return {"Authorization": f"Bearer {admin_token}"}


class TestAdminCausesAPI:
    """Test suite for Admin Causes API"""
    
    def test_create_cause_success(self, client, auth_headers, db):
        """Test successful cause creation"""
        cause_data = {
            "cause_code": "Women_skill",
            "display_name": "Women Skill Development",
            "description": "Training and skill development for women",
            "display_order": 1
        }
        
        response = client.post(
            "/admin/causes",
            json=cause_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["cause_code"] == "Women_skill"
        assert data["display_name"] == "Women Skill Development"
        assert data["is_active"] is True
        assert "id" in data
        
        # Verify in database
        cause = db.query(NGOCause).filter(NGOCause.cause_code == "Women_skill").first()
        assert cause is not None
        assert cause.display_name == "Women Skill Development"
    
    def test_create_cause_duplicate_code(self, client, auth_headers, db):
        """Test creating cause with duplicate code fails"""
        # Create first cause
        cause = NGOCause(
            id=str(uuid.uuid4()),
            cause_code="Women_skill",
            display_name="Women Skill Development",
            is_active=True,
            display_order=1
        )
        db.add(cause)
        db.commit()
        
        # Try to create duplicate
        cause_data = {
            "cause_code": "Women_skill",
            "display_name": "Another Women Skill",
            "display_order": 2
        }
        
        response = client.post(
            "/admin/causes",
            json=cause_data,
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_create_cause_unauthorized(self, client, db):
        """Test creating cause without authentication fails"""
        cause_data = {
            "cause_code": "Women_skill",
            "display_name": "Women Skill Development",
            "display_order": 1
        }
        
        response = client.post("/admin/causes", json=cause_data)
        
        assert response.status_code == 401
    
    def test_list_causes_all(self, client, auth_headers, db):
        """Test listing all causes (including inactive)"""
        # Create test causes
        causes = [
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Women_skill",
                display_name="Women Skill Development",
                is_active=True,
                display_order=1
            ),
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Children_education",
                display_name="Children Education",
                is_active=True,
                display_order=2
            ),
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Elderly_care",
                display_name="Elderly Care",
                is_active=False,
                display_order=3
            )
        ]
        for cause in causes:
            db.add(cause)
        db.commit()
        
        response = client.get("/admin/causes", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["causes"]) == 3
    
    def test_list_causes_active_only(self, client, auth_headers, db):
        """Test listing only active causes"""
        # Create test causes
        causes = [
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Women_skill",
                display_name="Women Skill Development",
                is_active=True,
                display_order=1
            ),
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Elderly_care",
                display_name="Elderly Care",
                is_active=False,
                display_order=2
            )
        ]
        for cause in causes:
            db.add(cause)
        db.commit()
        
        response = client.get(
            "/admin/causes?is_active=true",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["causes"]) == 1
        assert data["causes"][0]["is_active"] is True
    
    def test_get_cause_by_id(self, client, auth_headers, db):
        """Test getting a specific cause by ID"""
        cause_id = str(uuid.uuid4())
        cause = NGOCause(
            id=cause_id,
            cause_code="Women_skill",
            display_name="Women Skill Development",
            is_active=True,
            display_order=1
        )
        db.add(cause)
        db.commit()
        
        response = client.get(
            f"/admin/causes/{cause_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == cause_id
        assert data["cause_code"] == "Women_skill"
    
    def test_get_cause_not_found(self, client, auth_headers):
        """Test getting non-existent cause returns 404"""
        fake_id = str(uuid.uuid4())
        response = client.get(
            f"/admin/causes/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_update_cause_success(self, client, auth_headers, db):
        """Test successful cause update"""
        cause_id = str(uuid.uuid4())
        cause = NGOCause(
            id=cause_id,
            cause_code="Women_skill",
            display_name="Women Skill Development",
            is_active=True,
            display_order=1
        )
        db.add(cause)
        db.commit()
        
        update_data = {
            "display_name": "Women Empowerment",
            "description": "Updated description",
            "display_order": 5
        }
        
        response = client.put(
            f"/admin/causes/{cause_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["display_name"] == "Women Empowerment"
        assert data["description"] == "Updated description"
        assert data["display_order"] == 5
        assert data["cause_code"] == "Women_skill"  # Unchanged
    
    def test_update_cause_duplicate_code(self, client, auth_headers, db):
        """Test updating cause to duplicate code fails"""
        # Create two causes
        cause1 = NGOCause(
            id=str(uuid.uuid4()),
            cause_code="Women_skill",
            display_name="Women Skill Development",
            is_active=True,
            display_order=1
        )
        cause2_id = str(uuid.uuid4())
        cause2 = NGOCause(
            id=cause2_id,
            cause_code="Children_education",
            display_name="Children Education",
            is_active=True,
            display_order=2
        )
        db.add(cause1)
        db.add(cause2)
        db.commit()
        
        # Try to update cause2 to use cause1's code
        update_data = {"cause_code": "Women_skill"}
        
        response = client.put(
            f"/admin/causes/{cause2_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_delete_cause_success(self, client, auth_headers, db):
        """Test successful cause soft delete"""
        cause_id = str(uuid.uuid4())
        cause = NGOCause(
            id=cause_id,
            cause_code="Women_skill",
            display_name="Women Skill Development",
            is_active=True,
            display_order=1
        )
        db.add(cause)
        db.commit()
        
        response = client.delete(
            f"/admin/causes/{cause_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert response.json()["success"] is True
        
        # Verify soft delete (is_active = False)
        db.refresh(cause)
        assert cause.is_active is False
    
    def test_delete_cause_not_found(self, client, auth_headers):
        """Test deleting non-existent cause returns 404"""
        fake_id = str(uuid.uuid4())
        response = client.delete(
            f"/admin/causes/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404


class TestPublicCausesAPI:
    """Test suite for Public Causes API"""
    
    def test_get_active_causes_public(self, client, db):
        """Test public endpoint returns only active causes"""
        # Create test causes
        causes = [
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Women_skill",
                display_name="Women Skill Development",
                is_active=True,
                display_order=1
            ),
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Children_education",
                display_name="Children Education",
                is_active=True,
                display_order=2
            ),
            NGOCause(
                id=str(uuid.uuid4()),
                cause_code="Elderly_care",
                display_name="Elderly Care",
                is_active=False,
                display_order=3
            )
        ]
        for cause in causes:
            db.add(cause)
        db.commit()
        
        # Public endpoint - no auth required (note: uses /api/causes prefix)
        response = client.get("http://testserver/api/causes")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2  # Only active causes
        assert all(cause["display_order"] <= data[i+1]["display_order"] 
                  for i, cause in enumerate(data[:-1]))  # Ordered by display_order
    
    def test_get_active_causes_empty(self, client, db):
        """Test public endpoint with no active causes"""
        # Create only inactive cause
        cause = NGOCause(
            id=str(uuid.uuid4()),
            cause_code="Elderly_care",
            display_name="Elderly Care",
            is_active=False,
            display_order=1
        )
        db.add(cause)
        db.commit()
        
        response = client.get("http://testserver/api/causes")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 0
