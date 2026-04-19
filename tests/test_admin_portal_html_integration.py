"""
Integration tests for Admin Portal HTML conversion
Tests all authentication flows and management workflows
"""
import pytest
import requests
import time
from datetime import datetime, timedelta


BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/admin"


class TestAuthenticationFlow:
    """Test complete authentication flow - Task 15.1"""
    
    def test_login_with_valid_credentials(self, test_db, default_admin):
        """Test login with valid credentials returns JWT token"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "Testing123#"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["username"] == "Sevapath"
        assert data["role"] == "super_admin"
        assert data["token_type"] == "bearer"
    
    def test_login_with_invalid_credentials(self, test_db, default_admin):
        """Test login with invalid credentials returns error"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "WrongPassword123#"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    def test_login_with_nonexistent_user(self, test_db):
        """Test login with non-existent user returns error"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "NonExistentUser",
                "password": "Testing123#"
            }
        )
        
        assert response.status_code == 401
    
    def test_password_change_with_valid_old_password(self, test_db, default_admin):
        """Test password change with valid old password succeeds"""
        # First login to get token
        login_response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "Testing123#"
            }
        )
        assert login_response.status_code == 200
        
        # Change password
        response = requests.post(
            f"{API_BASE}/auth/change-password",
            json={
                "username": "Sevapath",
                "old_password": "Testing123#",
                "new_password": "NewPassword123#"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Password changed successfully"
        
        # Verify can login with new password
        new_login_response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "NewPassword123#"
            }
        )
        assert new_login_response.status_code == 200
        
        # Reset password back for other tests
        requests.post(
            f"{API_BASE}/auth/change-password",
            json={
                "username": "Sevapath",
                "old_password": "NewPassword123#",
                "new_password": "Testing123#"
            }
        )
    
    def test_password_change_with_invalid_old_password(self, test_db, default_admin):
        """Test password change with invalid old password fails"""
        response = requests.post(
            f"{API_BASE}/auth/change-password",
            json={
                "username": "Sevapath",
                "old_password": "WrongPassword123#",
                "new_password": "NewPassword123#"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    def test_password_change_with_weak_password(self, test_db, default_admin):
        """Test password change with weak password fails validation"""
        response = requests.post(
            f"{API_BASE}/auth/change-password",
            json={
                "username": "Sevapath",
                "old_password": "Testing123#",
                "new_password": "weak"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_forgot_password_with_valid_credentials(self, test_db, default_admin):
        """Test forgot password with valid username and email generates reset token"""
        response = requests.post(
            f"{API_BASE}/auth/forgot-password",
            json={
                "username": "Sevapath",
                "email": "admin@sevapath.com"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "reset" in data["message"].lower()
    
    def test_forgot_password_with_invalid_credentials(self, test_db, default_admin):
        """Test forgot password with invalid credentials fails"""
        response = requests.post(
            f"{API_BASE}/auth/forgot-password",
            json={
                "username": "Sevapath",
                "email": "wrong@email.com"
            }
        )
        
        assert response.status_code == 404
    
    def test_authenticated_endpoint_requires_token(self, test_db):
        """Test authenticated endpoints require valid JWT token"""
        response = requests.get(f"{API_BASE}/ngos")
        
        assert response.status_code == 401
    
    def test_authenticated_endpoint_with_invalid_token(self, test_db):
        """Test authenticated endpoints reject invalid tokens"""
        response = requests.get(
            f"{API_BASE}/ngos",
            headers={"Authorization": "Bearer invalid_token"}
        )
        
        assert response.status_code == 401


class TestNGOManagementWorkflows:
    """Test NGO management workflows - Task 15.2"""
    
    @pytest.fixture
    def admin_token(self, test_db, default_admin):
        """Get admin authentication token"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "Testing123#"
            }
        )
        return response.json()["access_token"]
    
    def test_ngo_search_and_filtering(self, test_db, admin_token, sample_ngo):
        """Test NGO search and filtering functionality"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Test search by name
        response = requests.get(
            f"{API_BASE}/ngos",
            headers=headers,
            params={"search": sample_ngo["name"][:10]}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0
        
        # Test filter by status
        response = requests.get(
            f"{API_BASE}/ngos",
            headers=headers,
            params={"status": "pending"}
        )
        assert response.status_code == 200
    
    def test_ngo_approval_workflow(self, test_db, admin_token, sample_ngo):
        """Test NGO approval workflow"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/ngos/{sample_ngo['id']}/approve",
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "approved"
    
    def test_ngo_rejection_workflow(self, test_db, admin_token, sample_ngo):
        """Test NGO rejection workflow requires reason"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/ngos/{sample_ngo['id']}/reject",
            headers=headers,
            json={"reason": "Incomplete documentation provided"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "rejected"
    
    def test_ngo_detail_view_and_updates(self, test_db, admin_token, sample_ngo):
        """Test NGO detail view and updates"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Get NGO details
        response = requests.get(
            f"{API_BASE}/ngos/{sample_ngo['id']}",
            headers=headers
        )
        assert response.status_code == 200
        
        # Update NGO
        response = requests.put(
            f"{API_BASE}/ngos/{sample_ngo['id']}",
            headers=headers,
            json={"description": "Updated description"}
        )
        assert response.status_code == 200
    
    def test_remedy_mapping(self, test_db, admin_token, sample_ngo, sample_remedy):
        """Test remedy mapping to NGO"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/ngos/{sample_ngo['id']}/map-remedy",
            headers=headers,
            json={
                "remedy_id": sample_remedy["id"],
                "reason": "NGO specializes in this type of seva"
            }
        )
        
        assert response.status_code == 200
    
    def test_kyc_status_updates(self, test_db, admin_token, sample_ngo):
        """Test KYC status updates"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/ngos/{sample_ngo['id']}/update-kyc",
            headers=headers,
            json={"kyc_status": "verified"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["kyc_status"] == "verified"


class TestDonorManagementWorkflows:
    """Test donor management workflows - Task 15.3"""
    
    @pytest.fixture
    def admin_token(self, test_db, default_admin):
        """Get admin authentication token"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "Testing123#"
            }
        )
        return response.json()["access_token"]
    
    def test_donor_search_and_filtering(self, test_db, admin_token, sample_donor):
        """Test donor search and filtering"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Test search by name
        response = requests.get(
            f"{API_BASE}/donors",
            headers=headers,
            params={"search": sample_donor["name"][:5]}
        )
        assert response.status_code == 200
        
        # Test filter by dasha source
        response = requests.get(
            f"{API_BASE}/donors",
            headers=headers,
            params={"dasha_source": "calculated"}
        )
        assert response.status_code == 200
    
    def test_donor_detail_view_and_updates(self, test_db, admin_token, sample_donor):
        """Test donor detail view and updates"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Get donor details
        response = requests.get(
            f"{API_BASE}/donors/{sample_donor['id']}",
            headers=headers
        )
        assert response.status_code == 200
        
        # Update donor
        response = requests.put(
            f"{API_BASE}/donors/{sample_donor['id']}",
            headers=headers,
            json={"address": "Updated address"}
        )
        assert response.status_code == 200
    
    def test_donor_pagination(self, test_db, admin_token):
        """Test pagination for donor list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(
            f"{API_BASE}/donors",
            headers=headers,
            params={"page": 1, "page_size": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data


class TestCausesAndRemediesManagement:
    """Test causes and remedies management - Task 15.4"""
    
    @pytest.fixture
    def admin_token(self, test_db, default_admin):
        """Get admin authentication token"""
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "username": "Sevapath",
                "password": "Testing123#"
            }
        )
        return response.json()["access_token"]
    
    def test_cause_creation_with_duplicate_code(self, test_db, admin_token, sample_cause):
        """Test cause creation with duplicate code returns error"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/causes",
            headers=headers,
            json={
                "cause_code": sample_cause["cause_code"],
                "display_name": "Duplicate Cause",
                "description": "This should fail"
            }
        )
        
        assert response.status_code == 400
    
    def test_remedy_creation_with_invalid_planet(self, test_db, admin_token):
        """Test remedy creation with invalid planet returns error"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/remedies",
            headers=headers,
            json={
                "planet": "InvalidPlanet",
                "item": "Test Item",
                "quantity": 1,
                "unit": "piece",
                "recipient_type": "ngo",
                "base_price_inr": 100,
                "priority": 50
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_remedy_creation_with_invalid_price(self, test_db, admin_token):
        """Test remedy creation with price <= 0 returns error"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{API_BASE}/remedies",
            headers=headers,
            json={
                "planet": "Sun",
                "item": "Test Item",
                "quantity": 1,
                "unit": "piece",
                "recipient_type": "ngo",
                "base_price_inr": 0,
                "priority": 50
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_causes_crud_operations(self, test_db, admin_token):
        """Test CRUD operations for causes"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create
        create_response = requests.post(
            f"{API_BASE}/causes",
            headers=headers,
            json={
                "cause_code": "TEST_CAUSE",
                "display_name": "Test Cause",
                "description": "Test description",
                "display_order": 99
            }
        )
        assert create_response.status_code == 201
        cause_id = create_response.json()["id"]
        
        # Read
        read_response = requests.get(
            f"{API_BASE}/causes/{cause_id}",
            headers=headers
        )
        assert read_response.status_code == 200
        
        # Update
        update_response = requests.put(
            f"{API_BASE}/causes/{cause_id}",
            headers=headers,
            json={"display_name": "Updated Test Cause"}
        )
        assert update_response.status_code == 200
        
        # Delete
        delete_response = requests.delete(
            f"{API_BASE}/causes/{cause_id}",
            headers=headers
        )
        assert delete_response.status_code == 200
    
    def test_remedies_crud_operations(self, test_db, admin_token):
        """Test CRUD operations for remedies"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create
        create_response = requests.post(
            f"{API_BASE}/remedies",
            headers=headers,
            json={
                "planet": "Sun",
                "item": "Test Remedy",
                "quantity": 1,
                "unit": "piece",
                "recipient_type": "ngo",
                "base_price_inr": 100,
                "priority": 50
            }
        )
        assert create_response.status_code == 201
        remedy_id = create_response.json()["id"]
        
        # Read
        read_response = requests.get(
            f"{API_BASE}/remedies/{remedy_id}",
            headers=headers
        )
        assert read_response.status_code == 200
        
        # Update
        update_response = requests.put(
            f"{API_BASE}/remedies/{remedy_id}",
            headers=headers,
            json={"base_price_inr": 150}
        )
        assert update_response.status_code == 200
        
        # Delete
        delete_response = requests.delete(
            f"{API_BASE}/remedies/{remedy_id}",
            headers=headers
        )
        assert delete_response.status_code == 200


class TestUIUXAndNavigation:
    """Test UI/UX and navigation - Task 15.5"""
    
    def test_all_html_pages_exist(self):
        """Test that all required HTML pages exist"""
        import os
        
        required_pages = [
            "index.html",
            "change-password.html",
            "forgot-password.html",
            "reset-password.html",
            "dashboard.html",
            "ngos.html",
            "ngo-detail.html",
            "donors.html",
            "donor-detail.html",
            "causes.html",
            "remedies.html",
            "planets.html",
            "audit-logs.html"
        ]
        
        for page in required_pages:
            path = os.path.join("admin-portal-html", page)
            assert os.path.exists(path), f"Missing page: {page}"
    
    def test_all_js_modules_exist(self):
        """Test that all required JavaScript modules exist"""
        import os
        
        required_modules = [
            "auth.js",
            "api.js",
            "dashboard.js",
            "ngos.js",
            "ngo-detail.js",
            "donors.js",
            "donor-detail.js",
            "causes.js",
            "remedies.js",
            "planets.js",
            "audit-logs.js",
            "change-password.js",
            "forgot-password.js",
            "reset-password.js"
        ]
        
        for module in required_modules:
            path = os.path.join("admin-portal-html", "js", module)
            assert os.path.exists(path), f"Missing module: {module}"
    
    def test_styles_css_exists(self):
        """Test that styles.css exists"""
        import os
        
        path = os.path.join("admin-portal-html", "styles.css")
        assert os.path.exists(path), "Missing styles.css"
    
    def test_readme_exists(self):
        """Test that README.md exists"""
        import os
        
        path = os.path.join("admin-portal-html", "README.md")
        assert os.path.exists(path), "Missing README.md"
