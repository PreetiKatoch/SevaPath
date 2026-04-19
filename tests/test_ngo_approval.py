"""Tests for NGO Approval Workflow"""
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
    existing_admin = db_session.query(AdminUser).filter(
        AdminUser.username == "test_admin_approval"
    ).first()
    
    if existing_admin:
        return existing_admin
    
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin_approval",
        password_hash=hash_password("test_password"),
        email="test_approval@admin.com",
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
def pending_ngo(db_session):
    """Create a pending NGO for testing"""
    test_id = str(uuid.uuid4())[:8]
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTAPPROVE_{test_id}",
        pan=f"TESTAPP{test_id[:4]}",
        name="Test Approval NGO",
        city="Test City",
        state="Test State",
        phone_number=f"99999{test_id[:5]}",
        email=f"approval_{test_id}@test.org",
        causes=["Women_skill"],
        bank_account={"account_number": "123456", "ifsc": "TEST0001"},
        status=NGOStatus.PENDING,
        is_active=True
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    
    yield ngo
    
    # Cleanup
    try:
        db_session.delete(ngo)
        db_session.commit()
    except:
        db_session.rollback()


def test_approve_pending_ngo(auth_headers, pending_ngo, db_session):
    """Test approving a pending NGO"""
    from src.models.admin_audit_log import AdminAuditLog
    
    assert pending_ngo.status.value == "pending"
    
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
    audit_log = db_session.query(AdminAuditLog).filter(
        AdminAuditLog.entity_type == "ngo",
        AdminAuditLog.entity_id == pending_ngo.id,
        AdminAuditLog.action == "approve"
    ).first()
    
    assert audit_log is not None
    assert audit_log.old_value["status"] == "pending"
    assert audit_log.new_value["status"] == "approved"


def test_reject_pending_ngo(auth_headers, db_session):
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
    audit_log = db_session.query(AdminAuditLog).filter(
        AdminAuditLog.entity_type == "ngo",
        AdminAuditLog.entity_id == ngo_id,
        AdminAuditLog.action == "reject"
    ).first()
    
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


def test_reject_ngo_short_reason_fails(auth_headers, pending_ngo):
    """Test that rejecting NGO with reason < 10 chars fails"""
    response = client.post(
        f"/admin/ngos/{pending_ngo.id}/reject",
        headers=auth_headers,
        json={"reason": "Too short"}
    )
    
    assert response.status_code == 422  # Validation error from Pydantic


def test_approve_non_pending_ngo_fails(auth_headers, db_session):
    """Test that approving a non-pending NGO fails"""
    # Create an already approved NGO
    test_id = str(uuid.uuid4())[:8]
    approved_ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"TESTAPPROVED_{test_id}",
        pan=f"TESTAPPR{test_id[:3]}",
        name="Already Approved NGO",
        city="Test City",
        state="Test State",
        phone_number=f"77777{test_id[:5]}",
        causes=["Women_skill"],
        bank_account={"account_number": "123", "ifsc": "TEST0001"},
        status=NGOStatus.APPROVED,
        is_active=True
    )
    db_session.add(approved_ngo)
    db_session.commit()
    db_session.refresh(approved_ngo)
    
    response = client.post(
        f"/admin/ngos/{approved_ngo.id}/approve",
        headers=auth_headers
    )
    
    assert response.status_code == 400
    assert "not in pending status" in response.json()["detail"].lower()
    
    # Cleanup
    try:
        db_session.delete(approved_ngo)
        db_session.commit()
    except:
        db_session.rollback()


def test_approve_unauthorized(pending_ngo):
    """Test that approving NGO without authentication fails"""
    response = client.post(f"/admin/ngos/{pending_ngo.id}/approve")
    assert response.status_code == 403


def test_reject_unauthorized(pending_ngo):
    """Test that rejecting NGO without authentication fails"""
    response = client.post(
        f"/admin/ngos/{pending_ngo.id}/reject",
        json={"reason": "Unauthorized rejection attempt"}
    )
    assert response.status_code == 403
