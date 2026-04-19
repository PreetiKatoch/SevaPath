"""Tests for NGO Remedy Mapping API"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.ngo import NGO, NGOStatus
from src.models.remedy import Remedy
from src.models.ngo_remedy_mapping import NGORemedyMapping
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
    existing_admin = db_session.query(AdminUser).filter(
        AdminUser.username == "test_admin_mapping"
    ).first()
    
    if existing_admin:
        return existing_admin
    
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin_mapping",
        password_hash=hash_password("test_password"),
        email="test_mapping@admin.com",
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


@pytest.fixture
def sample_ngo(db_session):
    """Create a sample approved NGO"""
    test_id = str(uuid.uuid4())[:8]
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTMAP_{test_id}",
        pan=f"TESTMAP{test_id[:4]}",
        name="Test Mapping NGO",
        description="NGO for mapping tests",
        city="Mumbai",
        state="Maharashtra",
        phone_number=f"98765{test_id[:5]}",
        email=f"mapping_{test_id}@test.org",
        causes=["Women_skill"],
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234"},
        status=NGOStatus.APPROVED,
        kyc_status="verified",
        is_active=True
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    
    yield ngo
    
    try:
        db_session.delete(ngo)
        db_session.commit()
    except:
        db_session.rollback()


@pytest.fixture
def pending_ngo(db_session):
    """Create a sample pending NGO"""
    test_id = str(uuid.uuid4())[:8]
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTPEND_{test_id}",
        pan=f"TESTPEND{test_id[:3]}",
        name="Test Pending NGO",
        description="Pending NGO for mapping tests",
        city="Delhi",
        state="Delhi",
        phone_number=f"98766{test_id[:5]}",
        email=f"pending_{test_id}@test.org",
        causes=["Children_education"],
        bank_account={"account_number": "987654321", "ifsc": "HDFC0001234"},
        status=NGOStatus.PENDING,
        kyc_status="pending",
        is_active=True
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    
    yield ngo
    
    try:
        db_session.delete(ngo)
        db_session.commit()
    except:
        db_session.rollback()


@pytest.fixture
def active_remedy(db_session, admin_user):
    """Create a sample active remedy"""
    remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Venus",
        item="White Cloth",
        quantity="2",
        unit="meters",
        recipient_type="women",
        base_price_inr=300.00,
        priority=1,
        is_active=True,
        created_by=admin_user.id
    )
    db_session.add(remedy)
    db_session.commit()
    db_session.refresh(remedy)
    
    yield remedy
    
    try:
        db_session.delete(remedy)
        db_session.commit()
    except:
        db_session.rollback()


@pytest.fixture
def inactive_remedy(db_session, admin_user):
    """Create a sample inactive remedy"""
    remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Saturn",
        item="Black Sesame",
        quantity="500",
        unit="grams",
        recipient_type="poor",
        base_price_inr=100.00,
        priority=1,
        is_active=False,
        created_by=admin_user.id
    )
    db_session.add(remedy)
    db_session.commit()
    db_session.refresh(remedy)
    
    yield remedy
    
    try:
        db_session.delete(remedy)
        db_session.commit()
    except:
        db_session.rollback()


class TestMapNGOToRemedy:
    """Test mapping NGO to remedy"""
    
    def test_map_success(self, auth_headers, sample_ngo, active_remedy, db_session):
        """Test successfully mapping an approved NGO to an active remedy"""
        from src.models.admin_audit_log import AdminAuditLog
        
        mapping_reason = "This NGO specializes in women empowerment programs"
        
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": mapping_reason
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ngo_id"] == sample_ngo.id
        assert data["remedy_id"] == active_remedy.id
        assert data["status"] == "approved"
        assert data["mapping_reason"] == mapping_reason
        assert data["is_active"] is True
        assert "id" in data
        
        # Verify in database
        db_session.expire_all()
        mapping = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.ngo_id == sample_ngo.id,
            NGORemedyMapping.remedy_id == active_remedy.id
        ).first()
        assert mapping is not None
        assert mapping.is_active is True
        
        # Verify audit log
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.action == "map",
            AdminAuditLog.entity_id == mapping.id
        ).first()
        assert audit_log is not None
        
        # Cleanup
        db_session.delete(mapping)
        db_session.commit()
    
    def test_map_duplicate_fails(self, auth_headers, sample_ngo, active_remedy, db_session):
        """Test that creating duplicate mapping fails"""
        # Create first mapping
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="First mapping for duplicate test",
            is_active=True
        )
        db_session.add(mapping)
        db_session.commit()
        
        # Try duplicate
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "This should fail due to duplicate"
            }
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"].lower()
        
        # Cleanup
        db_session.delete(mapping)
        db_session.commit()
    
    def test_map_pending_ngo_fails(self, auth_headers, pending_ngo, active_remedy):
        """Test that mapping a pending NGO fails"""
        response = client.post(
            f"/admin/ngos/{pending_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "This should fail because NGO is pending"
            }
        )
        
        assert response.status_code == 400
        assert "must be approved" in response.json()["detail"].lower()
    
    def test_map_inactive_remedy_fails(self, auth_headers, sample_ngo, inactive_remedy):
        """Test that mapping to inactive remedy fails"""
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": inactive_remedy.id,
                "mapping_reason": "This should fail because remedy is inactive"
            }
        )
        
        assert response.status_code == 400
        assert "must be active" in response.json()["detail"].lower()
    
    def test_map_short_reason_fails(self, auth_headers, sample_ngo, active_remedy):
        """Test that mapping with reason < 10 chars fails"""
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "Short"
            }
        )
        
        assert response.status_code == 422
    
    def test_map_nonexistent_ngo_fails(self, auth_headers, active_remedy):
        """Test that mapping non-existent NGO fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.post(
            f"/admin/ngos/{fake_id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "This should fail - NGO does not exist"
            }
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_map_nonexistent_remedy_fails(self, auth_headers, sample_ngo):
        """Test that mapping to non-existent remedy fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": fake_id,
                "mapping_reason": "This should fail - remedy does not exist"
            }
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_map_unauthorized(self, sample_ngo, active_remedy):
        """Test that mapping without auth fails"""
        response = client.post(
            f"/admin/ngos/{sample_ngo.id}/map-remedy",
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "Unauthorized attempt"
            }
        )
        
        assert response.status_code == 403


class TestGetNGOMappings:
    """Test getting NGO mappings"""
    
    def test_get_mappings(self, auth_headers, sample_ngo, active_remedy, db_session, admin_user):
        """Test getting all mappings for an NGO"""
        # Create remedy 2
        remedy2 = Remedy(
            id=str(uuid.uuid4()),
            planet="Jupiter",
            item="Channa Dal",
            quantity="1.5",
            unit="kg",
            recipient_type="children",
            base_price_inr=150.00,
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy2)
        db_session.commit()
        
        # Create two mappings
        mapping1 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="First mapping for get test",
            is_active=True
        )
        mapping2 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=remedy2.id,
            status="approved",
            mapping_reason="Second mapping for get test",
            is_active=True
        )
        db_session.add_all([mapping1, mapping2])
        db_session.commit()
        
        response = client.get(
            f"/admin/ngos/{sample_ngo.id}/mappings",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "mappings" in data
        assert "total" in data
        assert data["total"] >= 2
        
        mapping_ids = [m["id"] for m in data["mappings"]]
        assert mapping1.id in mapping_ids
        assert mapping2.id in mapping_ids
        
        # Cleanup
        db_session.delete(mapping1)
        db_session.delete(mapping2)
        db_session.delete(remedy2)
        db_session.commit()
    
    def test_get_mappings_include_inactive(self, auth_headers, sample_ngo, active_remedy, db_session, admin_user):
        """Test getting mappings including inactive ones"""
        # Create remedy 2
        remedy2 = Remedy(
            id=str(uuid.uuid4()),
            planet="Mars",
            item="Red Lentils",
            quantity="1",
            unit="kg",
            recipient_type="poor",
            base_price_inr=120.00,
            priority=1,
            is_active=True,
            created_by=admin_user.id
        )
        db_session.add(remedy2)
        db_session.commit()
        
        # Create active and inactive mapping
        mapping1 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="Active mapping",
            is_active=True
        )
        mapping2 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=remedy2.id,
            status="approved",
            mapping_reason="Inactive mapping",
            is_active=False
        )
        db_session.add_all([mapping1, mapping2])
        db_session.commit()
        
        # Get only active
        response_active = client.get(
            f"/admin/ngos/{sample_ngo.id}/mappings",
            headers=auth_headers
        )
        
        assert response_active.status_code == 200
        active_data = response_active.json()
        active_ids = [m["id"] for m in active_data["mappings"]]
        assert mapping1.id in active_ids
        assert mapping2.id not in active_ids
        
        # Get all including inactive
        response_all = client.get(
            f"/admin/ngos/{sample_ngo.id}/mappings?include_inactive=true",
            headers=auth_headers
        )
        
        assert response_all.status_code == 200
        all_data = response_all.json()
        all_ids = [m["id"] for m in all_data["mappings"]]
        assert mapping1.id in all_ids
        assert mapping2.id in all_ids
        
        # Cleanup
        db_session.delete(mapping1)
        db_session.delete(mapping2)
        db_session.delete(remedy2)
        db_session.commit()
    
    def test_get_mappings_unauthorized(self, sample_ngo):
        """Test that getting mappings without auth fails"""
        response = client.get(f"/admin/ngos/{sample_ngo.id}/mappings")
        assert response.status_code == 403


class TestUnmapNGOFromRemedy:
    """Test unmapping NGO from remedy"""
    
    def test_unmap_success(self, auth_headers, sample_ngo, active_remedy, db_session):
        """Test successfully unmapping"""
        from src.models.admin_audit_log import AdminAuditLog
        
        # Create mapping
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="Mapping to be unmapped",
            is_active=True
        )
        db_session.add(mapping)
        db_session.commit()
        db_session.refresh(mapping)
        mapping_id = mapping.id
        
        unmap_reason = "NGO no longer provides this service"
        
        # Use request method with json parameter
        response = client.request(
            "DELETE",
            f"/admin/ngos/{sample_ngo.id}/mappings/{mapping_id}",
            headers=auth_headers,
            json={"reason": unmap_reason}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        # Verify soft delete
        db_session.expire_all()
        mapping = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.id == mapping_id
        ).first()
        assert mapping is not None
        assert mapping.is_active is False
        
        # Verify audit log
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.entity_id == mapping_id,
            AdminAuditLog.action == "unmap"
        ).first()
        assert audit_log is not None
        assert audit_log.reason == unmap_reason
        
        # Cleanup
        db_session.delete(mapping)
        db_session.commit()
    
    def test_unmap_short_reason_fails(self, auth_headers, sample_ngo, active_remedy, db_session):
        """Test that unmapping with short reason fails"""
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=sample_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="Test mapping",
            is_active=True
        )
        db_session.add(mapping)
        db_session.commit()
        
        response = client.request(
            "DELETE",
            f"/admin/ngos/{sample_ngo.id}/mappings/{mapping.id}",
            headers=auth_headers,
            json={"reason": "Short"}
        )
        
        assert response.status_code == 422
        
        # Cleanup
        db_session.delete(mapping)
        db_session.commit()
    
    def test_unmap_nonexistent_fails(self, auth_headers, sample_ngo):
        """Test that unmapping non-existent mapping fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.request(
            "DELETE",
            f"/admin/ngos/{sample_ngo.id}/mappings/{fake_id}",
            headers=auth_headers,
            json={"reason": "This should fail - mapping does not exist"}
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_unmap_unauthorized(self, sample_ngo):
        """Test that unmapping without auth fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.request(
            "DELETE",
            f"/admin/ngos/{sample_ngo.id}/mappings/{fake_id}",
            json={"reason": "Unauthorized attempt"}
        )
        
        assert response.status_code == 403
