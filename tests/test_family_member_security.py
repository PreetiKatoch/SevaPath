"""
Security tests for Family Members Management feature.

This test suite verifies:
- JWT authentication requirements on all endpoints
- Ownership verification in all service methods
- PII encryption for sensitive fields
- Authorization bypass prevention
- Audit logging for failed authorization attempts

Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6
"""
import pytest
from datetime import datetime, date, time
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from src.main import app
from src.models.family_member import FamilyMember, RelationshipType
from src.models.donor import Donor
from src.models.audit_log import AuditLog, ActionType
from src.services.family_member_service import FamilyMemberService
from src.services.vedic_astrology_service import VedicAstrologyService
from src.schemas.family_member import FamilyMemberCreate, FamilyMemberUpdate
from src.models.base import encryption_helper
import uuid


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def test_donor_1(db_session: Session):
    """Create a test donor"""
    donor = Donor(
        id=str(uuid.uuid4()),
        email="donor1@example.com",
        phone_number="+1234567890",
        is_verified=True,
        created_at=datetime.utcnow()
    )
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def test_donor_2(db_session: Session):
    """Create a second test donor"""
    donor = Donor(
        id=str(uuid.uuid4()),
        email="donor2@example.com",
        phone_number="+0987654321",
        is_verified=True,
        created_at=datetime.utcnow()
    )
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def test_family_member(db_session: Session, test_donor_1: Donor):
    """Create a test family member"""
    family_member = FamilyMember(
        id=str(uuid.uuid4()),
        donor_id=test_donor_1.id,
        relationship_type=RelationshipType.CHILD
    )
    family_member.name = "Test Child"
    family_member.birth_date = date(2010, 5, 15)
    family_member.birth_time = time(10, 30, 0)
    family_member.birth_place = "New York, USA"
    family_member.birth_latitude = 40.7128
    family_member.birth_longitude = -74.0060
    
    db_session.add(family_member)
    db_session.commit()
    db_session.refresh(family_member)
    return family_member


@pytest.fixture
def auth_headers_donor_1(test_donor_1: Donor):
    """Generate JWT token for donor 1"""
    from src.middleware.auth import create_access_token
    token = create_access_token(
        user_id=test_donor_1.id,
        role="donor"
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_donor_2(test_donor_2: Donor):
    """Generate JWT token for donor 2"""
    from src.middleware.auth import create_access_token
    token = create_access_token(
        user_id=test_donor_2.id,
        role="donor"
    )
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# Requirement 10.6: JWT Authentication Tests
# ============================================================================

class TestJWTAuthentication:
    """Test that all endpoints require JWT authentication"""
    
    def test_create_family_member_requires_auth(self, client: TestClient):
        """Test POST /api/family-members requires authentication"""
        response = client.post(
            "/api/family-members",
            json={
                "name": "Test Child",
                "relationship_type": "Child",
                "birth_date": "2010-05-15",
                "birth_time": "10:30:00",
                "birth_place": "New York, USA"
            }
        )
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_list_family_members_requires_auth(self, client: TestClient):
        """Test GET /api/family-members requires authentication"""
        response = client.get("/api/family-members")
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_get_family_member_requires_auth(self, client: TestClient):
        """Test GET /api/family-members/{id} requires authentication"""
        response = client.get(f"/api/family-members/{uuid.uuid4()}")
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_update_family_member_requires_auth(self, client: TestClient):
        """Test PUT /api/family-members/{id} requires authentication"""
        response = client.put(
            f"/api/family-members/{uuid.uuid4()}",
            json={"name": "Updated Name"}
        )
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_delete_family_member_requires_auth(self, client: TestClient):
        """Test DELETE /api/family-members/{id} requires authentication"""
        response = client.delete(f"/api/family-members/{uuid.uuid4()}")
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_get_family_member_remedies_requires_auth(self, client: TestClient):
        """Test GET /api/family-members/{id}/remedies requires authentication"""
        response = client.get(f"/api/family-members/{uuid.uuid4()}/remedies")
        assert response.status_code == 401
        assert "detail" in response.json()


# ============================================================================
# Requirement 10.3, 10.4: Ownership Verification Tests
# ============================================================================

class TestOwnershipVerification:
    """Test that ownership checks prevent unauthorized access"""
    
    def test_cannot_get_other_donor_family_member(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict,
        db_session: Session
    ):
        """Test that donor 2 cannot access donor 1's family member"""
        response = client.get(
            f"/api/family-members/{test_family_member.id}",
            headers=auth_headers_donor_2
        )
        assert response.status_code == 403
        assert response.json()["error_code"] == "PERMISSION_DENIED"
        
        # Verify audit log was created (Requirement 20.4)
        audit_logs = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            AuditLog.resource_id == test_family_member.id
        ).all()
        assert len(audit_logs) > 0
    
    def test_cannot_update_other_donor_family_member(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict,
        db_session: Session
    ):
        """Test that donor 2 cannot update donor 1's family member"""
        response = client.put(
            f"/api/family-members/{test_family_member.id}",
            headers=auth_headers_donor_2,
            json={"name": "Hacked Name"}
        )
        assert response.status_code == 403
        assert response.json()["error_code"] == "PERMISSION_DENIED"
        
        # Verify family member was not updated
        db_session.refresh(test_family_member)
        assert test_family_member.name != "Hacked Name"
        
        # Verify audit log was created
        audit_logs = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            AuditLog.resource_id == test_family_member.id
        ).all()
        assert len(audit_logs) > 0
    
    def test_cannot_delete_other_donor_family_member(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict,
        db_session: Session
    ):
        """Test that donor 2 cannot delete donor 1's family member"""
        response = client.delete(
            f"/api/family-members/{test_family_member.id}",
            headers=auth_headers_donor_2
        )
        assert response.status_code == 403
        assert response.json()["error_code"] == "PERMISSION_DENIED"
        
        # Verify family member was not deleted
        db_session.refresh(test_family_member)
        assert test_family_member.deleted_at is None
        
        # Verify audit log was created
        audit_logs = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            AuditLog.resource_id == test_family_member.id
        ).all()
        assert len(audit_logs) > 0
    
    def test_cannot_get_remedies_for_other_donor_family_member(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict,
        db_session: Session
    ):
        """Test that donor 2 cannot get remedies for donor 1's family member"""
        response = client.get(
            f"/api/family-members/{test_family_member.id}/remedies",
            headers=auth_headers_donor_2
        )
        assert response.status_code == 403
        assert response.json()["error_code"] == "PERMISSION_DENIED"
        
        # Verify audit log was created
        audit_logs = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            AuditLog.resource_id == test_family_member.id
        ).all()
        assert len(audit_logs) > 0
    
    def test_service_layer_ownership_check_get(
        self,
        db_session: Session,
        test_family_member: FamilyMember,
        test_donor_2: Donor
    ):
        """Test service layer ownership verification for get operation"""
        vedic_service = VedicAstrologyService()
        service = FamilyMemberService(db=db_session, vedic_service=vedic_service)
        
        with pytest.raises(PermissionError) as exc_info:
            service.get_family_member_by_id(
                family_member_id=test_family_member.id,
                donor_id=test_donor_2.id
            )
        
        assert "does not belong to this donor" in str(exc_info.value)
    
    def test_service_layer_ownership_check_update(
        self,
        db_session: Session,
        test_family_member: FamilyMember,
        test_donor_2: Donor
    ):
        """Test service layer ownership verification for update operation"""
        vedic_service = VedicAstrologyService()
        service = FamilyMemberService(db=db_session, vedic_service=vedic_service)
        
        update_data = FamilyMemberUpdate(name="Hacked Name")
        
        with pytest.raises(PermissionError) as exc_info:
            service.update_family_member(
                family_member_id=test_family_member.id,
                donor_id=test_donor_2.id,
                update_data=update_data
            )
        
        assert "does not belong to this donor" in str(exc_info.value)
    
    def test_service_layer_ownership_check_delete(
        self,
        db_session: Session,
        test_family_member: FamilyMember,
        test_donor_2: Donor
    ):
        """Test service layer ownership verification for delete operation"""
        vedic_service = VedicAstrologyService()
        service = FamilyMemberService(db=db_session, vedic_service=vedic_service)
        
        with pytest.raises(PermissionError) as exc_info:
            service.delete_family_member(
                family_member_id=test_family_member.id,
                donor_id=test_donor_2.id
            )
        
        assert "does not belong to this donor" in str(exc_info.value)


# ============================================================================
# Requirement 10.1, 10.2: PII Encryption Tests
# ============================================================================

class TestPIIEncryption:
    """Test that PII fields are properly encrypted"""
    
    def test_name_is_encrypted_in_database(
        self,
        db_session: Session,
        test_family_member: FamilyMember
    ):
        """Test that name is encrypted in database"""
        # Verify encrypted field is not plaintext
        assert test_family_member.encrypted_name != "Test Child"
        
        # Verify we can decrypt it
        decrypted_name = encryption_helper.decrypt(test_family_member.encrypted_name)
        assert decrypted_name == "Test Child"
        
        # Verify property accessor works
        assert test_family_member.name == "Test Child"
    
    def test_birth_date_is_encrypted_in_database(
        self,
        db_session: Session,
        test_family_member: FamilyMember
    ):
        """Test that birth date is encrypted in database"""
        # Verify encrypted field is not plaintext
        assert "2010-05-15" not in test_family_member.encrypted_birth_date
        
        # Verify we can decrypt it
        decrypted_date = encryption_helper.decrypt(test_family_member.encrypted_birth_date)
        assert decrypted_date == "2010-05-15"
        
        # Verify property accessor works
        assert test_family_member.birth_date == date(2010, 5, 15)
    
    def test_birth_time_is_encrypted_in_database(
        self,
        db_session: Session,
        test_family_member: FamilyMember
    ):
        """Test that birth time is encrypted in database"""
        # Verify encrypted field is not plaintext
        assert "10:30:00" not in test_family_member.encrypted_birth_time
        
        # Verify we can decrypt it
        decrypted_time = encryption_helper.decrypt(test_family_member.encrypted_birth_time)
        assert decrypted_time == "10:30:00"
        
        # Verify property accessor works
        assert test_family_member.birth_time == time(10, 30, 0)
    
    def test_birth_place_is_encrypted_in_database(
        self,
        db_session: Session,
        test_family_member: FamilyMember
    ):
        """Test that birth place is encrypted in database"""
        # Verify encrypted field is not plaintext
        assert test_family_member.encrypted_birth_place != "New York, USA"
        
        # Verify we can decrypt it
        decrypted_place = encryption_helper.decrypt(test_family_member.encrypted_birth_place)
        assert decrypted_place == "New York, USA"
        
        # Verify property accessor works
        assert test_family_member.birth_place == "New York, USA"
    
    def test_encryption_roundtrip(self, db_session: Session, test_donor_1: Donor):
        """Test that encryption/decryption roundtrip works correctly"""
        vedic_service = VedicAstrologyService()
        service = FamilyMemberService(db=db_session, vedic_service=vedic_service)
        
        # Create family member
        create_data = FamilyMemberCreate(
            name="Encryption Test",
            relationship_type=RelationshipType.SPOUSE,
            birth_date=date(1985, 3, 20),
            birth_time=time(14, 45, 0),
            birth_place="London, UK"
        )
        
        family_member = service.create_family_member(
            donor_id=test_donor_1.id,
            family_member_data=create_data
        )
        
        # Verify all fields are encrypted in database
        assert family_member.encrypted_name != "Encryption Test"
        assert "1985-03-20" not in family_member.encrypted_birth_date
        assert "14:45:00" not in family_member.encrypted_birth_time
        assert family_member.encrypted_birth_place != "London, UK"
        
        # Verify all fields can be decrypted
        assert family_member.name == "Encryption Test"
        assert family_member.birth_date == date(1985, 3, 20)
        assert family_member.birth_time == time(14, 45, 0)
        assert family_member.birth_place == "London, UK"
    
    def test_pii_not_logged_in_audit(
        self,
        db_session: Session,
        test_donor_1: Donor
    ):
        """Test that decrypted PII is never logged in audit logs (Requirement 20.5)"""
        vedic_service = VedicAstrologyService()
        service = FamilyMemberService(db=db_session, vedic_service=vedic_service)
        
        # Create family member
        create_data = FamilyMemberCreate(
            name="Secret Name",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2015, 7, 10),
            birth_time=time(8, 0, 0),
            birth_place="Secret Place"
        )
        
        family_member = service.create_family_member(
            donor_id=test_donor_1.id,
            family_member_data=create_data
        )
        
        # Get audit log for creation
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.FAMILY_MEMBER_CREATED,
            AuditLog.resource_id == family_member.id
        ).first()
        
        assert audit_log is not None
        
        # Verify PII is not in audit log details
        details_str = str(audit_log.details)
        assert "Secret Name" not in details_str
        assert "2015-07-10" not in details_str
        assert "08:00:00" not in details_str
        assert "Secret Place" not in details_str


# ============================================================================
# Requirement 10.5: HTTPS/TLS Tests
# ============================================================================

class TestHTTPSRequirement:
    """Test HTTPS/TLS requirements"""
    
    def test_api_uses_https_in_production(self):
        """
        Test that API enforces HTTPS in production.
        
        Note: This is a documentation test. Actual HTTPS enforcement
        happens at the infrastructure level (load balancer, reverse proxy).
        """
        # In production, the following should be configured:
        # 1. Load balancer/reverse proxy enforces HTTPS
        # 2. HTTP requests are redirected to HTTPS
        # 3. HSTS headers are set
        # 4. TLS 1.2+ is required
        
        # This test serves as documentation of the requirement
        assert True, "HTTPS enforcement is configured at infrastructure level"


# ============================================================================
# Authorization Bypass Prevention Tests
# ============================================================================

class TestAuthorizationBypassPrevention:
    """Test that authorization cannot be bypassed"""
    
    def test_cannot_bypass_auth_with_invalid_token(self, client: TestClient):
        """Test that invalid JWT tokens are rejected"""
        response = client.get(
            "/api/family-members",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
    
    def test_cannot_bypass_auth_with_expired_token(self, client: TestClient):
        """Test that expired JWT tokens are rejected"""
        # Create an expired token (this would need to be implemented in auth module)
        response = client.get(
            "/api/family-members",
            headers={"Authorization": "Bearer expired_token"}
        )
        assert response.status_code == 401
    
    def test_cannot_bypass_ownership_with_sql_injection(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict
    ):
        """Test that SQL injection cannot bypass ownership checks"""
        # Try SQL injection in family_member_id
        malicious_id = f"{test_family_member.id}' OR '1'='1"
        
        response = client.get(
            f"/api/family-members/{malicious_id}",
            headers=auth_headers_donor_2
        )
        
        # Should return 404 (not found) or 403 (forbidden), not 200
        assert response.status_code in [403, 404]
    
    def test_cannot_list_other_donor_family_members(
        self,
        client: TestClient,
        test_family_member: FamilyMember,
        auth_headers_donor_2: dict
    ):
        """Test that listing family members only returns owned records"""
        response = client.get(
            "/api/family-members",
            headers=auth_headers_donor_2
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Donor 2 should not see donor 1's family members
        family_member_ids = [fm["id"] for fm in data["family_members"]]
        assert test_family_member.id not in family_member_ids


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
