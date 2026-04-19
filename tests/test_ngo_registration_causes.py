"""Test NGO registration with cause dropdown validation"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database import get_db
from src.models.ngo_cause import NGOCause
import uuid


@pytest.fixture
def test_client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def setup_causes(test_client):
    """Setup test causes in database"""
    db = next(get_db())
    
    # Create test causes
    causes = [
        NGOCause(
            id=str(uuid.uuid4()),
            cause_code="women_skill",
            display_name="Women Skill Development",
            description="Training for women",
            is_active=True,
            display_order=1
        ),
        NGOCause(
            id=str(uuid.uuid4()),
            cause_code="children_education",
            display_name="Children Education",
            description="Education for children",
            is_active=True,
            display_order=2
        ),
        NGOCause(
            id=str(uuid.uuid4()),
            cause_code="elderly_care",
            display_name="Elderly Care",
            description="Care for elderly",
            is_active=True,
            display_order=3
        ),
        NGOCause(
            id=str(uuid.uuid4()),
            cause_code="food_security",
            display_name="Food Security",
            description="Food for needy",
            is_active=True,
            display_order=4
        ),
    ]
    
    for cause in causes:
        db.add(cause)
    db.commit()
    
    yield causes
    
    # Cleanup
    for cause in causes:
        db.delete(cause)
    db.commit()
    db.close()


class TestNGORegistrationCauses:
    """Test NGO registration with cause validation"""
    
    def test_get_causes_for_dropdown(self, test_client, setup_causes):
        """Test fetching causes for dropdown"""
        response = test_client.get("/api/causes")
        
        assert response.status_code == 200
        causes = response.json()
        assert len(causes) == 4
        assert causes[0]["cause_code"] == "women_skill"
        assert causes[0]["display_name"] == "Women Skill Development"
    
    def test_ngo_registration_with_valid_causes(self, test_client, setup_causes):
        """Test NGO registration with 1-3 causes (valid)"""
        ngo_data = {
            "name": "Test NGO",
            "registration_number": "REG123",
            "pan": "ABCDE1234F",
            "email": "test@ngo.com",
            "phone_number": "+919876543210",
            "password": "SecurePass123!",
            "address": "123 Test St",
            "city": "Mumbai",
            "state": "Maharashtra",
            "causes": ["women_skill", "children_education"],  # 2 causes - valid
            "bank_account": {
                "account_number": "1234567890",
                "ifsc_code": "SBIN0001234",
                "account_holder_name": "Test NGO",
                "bank_name": "State Bank",
                "branch_name": "Mumbai Branch"
            }
        }
        
        response = test_client.post("/ngo/register", json=ngo_data)
        
        # Should succeed (status 200 or 201)
        assert response.status_code in [200, 201]
        data = response.json()
        assert "id" in data or "message" in data
    
    def test_ngo_registration_with_no_causes(self, test_client, setup_causes):
        """Test NGO registration with 0 causes (invalid - min 1)"""
        ngo_data = {
            "name": "Test NGO",
            "registration_number": "REG124",
            "pan": "ABCDE1234G",
            "email": "test2@ngo.com",
            "phone_number": "+919876543211",
            "password": "SecurePass123!",
            "address": "123 Test St",
            "city": "Mumbai",
            "state": "Maharashtra",
            "causes": [],  # 0 causes - invalid
            "bank_account": {
                "account_number": "1234567891",
                "ifsc_code": "SBIN0001234",
                "account_holder_name": "Test NGO",
                "bank_name": "State Bank",
                "branch_name": "Mumbai Branch"
            }
        }
        
        response = test_client.post("/ngo/register", json=ngo_data)
        
        # Should fail with validation error
        assert response.status_code == 422
    
    def test_ngo_registration_with_too_many_causes(self, test_client, setup_causes):
        """Test NGO registration with 4 causes (invalid - max 3)"""
        ngo_data = {
            "name": "Test NGO",
            "registration_number": "REG125",
            "pan": "ABCDE1234H",
            "email": "test3@ngo.com",
            "phone_number": "+919876543212",
            "password": "SecurePass123!",
            "address": "123 Test St",
            "city": "Mumbai",
            "state": "Maharashtra",
            "causes": ["women_skill", "children_education", "elderly_care", "food_security"],  # 4 causes - invalid
            "bank_account": {
                "account_number": "1234567892",
                "ifsc_code": "SBIN0001234",
                "account_holder_name": "Test NGO",
                "bank_name": "State Bank",
                "branch_name": "Mumbai Branch"
            }
        }
        
        response = test_client.post("/ngo/register", json=ngo_data)
        
        # Should fail with validation error
        assert response.status_code == 422
    
    def test_ngo_registration_with_exactly_three_causes(self, test_client, setup_causes):
        """Test NGO registration with exactly 3 causes (valid - max boundary)"""
        ngo_data = {
            "name": "Test NGO",
            "registration_number": "REG126",
            "pan": "ABCDE1234I",
            "email": "test4@ngo.com",
            "phone_number": "+919876543213",
            "password": "SecurePass123!",
            "address": "123 Test St",
            "city": "Mumbai",
            "state": "Maharashtra",
            "causes": ["women_skill", "children_education", "elderly_care"],  # 3 causes - valid
            "bank_account": {
                "account_number": "1234567893",
                "ifsc_code": "SBIN0001234",
                "account_holder_name": "Test NGO",
                "bank_name": "State Bank",
                "branch_name": "Mumbai Branch"
            }
        }
        
        response = test_client.post("/ngo/register", json=ngo_data)
        
        # Should succeed
        assert response.status_code in [200, 201]
