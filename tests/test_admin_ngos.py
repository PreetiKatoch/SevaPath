"""Tests for Admin NGOs API"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.ngo import NGO, NGOStatus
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
        AdminUser.username == "test_admin_ngos"
    ).first()
    
    if existing_admin:
        return existing_admin
    
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin_ngos",
        password_hash=hash_password("test_password"),
        email="test_ngos@admin.com",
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
def sample_ngos(db_session):
    """Create sample NGOs for testing"""
    ngos = []
    
    # Generate unique identifiers for this test run
    test_id = str(uuid.uuid4())[:8]
    
    # NGO 1: Approved, Women_skill cause
    ngo1 = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTREG001_{test_id}",
        pan=f"TEST1234F{test_id[:2]}",
        name="Women Empowerment Foundation Test",
        description="Supporting women skill development",
        city="Mumbai",
        state="Maharashtra",
        phone_number=f"98765432{test_id[:2]}",
        email=f"test1_{test_id}@wef.org",
        causes=["Women_skill"],
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234"},
        status=NGOStatus.APPROVED,
        kyc_status="verified",
        is_active=True
    )
    
    # NGO 2: Pending, Children_education cause
    ngo2 = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTREG002_{test_id}",
        pan=f"TEST5678K{test_id[:2]}",
        name="Child Education Trust Test",
        description="Education for underprivileged children",
        city="Delhi",
        state="Delhi",
        phone_number=f"98765432{test_id[2:4]}",
        email=f"test2_{test_id}@cet.org",
        causes=["Children_education"],
        bank_account={"account_number": "987654321", "ifsc": "HDFC0001234"},
        status=NGOStatus.PENDING,
        kyc_status="pending",
        is_active=True
    )
    
    # NGO 3: Approved, Multiple causes
    ngo3 = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTREG003_{test_id}",
        pan=f"TEST9012P{test_id[:2]}",
        name="Community Development Society Test",
        description="Multi-cause NGO",
        city="Bangalore",
        state="Karnataka",
        phone_number=f"98765432{test_id[4:6]}",
        email=f"test3_{test_id}@cds.org",
        causes=["Women_skill", "Elderly_care"],
        bank_account={"account_number": "456789123", "ifsc": "ICIC0001234"},
        status=NGOStatus.APPROVED,
        kyc_status="expired",
        is_active=True
    )
    
    ngos.extend([ngo1, ngo2, ngo3])
    db_session.add_all(ngos)
    db_session.commit()
    
    for ngo in ngos:
        db_session.refresh(ngo)
    
    yield ngos
    
    # Cleanup
    for ngo in ngos:
        try:
            db_session.delete(ngo)
        except:
            pass
    try:
        db_session.commit()
    except:
        db_session.rollback()


class TestNGOSearch:
    """Test NGO search and filter operations"""
    
    def test_search_all_ngos(self, auth_headers, sample_ngos):
        """Test listing all NGOs without filters"""
        response = client.get(
            "/admin/ngos",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "ngos" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data
        assert len(data["ngos"]) >= 3
    
    def test_search_by_name(self, auth_headers, sample_ngos):
        """Test searching NGOs by name"""
        response = client.get(
            "/admin/ngos?query=Women",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["ngos"]) >= 1
        assert any("Women" in ngo["name"] for ngo in data["ngos"])
    
    def test_search_by_registration_number(self, auth_headers, sample_ngos):
        """Test searching NGOs by registration number"""
        # Get the first NGO's registration number
        test_reg_number = sample_ngos[0].registration_number
        
        response = client.get(
            f"/admin/ngos?query={test_reg_number}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["ngos"]) >= 1
        assert any(ngo["registration_number"] == test_reg_number for ngo in data["ngos"])
    
    def test_filter_by_status(self, auth_headers, sample_ngos):
        """Test filtering NGOs by status"""
        response = client.get(
            "/admin/ngos?status_filter=approved",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(ngo["status"] == "approved" for ngo in data["ngos"])
    
    def test_filter_by_cause(self, auth_headers, sample_ngos):
        """Test filtering NGOs by cause"""
        response = client.get(
            "/admin/ngos?cause=Women_skill",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["ngos"]) >= 2
        assert all("Women_skill" in ngo["causes"] for ngo in data["ngos"])
    
    def test_filter_by_kyc_status(self, auth_headers, sample_ngos):
        """Test filtering NGOs by KYC status"""
        response = client.get(
            "/admin/ngos?kyc_status=verified",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(ngo["kyc_status"] == "verified" for ngo in data["ngos"])
    
    def test_combined_filters(self, auth_headers, sample_ngos):
        """Test combining multiple filters"""
        response = client.get(
            "/admin/ngos?status_filter=approved&kyc_status=verified",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        for ngo in data["ngos"]:
            assert ngo["status"] == "approved"
            assert ngo["kyc_status"] == "verified"
    
    def test_pagination(self, auth_headers, sample_ngos):
        """Test pagination parameters"""
        response = client.get(
            "/admin/ngos?page=1&page_size=2",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["ngos"]) <= 2
        assert data["total_pages"] >= 1
    
    def test_pagination_max_page_size(self, auth_headers, sample_ngos):
        """Test that page_size is capped at 100"""
        response = client.get(
            "/admin/ngos?page_size=200",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        # Service should cap at 100, and return at most 100 items
        assert data["page_size"] <= 100
        assert len(data["ngos"]) <= 100
    
    def test_case_insensitive_search(self, auth_headers, sample_ngos):
        """Test that search is case-insensitive"""
        response = client.get(
            "/admin/ngos?query=women",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["ngos"]) >= 1
    
    def test_partial_match_search(self, auth_headers, sample_ngos):
        """Test that search supports partial matching"""
        response = client.get(
            "/admin/ngos?query=Emp",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["ngos"]) >= 1
        assert any("Empowerment" in ngo["name"] for ngo in data["ngos"])
    
    def test_unauthorized_access(self):
        """Test accessing NGOs without authentication"""
        response = client.get("/admin/ngos")
        assert response.status_code == 403  # Forbidden without auth
    
    def test_empty_results(self, auth_headers):
        """Test search with no matching results"""
        response = client.get(
            "/admin/ngos?query=NonExistentNGO12345",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert len(data["ngos"]) == 0
        assert data["total_pages"] == 0



class TestNGOCRUD:
    """Test NGO CRUD operations (GET, PUT, DELETE)"""
    
    def test_get_ngo_by_id(self, auth_headers, sample_ngos):
        """Test getting NGO details by ID"""
        ngo_id = sample_ngos[0].id
        
        response = client.get(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == ngo_id
        assert data["name"] == sample_ngos[0].name
        assert data["registration_number"] == sample_ngos[0].registration_number
        assert "causes" in data
        assert "status" in data
    
    def test_get_ngo_not_found(self, auth_headers):
        """Test getting non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.get(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_ngo_name(self, auth_headers, sample_ngos, db_session):
        """Test updating NGO name"""
        ngo_id = sample_ngos[0].id
        new_name = "Updated NGO Name Test"
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"name": new_name}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == new_name
        assert data["id"] == ngo_id
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.name == new_name
    
    def test_update_ngo_multiple_fields(self, auth_headers, sample_ngos, db_session):
        """Test updating multiple NGO fields"""
        ngo_id = sample_ngos[1].id
        updates = {
            "name": "Multi-Field Update Test",
            "description": "Updated description",
            "city": "Pune",
            "state": "Maharashtra",
            "email": "updated@test.org",
            "website": "https://updated.org"
        }
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json=updates
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == updates["name"]
        assert data["description"] == updates["description"]
        assert data["city"] == updates["city"]
        assert data["state"] == updates["state"]
        assert data["email"] == updates["email"]
        assert data["website"] == updates["website"]
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.name == updates["name"]
        assert ngo.city == updates["city"]
    
    def test_update_ngo_causes(self, auth_headers, sample_ngos, db_session):
        """Test updating NGO causes"""
        ngo_id = sample_ngos[0].id
        new_causes = ["Children_education", "Food_security"]
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"causes": new_causes}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert set(data["causes"]) == set(new_causes)
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert set(ngo.causes) == set(new_causes)
    
    def test_update_ngo_empty_request(self, auth_headers, sample_ngos):
        """Test updating NGO with no fields returns 400"""
        ngo_id = sample_ngos[0].id
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={}
        )
        
        assert response.status_code == 400
        assert "no fields" in response.json()["detail"].lower()
    
    def test_update_ngo_not_found(self, auth_headers):
        """Test updating non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.put(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers,
            json={"name": "Test"}
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_delete_ngo(self, auth_headers, sample_ngos, db_session):
        """Test soft deleting an NGO"""
        ngo_id = sample_ngos[2].id
        
        # Verify NGO is active before deletion
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.is_active is True
        
        response = client.delete(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted successfully" in data["message"]
        
        # Verify NGO is soft deleted (is_active = False)
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo is not None  # Still exists in database
        assert ngo.is_active is False  # But marked as inactive
    
    def test_delete_ngo_not_found(self, auth_headers):
        """Test deleting non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.delete(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_creates_audit_log(self, auth_headers, sample_ngos, db_session):
        """Test that updating NGO creates audit log entry"""
        from src.models.admin_audit_log import AdminAuditLog
        
        ngo_id = sample_ngos[0].id
        
        # Count audit logs before update
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).count()
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"name": "Audit Test Update"}
        )
        
        assert response.status_code == 200
        
        # Verify audit log was created
        db_session.expire_all()
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains old and new values
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value is not None
        assert audit_log.new_value is not None
        assert audit_log.new_value["name"] == "Audit Test Update"
    
    def test_delete_creates_audit_log(self, auth_headers, sample_ngos, db_session):
        """Test that deleting NGO creates audit log entry"""
        from src.models.admin_audit_log import AdminAuditLog
        
        # Create a new NGO for this test to avoid conflicts
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTDEL_{test_id}",
            pan=f"TESTDEL{test_id[:4]}",
            name="Delete Audit Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"99999{test_id[:5]}",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.APPROVED,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Count audit logs before delete
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).count()
        
        response = client.delete(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        
        # Verify audit log was created
        db_session.expire_all()
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains old and new values
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value is not None
        assert audit_log.new_value is not None
        assert audit_log.old_value["is_active"] is True
        assert audit_log.new_value["is_active"] is False
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_unauthorized_get_ngo(self, sample_ngos):
        """Test accessing GET NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.get(f"/admin/ngos/{ngo_id}")
        assert response.status_code == 403
    
    def test_unauthorized_update_ngo(self, sample_ngos):
        """Test accessing PUT NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            json={"name": "Test"}
        )
        assert response.status_code == 403
    
    def test_unauthorized_delete_ngo(self, sample_ngos):
        """Test accessing DELETE NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.delete(f"/admin/ngos/{ngo_id}")
        assert response.status_code == 403



class TestNGOCRUD:
    """Test NGO CRUD operations (GET, PUT, DELETE)"""
    
    def test_get_ngo_by_id(self, auth_headers, sample_ngos):
        """Test getting NGO details by ID"""
        ngo_id = sample_ngos[0].id
        
        response = client.get(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == ngo_id
        assert data["name"] == sample_ngos[0].name
        assert data["registration_number"] == sample_ngos[0].registration_number
        assert "causes" in data
        assert "status" in data
    
    def test_get_ngo_not_found(self, auth_headers):
        """Test getting non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.get(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_ngo_name(self, auth_headers, sample_ngos, db_session):
        """Test updating NGO name"""
        ngo_id = sample_ngos[0].id
        new_name = "Updated NGO Name Test"
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"name": new_name}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == new_name
        assert data["id"] == ngo_id
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.name == new_name
    
    def test_update_ngo_multiple_fields(self, auth_headers, sample_ngos, db_session):
        """Test updating multiple NGO fields"""
        ngo_id = sample_ngos[1].id
        updates = {
            "name": "Multi-Field Update Test",
            "description": "Updated description",
            "city": "Pune",
            "state": "Maharashtra",
            "email": "updated@test.org",
            "website": "https://updated.org"
        }
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json=updates
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == updates["name"]
        assert data["description"] == updates["description"]
        assert data["city"] == updates["city"]
        assert data["state"] == updates["state"]
        assert data["email"] == updates["email"]
        assert data["website"] == updates["website"]
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.name == updates["name"]
        assert ngo.city == updates["city"]
    
    def test_update_ngo_causes(self, auth_headers, sample_ngos, db_session):
        """Test updating NGO causes"""
        ngo_id = sample_ngos[0].id
        new_causes = ["Children_education", "Food_security"]
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"causes": new_causes}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert set(data["causes"]) == set(new_causes)
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert set(ngo.causes) == set(new_causes)
    
    def test_update_ngo_empty_request(self, auth_headers, sample_ngos):
        """Test updating NGO with no fields returns 400"""
        ngo_id = sample_ngos[0].id
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={}
        )
        
        assert response.status_code == 400
        assert "no fields" in response.json()["detail"].lower()
    
    def test_update_ngo_not_found(self, auth_headers):
        """Test updating non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.put(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers,
            json={"name": "Test"}
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_delete_ngo(self, auth_headers, sample_ngos, db_session):
        """Test soft deleting an NGO"""
        ngo_id = sample_ngos[2].id
        
        # Verify NGO is active before deletion
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.is_active is True
        
        response = client.delete(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted successfully" in data["message"]
        
        # Verify NGO is soft deleted (is_active = False)
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo is not None  # Still exists in database
        assert ngo.is_active is False  # But marked as inactive
    
    def test_delete_ngo_not_found(self, auth_headers):
        """Test deleting non-existent NGO returns 404"""
        fake_id = str(uuid.uuid4())
        
        response = client.delete(
            f"/admin/ngos/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_creates_audit_log(self, auth_headers, sample_ngos, db_session):
        """Test that updating NGO creates audit log entry"""
        from src.models.admin_audit_log import AdminAuditLog
        
        ngo_id = sample_ngos[0].id
        
        # Count audit logs before update
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).count()
        
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers,
            json={"name": "Audit Test Update"}
        )
        
        assert response.status_code == 200
        
        # Verify audit log was created
        db_session.expire_all()
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains old and new values
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "update"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value is not None
        assert audit_log.new_value is not None
        assert audit_log.new_value["name"] == "Audit Test Update"
    
    def test_delete_creates_audit_log(self, auth_headers, sample_ngos, db_session):
        """Test that deleting NGO creates audit log entry"""
        from src.models.admin_audit_log import AdminAuditLog
        
        # Create a new NGO for this test to avoid conflicts
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTDEL_{test_id}",
            pan=f"TESTDEL{test_id[:4]}",
            name="Delete Audit Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"99999{test_id[:5]}",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.APPROVED,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Count audit logs before delete
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).count()
        
        response = client.delete(
            f"/admin/ngos/{ngo_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        
        # Verify audit log was created
        db_session.expire_all()
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains old and new values
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "delete"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value is not None
        assert audit_log.new_value is not None
        assert audit_log.old_value["is_active"] is True
        assert audit_log.new_value["is_active"] is False
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_unauthorized_get_ngo(self, sample_ngos):
        """Test accessing GET NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.get(f"/admin/ngos/{ngo_id}")
        assert response.status_code == 403
    
    def test_unauthorized_update_ngo(self, sample_ngos):
        """Test accessing PUT NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.put(
            f"/admin/ngos/{ngo_id}",
            json={"name": "Test"}
        )
        assert response.status_code == 403
    
    def test_unauthorized_delete_ngo(self, sample_ngos):
        """Test accessing DELETE NGO without authentication"""
        ngo_id = sample_ngos[0].id
        response = client.delete(f"/admin/ngos/{ngo_id}")
        assert response.status_code == 403



class TestNGOApprovalWorkflow:
    """Test NGO approval and rejection workflow"""
    
    def test_approve_pending_ngo(self, auth_headers, sample_ngos, db_session):
        """Test approving a pending NGO"""
        from src.models.admin_audit_log import AdminAuditLog
        
        # Get pending NGO
        pending_ngo = sample_ngos[1]  # NGO 2 is pending
        assert pending_ngo.status.value == "pending"
        
        # Count audit logs before approval
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == pending_ngo.id,
            AdminAuditLog.action == "approve"
        ).count()
        
        response = client.post(
            f"/admin/ngos/{pending_ngo.id}/approve",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == pending_ngo.id
        assert data["status"] == "approved"
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == pending_ngo.id).first()
        assert ngo.status.value == "approved"
        
        # Verify audit log was created
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == pending_ngo.id,
            AdminAuditLog.action == "approve"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains status change
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == pending_ngo.id,
            AdminAuditLog.action == "approve"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value["status"] == "pending"
        assert audit_log.new_value["status"] == "approved"
    
    def test_approve_non_pending_ngo_fails(self, auth_headers, sample_ngos):
        """Test that approving a non-pending NGO fails"""
        # Get approved NGO
        approved_ngo = sample_ngos[0]  # NGO 1 is already approved
        assert approved_ngo.status.value == "approved"
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/approve",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "not in pending status" in response.json()["detail"].lower()
    
    def test_approve_nonexistent_ngo_fails(self, auth_headers):
        """Test that approving a non-existent NGO fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.post(
            f"/admin/ngos/{fake_id}/approve",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_reject_pending_ngo(self, auth_headers, db_session):
        """Test rejecting a pending NGO with reason"""
        from src.models.admin_audit_log import AdminAuditLog
        
        # Create a new pending NGO for this test
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTREJ_{test_id}",
            pan=f"TESTREJ{test_id[:4]}",
            name="Reject Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"88888{test_id[:5]}",
            email=f"reject_{test_id}@test.org",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.PENDING,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Count audit logs before rejection
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "reject"
        ).count()
        
        rejection_reason = "Documentation incomplete and verification failed"
        
        response = client.post(
            f"/admin/ngos/{ngo_id}/reject",
            headers=auth_headers,
            json={"reason": rejection_reason}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == ngo_id
        assert data["status"] == "rejected"
        
        # Verify in database
        db_session.expire_all()
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.status.value == "rejected"
        
        # Verify audit log was created with reason
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "reject"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains status change and reason
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo",
            AdminAuditLog.entity_id == ngo_id,
            AdminAuditLog.action == "reject"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.old_value["status"] == "pending"
        assert audit_log.new_value["status"] == "rejected"
        assert audit_log.reason == rejection_reason
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_reject_ngo_without_reason_fails(self, auth_headers, db_session):
        """Test that rejecting NGO without reason fails"""
        # Create a new pending NGO for this test
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTNOR_{test_id}",
            pan=f"TESTNOR{test_id[:4]}",
            name="No Reason Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"77777{test_id[:5]}",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.PENDING,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Try to reject without reason
        response = client.post(
            f"/admin/ngos/{ngo_id}/reject",
            headers=auth_headers,
            json={}
        )
        
        assert response.status_code == 422  # Validation error
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_reject_ngo_with_short_reason_fails(self, auth_headers, db_session):
        """Test that rejecting NGO with reason < 10 chars fails"""
        # Create a new pending NGO for this test
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTSHORT_{test_id}",
            pan=f"TESTSHORT{test_id[:3]}",
            name="Short Reason Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"66666{test_id[:5]}",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.PENDING,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Try to reject with short reason
        response = client.post(
            f"/admin/ngos/{ngo_id}/reject",
            headers=auth_headers,
            json={"reason": "Too short"}
        )
        
        assert response.status_code == 422  # Validation error from Pydantic
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_reject_non_pending_ngo_fails(self, auth_headers, sample_ngos):
        """Test that rejecting a non-pending NGO fails"""
        # Get approved NGO
        approved_ngo = sample_ngos[0]  # NGO 1 is already approved
        assert approved_ngo.status.value == "approved"
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/reject",
            headers=auth_headers,
            json={"reason": "This should fail because NGO is already approved"}
        )
        
        assert response.status_code == 400
        assert "not in pending status" in response.json()["detail"].lower()
    
    def test_reject_nonexistent_ngo_fails(self, auth_headers):
        """Test that rejecting a non-existent NGO fails"""
        fake_id = str(uuid.uuid4())
        
        response = client.post(
            f"/admin/ngos/{fake_id}/reject",
            headers=auth_headers,
            json={"reason": "This NGO does not exist"}
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_approve_unauthorized(self, sample_ngos):
        """Test that approving NGO without authentication fails"""
        pending_ngo = sample_ngos[1]
        
        response = client.post(f"/admin/ngos/{pending_ngo.id}/approve")
        
        assert response.status_code == 403
    
    def test_reject_unauthorized(self, sample_ngos):
        """Test that rejecting NGO without authentication fails"""
        pending_ngo = sample_ngos[1]
        
        response = client.post(
            f"/admin/ngos/{pending_ngo.id}/reject",
            json={"reason": "Unauthorized rejection attempt"}
        )
        
        assert response.status_code == 403
    
    def test_approval_sends_email(self, auth_headers, db_session, monkeypatch):
        """Test that approving NGO sends email notification"""
        # Create a new pending NGO with email
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTEMAIL_{test_id}",
            pan=f"TESTEMAIL{test_id[:2]}",
            name="Email Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"55555{test_id[:5]}",
            email=f"email_test_{test_id}@test.org",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.PENDING,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Mock email service to track if email was sent
        email_sent = {"called": False, "to_email": None, "ngo_name": None}
        
        def mock_send_approval_email(to_email, ngo_name):
            email_sent["called"] = True
            email_sent["to_email"] = to_email
            email_sent["ngo_name"] = ngo_name
            return True
        
        from src.services import email_service
        monkeypatch.setattr(
            email_service.EmailService,
            "send_ngo_approval_email",
            lambda self, to_email, ngo_name: mock_send_approval_email(to_email, ngo_name)
        )
        
        response = client.post(
            f"/admin/ngos/{ngo_id}/approve",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert email_sent["called"] is True
        assert email_sent["to_email"] == test_ngo.email
        assert email_sent["ngo_name"] == test_ngo.name
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_rejection_sends_email_with_reason(self, auth_headers, db_session, monkeypatch):
        """Test that rejecting NGO sends email notification with reason"""
        # Create a new pending NGO with email
        test_id = str(uuid.uuid4())[:8]
        test_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"TESTREJMAIL_{test_id}",
            pan=f"TESTREJMAIL{test_id[:1]}",
            name="Rejection Email Test NGO",
            city="Test City",
            state="Test State",
            phone_number=f"44444{test_id[:5]}",
            email=f"reject_email_{test_id}@test.org",
            causes=["Women_skill"],
            bank_account={"account_number": "123", "ifsc": "TEST0001"},
            status=NGOStatus.PENDING,
            is_active=True
        )
        db_session.add(test_ngo)
        db_session.commit()
        db_session.refresh(test_ngo)
        ngo_id = test_ngo.id
        
        # Mock email service to track if email was sent
        email_sent = {"called": False, "to_email": None, "ngo_name": None, "reason": None}
        
        def mock_send_rejection_email(to_email, ngo_name, reason):
            email_sent["called"] = True
            email_sent["to_email"] = to_email
            email_sent["ngo_name"] = ngo_name
            email_sent["reason"] = reason
            return True
        
        from src.services import email_service
        monkeypatch.setattr(
            email_service.EmailService,
            "send_ngo_rejection_email",
            lambda self, to_email, ngo_name, reason: mock_send_rejection_email(to_email, ngo_name, reason)
        )
        
        rejection_reason = "Documentation incomplete and verification failed"
        
        response = client.post(
            f"/admin/ngos/{ngo_id}/reject",
            headers=auth_headers,
            json={"reason": rejection_reason}
        )
        
        assert response.status_code == 200
        assert email_sent["called"] is True
        assert email_sent["to_email"] == test_ngo.email
        assert email_sent["ngo_name"] == test_ngo.name
        assert email_sent["reason"] == rejection_reason
        
        # Cleanup
        try:
            db_session.delete(test_ngo)
            db_session.commit()
        except:
            db_session.rollback()



class TestNGORemedyMapping:
    """Test NGO remedy mapping operations"""
    
    @pytest.fixture
    def sample_remedies(self, db_session, admin_user):
        """Create sample remedies for testing"""
        from src.models.remedy import Remedy
        
        remedies = []
        
        # Remedy 1: Venus remedy
        remedy1 = Remedy(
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
        
        # Remedy 2: Jupiter remedy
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
        
        # Remedy 3: Inactive remedy
        remedy3 = Remedy(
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
        
        remedies.extend([remedy1, remedy2, remedy3])
        db_session.add_all(remedies)
        db_session.commit()
        
        for remedy in remedies:
            db_session.refresh(remedy)
        
        yield remedies
        
        # Cleanup
        for remedy in remedies:
            try:
                db_session.delete(remedy)
            except:
                pass
        try:
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_map_ngo_to_remedy_success(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test successfully mapping an approved NGO to an active remedy"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        from src.models.admin_audit_log import AdminAuditLog
        
        # Get approved NGO and active remedy
        approved_ngo = sample_ngos[0]  # NGO 1 is approved
        active_remedy = sample_remedies[0]  # Remedy 1 is active
        
        # Count mappings before
        mapping_count_before = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.ngo_id == approved_ngo.id,
            NGORemedyMapping.remedy_id == active_remedy.id
        ).count()
        
        # Count audit logs before
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.action == "map"
        ).count()
        
        mapping_reason = "This NGO specializes in women empowerment programs"
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": mapping_reason
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ngo_id"] == approved_ngo.id
        assert data["remedy_id"] == active_remedy.id
        assert data["status"] == "approved"
        assert data["mapping_reason"] == mapping_reason
        assert data["is_active"] is True
        assert "id" in data
        assert "mapped_at" in data
        
        # Verify mapping was created in database
        db_session.expire_all()
        mapping_count_after = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.ngo_id == approved_ngo.id,
            NGORemedyMapping.remedy_id == active_remedy.id
        ).count()
        
        assert mapping_count_after == mapping_count_before + 1
        
        # Verify audit log was created
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.action == "map"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Cleanup
        mapping = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.ngo_id == approved_ngo.id,
            NGORemedyMapping.remedy_id == active_remedy.id
        ).first()
        if mapping:
            try:
                db_session.delete(mapping)
                db_session.commit()
            except:
                db_session.rollback()
    
    def test_map_ngo_to_remedy_duplicate_fails(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test that creating duplicate mapping fails"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        
        approved_ngo = sample_ngos[0]
        active_remedy = sample_remedies[0]
        
        # Create first mapping
        mapping1 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="First mapping for testing duplicates",
            is_active=True
        )
        db_session.add(mapping1)
        db_session.commit()
        
        # Try to create duplicate mapping
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "This should fail due to duplicate"
            }
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"].lower()
        
        # Cleanup
        try:
            db_session.delete(mapping1)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_map_pending_ngo_fails(self, auth_headers, sample_ngos, sample_remedies):
        """Test that mapping a pending NGO fails"""
        pending_ngo = sample_ngos[1]  # NGO 2 is pending
        active_remedy = sample_remedies[0]
        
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
    
    def test_map_to_inactive_remedy_fails(self, auth_headers, sample_ngos, sample_remedies):
        """Test that mapping to an inactive remedy fails"""
        approved_ngo = sample_ngos[0]
        inactive_remedy = sample_remedies[2]  # Remedy 3 is inactive
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": inactive_remedy.id,
                "mapping_reason": "This should fail because remedy is inactive"
            }
        )
        
        assert response.status_code == 400
        assert "must be active" in response.json()["detail"].lower()
    
    def test_map_with_short_reason_fails(self, auth_headers, sample_ngos, sample_remedies):
        """Test that mapping with reason < 10 chars fails"""
        approved_ngo = sample_ngos[0]
        active_remedy = sample_remedies[0]
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "Too short"
            }
        )
        
        assert response.status_code == 422  # Validation error from Pydantic
    
    def test_map_nonexistent_ngo_fails(self, auth_headers, sample_remedies):
        """Test that mapping a non-existent NGO fails"""
        fake_ngo_id = str(uuid.uuid4())
        active_remedy = sample_remedies[0]
        
        response = client.post(
            f"/admin/ngos/{fake_ngo_id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "This should fail because NGO does not exist"
            }
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_map_to_nonexistent_remedy_fails(self, auth_headers, sample_ngos):
        """Test that mapping to a non-existent remedy fails"""
        approved_ngo = sample_ngos[0]
        fake_remedy_id = str(uuid.uuid4())
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            headers=auth_headers,
            json={
                "remedy_id": fake_remedy_id,
                "mapping_reason": "This should fail because remedy does not exist"
            }
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_get_ngo_mappings(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test getting all mappings for an NGO"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        
        approved_ngo = sample_ngos[0]
        remedy1 = sample_remedies[0]
        remedy2 = sample_remedies[1]
        
        # Create two mappings
        mapping1 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=remedy1.id,
            status="approved",
            mapping_reason="First mapping for get test",
            is_active=True
        )
        mapping2 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=remedy2.id,
            status="approved",
            mapping_reason="Second mapping for get test",
            is_active=True
        )
        db_session.add_all([mapping1, mapping2])
        db_session.commit()
        
        response = client.get(
            f"/admin/ngos/{approved_ngo.id}/mappings",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "mappings" in data
        assert "total" in data
        assert data["total"] >= 2
        assert len(data["mappings"]) >= 2
        
        # Verify mappings contain correct data
        mapping_ids = [m["id"] for m in data["mappings"]]
        assert mapping1.id in mapping_ids
        assert mapping2.id in mapping_ids
        
        # Cleanup
        try:
            db_session.delete(mapping1)
            db_session.delete(mapping2)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_get_ngo_mappings_include_inactive(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test getting mappings including inactive ones"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        
        approved_ngo = sample_ngos[0]
        remedy1 = sample_remedies[0]
        remedy2 = sample_remedies[1]
        
        # Create one active and one inactive mapping
        mapping1 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=remedy1.id,
            status="approved",
            mapping_reason="Active mapping",
            is_active=True
        )
        mapping2 = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=remedy2.id,
            status="approved",
            mapping_reason="Inactive mapping",
            is_active=False
        )
        db_session.add_all([mapping1, mapping2])
        db_session.commit()
        
        # Get only active mappings
        response_active = client.get(
            f"/admin/ngos/{approved_ngo.id}/mappings",
            headers=auth_headers
        )
        
        assert response_active.status_code == 200
        active_data = response_active.json()
        active_ids = [m["id"] for m in active_data["mappings"]]
        assert mapping1.id in active_ids
        assert mapping2.id not in active_ids
        
        # Get all mappings including inactive
        response_all = client.get(
            f"/admin/ngos/{approved_ngo.id}/mappings?include_inactive=true",
            headers=auth_headers
        )
        
        assert response_all.status_code == 200
        all_data = response_all.json()
        all_ids = [m["id"] for m in all_data["mappings"]]
        assert mapping1.id in all_ids
        assert mapping2.id in all_ids
        
        # Cleanup
        try:
            db_session.delete(mapping1)
            db_session.delete(mapping2)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_unmap_ngo_from_remedy(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test unmapping an NGO from a remedy (soft delete)"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        from src.models.admin_audit_log import AdminAuditLog
        
        approved_ngo = sample_ngos[0]
        active_remedy = sample_remedies[0]
        
        # Create mapping
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="Mapping to be unmapped",
            is_active=True
        )
        db_session.add(mapping)
        db_session.commit()
        db_session.refresh(mapping)
        mapping_id = mapping.id
        
        # Verify mapping is active
        assert mapping.is_active is True
        
        # Count audit logs before unmap
        audit_count_before = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.entity_id == mapping_id,
            AdminAuditLog.action == "unmap"
        ).count()
        
        unmap_reason = "NGO no longer provides this service"
        
        # Use request with body for DELETE
        import json
        response = client.request(
            "DELETE",
            f"/admin/ngos/{approved_ngo.id}/mappings/{mapping_id}",
            headers={**auth_headers, "Content-Type": "application/json"},
            content=json.dumps({"reason": unmap_reason})
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "unmapped successfully" in data["message"]
        
        # Verify mapping is soft deleted
        db_session.expire_all()
        mapping = db_session.query(NGORemedyMapping).filter(
            NGORemedyMapping.id == mapping_id
        ).first()
        assert mapping is not None  # Still exists
        assert mapping.is_active is False  # But marked as inactive
        
        # Verify audit log was created
        audit_count_after = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.entity_id == mapping_id,
            AdminAuditLog.action == "unmap"
        ).count()
        
        assert audit_count_after == audit_count_before + 1
        
        # Verify audit log contains reason
        audit_log = db_session.query(AdminAuditLog).filter(
            AdminAuditLog.entity_type == "ngo_remedy_mapping",
            AdminAuditLog.entity_id == mapping_id,
            AdminAuditLog.action == "unmap"
        ).order_by(AdminAuditLog.created_at.desc()).first()
        
        assert audit_log is not None
        assert audit_log.reason == unmap_reason
        assert audit_log.old_value["is_active"] is True
        assert audit_log.new_value["is_active"] is False
        
        # Cleanup
        try:
            db_session.delete(mapping)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_unmap_with_short_reason_fails(self, auth_headers, sample_ngos, sample_remedies, db_session):
        """Test that unmapping with reason < 10 chars fails"""
        from src.models.ngo_remedy_mapping import NGORemedyMapping
        
        approved_ngo = sample_ngos[0]
        active_remedy = sample_remedies[0]
        
        # Create mapping
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=approved_ngo.id,
            remedy_id=active_remedy.id,
            status="approved",
            mapping_reason="Mapping for short reason test",
            is_active=True
        )
        db_session.add(mapping)
        db_session.commit()
        db_session.refresh(mapping)
        mapping_id = mapping.id
        
        import json
        response = client.request(
            "DELETE",
            f"/admin/ngos/{approved_ngo.id}/mappings/{mapping_id}",
            headers={**auth_headers, "Content-Type": "application/json"},
            content=json.dumps({"reason": "Short"})
        )
        
        assert response.status_code == 422  # Validation error from Pydantic
        
        # Cleanup
        try:
            db_session.delete(mapping)
            db_session.commit()
        except:
            db_session.rollback()
    
    def test_unmap_nonexistent_mapping_fails(self, auth_headers, sample_ngos):
        """Test that unmapping a non-existent mapping fails"""
        approved_ngo = sample_ngos[0]
        fake_mapping_id = str(uuid.uuid4())
        
        import json
        response = client.request(
            "DELETE",
            f"/admin/ngos/{approved_ngo.id}/mappings/{fake_mapping_id}",
            headers={**auth_headers, "Content-Type": "application/json"},
            content=json.dumps({"reason": "This should fail because mapping does not exist"})
        )
        
        assert response.status_code == 400
        assert "not found" in response.json()["detail"].lower()
    
    def test_map_unauthorized(self, sample_ngos, sample_remedies):
        """Test that mapping without authentication fails"""
        approved_ngo = sample_ngos[0]
        active_remedy = sample_remedies[0]
        
        response = client.post(
            f"/admin/ngos/{approved_ngo.id}/map-remedy",
            json={
                "remedy_id": active_remedy.id,
                "mapping_reason": "Unauthorized mapping attempt"
            }
        )
        
        assert response.status_code == 403
    
    def test_get_mappings_unauthorized(self, sample_ngos):
        """Test that getting mappings without authentication fails"""
        approved_ngo = sample_ngos[0]
        
        response = client.get(f"/admin/ngos/{approved_ngo.id}/mappings")
        
        assert response.status_code == 403
    
    def test_unmap_unauthorized(self, sample_ngos):
        """Test that unmapping without authentication fails"""
        approved_ngo = sample_ngos[0]
        fake_mapping_id = str(uuid.uuid4())
        
        import json
        response = client.request(
            "DELETE",
            f"/admin/ngos/{approved_ngo.id}/mappings/{fake_mapping_id}",
            headers={"Content-Type": "application/json"},
            content=json.dumps({"reason": "Unauthorized unmap attempt"})
        )
        
        assert response.status_code == 403
