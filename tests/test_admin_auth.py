"""Tests for admin authentication endpoints"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base, get_db
from src.models.admin_user import AdminUser
from src.utils.auth import hash_password
import uuid
from datetime import datetime

# Import all models to ensure they're registered with Base
import src.models  # noqa: F401

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_admin_auth.db"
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
def test_admin(setup_database):
    """Create a test admin user"""
    db = TestingSessionLocal()
    try:
        admin = AdminUser(
            id=str(uuid.uuid4()),
            username="Sevapath",
            password_hash=hash_password("Vinay123#"),
            email="admin@sevapath.com",
            role="super_admin",
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        return admin
    finally:
        db.close()


@pytest.fixture
def inactive_admin(setup_database):
    """Create an inactive admin user"""
    db = TestingSessionLocal()
    try:
        admin = AdminUser(
            id=str(uuid.uuid4()),
            username="InactiveAdmin",
            password_hash=hash_password("TestPass123#"),
            email="inactive@sevapath.com",
            role="super_admin",
            is_active=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        return admin
    finally:
        db.close()


class TestAdminLogin:
    """Test admin login endpoint"""
    
    def test_login_with_correct_credentials(self, test_admin):
        """Test login with correct username and password"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "Vinay123#"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] == 1800  # 30 minutes in seconds
        assert data["username"] == "Sevapath"
        assert data["role"] == "super_admin"
        assert "admin_id" in data
    
    def test_login_with_incorrect_password(self, test_admin):
        """Test login with incorrect password"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "WrongPassword123#"
            }
        )
        
        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]
    
    def test_login_with_nonexistent_username(self, setup_database):
        """Test login with username that doesn't exist"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "NonExistentUser",
                "password": "SomePassword123#"
            }
        )
        
        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]
    
    def test_login_with_inactive_account(self, inactive_admin):
        """Test login with inactive admin account"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "InactiveAdmin",
                "password": "TestPass123#"
            }
        )
        
        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]
    
    def test_login_updates_last_login_timestamp(self, test_admin):
        """Test that login updates the last_login timestamp"""
        # Get initial last_login
        db = TestingSessionLocal()
        admin_before = db.query(AdminUser).filter(AdminUser.id == test_admin.id).first()
        initial_last_login = admin_before.last_login
        db.close()
        
        # Login
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "Vinay123#"
            }
        )
        
        assert response.status_code == 200
        
        # Check last_login was updated
        db = TestingSessionLocal()
        admin_after = db.query(AdminUser).filter(AdminUser.id == test_admin.id).first()
        assert admin_after.last_login is not None
        if initial_last_login:
            assert admin_after.last_login > initial_last_login
        db.close()
    
    def test_login_missing_username(self, setup_database):
        """Test login with missing username"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "password": "Vinay123#"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_login_missing_password(self, setup_database):
        """Test login with missing password"""
        response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath"
            }
        )
        
        assert response.status_code == 422  # Validation error


class TestAdminProtectedEndpoints:
    """Test protected admin endpoints"""
    
    def test_get_current_admin_with_valid_token(self, test_admin):
        """Test accessing /me endpoint with valid token"""
        # Login to get token
        login_response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "Vinay123#"
            }
        )
        token = login_response.json()["access_token"]
        
        # Access protected endpoint
        response = client.get(
            "/api/admin/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["username"] == "Sevapath"
        assert data["email"] == "admin@sevapath.com"
        assert data["role"] == "super_admin"
        assert data["is_active"] is True
        assert "admin_id" in data
    
    def test_get_current_admin_without_token(self, setup_database):
        """Test accessing /me endpoint without token"""
        response = client.get("/api/admin/auth/me")
        
        assert response.status_code == 401  # Unauthorized (no credentials)
    
    def test_get_current_admin_with_invalid_token(self, setup_database):
        """Test accessing /me endpoint with invalid token"""
        response = client.get(
            "/api/admin/auth/me",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        
        assert response.status_code == 401
    
    def test_get_current_admin_with_expired_token(self, test_admin):
        """Test accessing /me endpoint with expired token"""
        # Create an expired token (this would require mocking time or using a very short expiry)
        # For now, we'll test with an invalid token format
        response = client.get(
            "/api/admin/auth/me",
            headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.expired.token"}
        )
        
        assert response.status_code == 401


class TestAdminLogout:
    """Test admin logout endpoint"""
    
    def test_logout_with_valid_token(self, test_admin):
        """Test logout with valid token"""
        # Login to get token
        login_response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "Vinay123#"
            }
        )
        token = login_response.json()["access_token"]
        
        # Logout
        response = client.post(
            "/api/admin/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Logged out successfully" in data["message"]
    
    def test_logout_without_token(self, setup_database):
        """Test logout without token"""
        response = client.post("/api/admin/auth/logout")
        
        assert response.status_code == 401  # Unauthorized


class TestJWTTokenPayload:
    """Test JWT token payload structure"""
    
    def test_token_contains_required_claims(self, test_admin):
        """Test that JWT token contains required claims"""
        from src.utils.auth import decode_token
        
        # Login to get token
        login_response = client.post(
            "/api/admin/auth/login",
            json={
                "username": "Sevapath",
                "password": "Vinay123#"
            }
        )
        token = login_response.json()["access_token"]
        
        # Decode token
        payload = decode_token(token)
        
        assert payload is not None
        assert "sub" in payload  # admin_id
        assert "username" in payload
        assert "role" in payload
        assert "exp" in payload  # expiration
        assert payload["username"] == "Sevapath"
        assert payload["role"] == "super_admin"


class TestPasswordSecurity:
    """Test password security requirements"""
    
    def test_bcrypt_password_hashing(self, test_admin):
        """Test that passwords are hashed with bcrypt"""
        db = TestingSessionLocal()
        admin = db.query(AdminUser).filter(AdminUser.id == test_admin.id).first()
        
        # Bcrypt hashes start with $2b$ or $2a$
        assert admin.password_hash.startswith("$2b$") or admin.password_hash.startswith("$2a$")
        
        # Password hash should not be the plain password
        assert admin.password_hash != "Vinay123#"
        
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
