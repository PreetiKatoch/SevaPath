"""Unit tests for Audit Service"""
import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from src.services.audit_service import AuditService
from src.models.admin_audit_log import AdminAuditLog
from src.models.admin_user import AdminUser
import uuid


@pytest.fixture
def audit_service(db_session: Session):
    """Create audit service instance"""
    return AuditService(db_session)


@pytest.fixture
def test_admin(db_session: Session):
    """Create a test admin user"""
    admin = AdminUser(
        id=str(uuid.uuid4()),
        username="test_admin",
        password_hash="hashed_password",
        email="admin@test.com",
        role="super_admin",
        is_active=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


class TestLogAction:
    """Test log_action method"""
    
    def test_log_action_basic(self, audit_service: AuditService, test_admin: AdminUser, db_session: Session):
        """Test basic action logging"""
        entity_id = str(uuid.uuid4())
        
        log = audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=entity_id,
            new_value={"planet": "Jupiter", "item": "Channa Dal"},
            ip_address="192.168.1.1",
            user_agent="Mozilla/5.0"
        )
        
        assert log.id is not None
        assert log.admin_id == test_admin.id
        assert log.action == "create"
        assert log.entity_type == "remedy"
        assert log.entity_id == entity_id
        assert log.new_value == {"planet": "Jupiter", "item": "Channa Dal"}
        assert log.old_value is None
        assert log.ip_address == "192.168.1.1"
        assert log.user_agent == "Mozilla/5.0"
        assert log.created_at is not None
    
    def test_log_action_with_old_and_new_values(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging update action with old and new values"""
        entity_id = str(uuid.uuid4())
        
        log = audit_service.log_action(
            admin_id=test_admin.id,
            action="update",
            entity_type="ngo",
            entity_id=entity_id,
            old_value={"status": "pending"},
            new_value={"status": "approved"},
            reason="KYC verified"
        )
        
        assert log.action == "update"
        assert log.old_value == {"status": "pending"}
        assert log.new_value == {"status": "approved"}
        assert log.reason == "KYC verified"
    
    def test_log_action_all_entity_types(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging actions for all entity types"""
        entity_types = ["remedy", "ngo", "cause", "mapping", "donor"]
        
        for entity_type in entity_types:
            entity_id = str(uuid.uuid4())
            log = audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type=entity_type,
                entity_id=entity_id
            )
            
            assert log.entity_type == entity_type
    
    def test_log_action_all_action_types(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging all action types"""
        actions = ["create", "update", "delete", "approve", "reject", "map", "unmap"]
        
        for action in actions:
            entity_id = str(uuid.uuid4())
            log = audit_service.log_action(
                admin_id=test_admin.id,
                action=action,
                entity_type="remedy",
                entity_id=entity_id
            )
            
            assert log.action == action
    
    def test_log_action_without_optional_fields(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging action with only required fields"""
        entity_id = str(uuid.uuid4())
        
        log = audit_service.log_action(
            admin_id=test_admin.id,
            action="delete",
            entity_type="cause",
            entity_id=entity_id
        )
        
        assert log.id is not None
        assert log.admin_id == test_admin.id
        assert log.action == "delete"
        assert log.entity_type == "cause"
        assert log.entity_id == entity_id
        assert log.old_value is None
        assert log.new_value is None
        assert log.reason is None
        assert log.ip_address is None
        assert log.user_agent is None


class TestGetAuditLogs:
    """Test get_audit_logs method with various filters"""
    
    @pytest.fixture
    def sample_logs(self, audit_service: AuditService, test_admin: AdminUser):
        """Create sample audit logs for testing"""
        logs = []
        
        # Create logs for different entity types
        for i in range(3):
            log = audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type="remedy",
                entity_id=str(uuid.uuid4())
            )
            logs.append(log)
        
        for i in range(2):
            log = audit_service.log_action(
                admin_id=test_admin.id,
                action="approve",
                entity_type="ngo",
                entity_id=str(uuid.uuid4())
            )
            logs.append(log)
        
        return logs
    
    def test_get_all_logs(self, audit_service: AuditService, sample_logs):
        """Test getting all logs without filters"""
        logs = audit_service.get_audit_logs()
        
        assert len(logs) >= 5  # At least the sample logs
    
    def test_filter_by_entity_type(self, audit_service: AuditService, sample_logs):
        """Test filtering by entity type"""
        remedy_logs = audit_service.get_audit_logs(entity_type="remedy")
        
        assert len(remedy_logs) >= 3
        assert all(log.entity_type == "remedy" for log in remedy_logs)
    
    def test_filter_by_action(self, audit_service: AuditService, sample_logs):
        """Test filtering by action"""
        approve_logs = audit_service.get_audit_logs(action="approve")
        
        assert len(approve_logs) >= 2
        assert all(log.action == "approve" for log in approve_logs)
    
    def test_filter_by_admin_id(self, audit_service: AuditService, test_admin: AdminUser, sample_logs):
        """Test filtering by admin ID"""
        admin_logs = audit_service.get_audit_logs(admin_id=test_admin.id)
        
        assert len(admin_logs) >= 5
        assert all(log.admin_id == test_admin.id for log in admin_logs)
    
    def test_filter_by_entity_id(self, audit_service: AuditService, test_admin: AdminUser):
        """Test filtering by specific entity ID"""
        entity_id = str(uuid.uuid4())
        
        # Create multiple logs for the same entity
        audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=entity_id
        )
        audit_service.log_action(
            admin_id=test_admin.id,
            action="update",
            entity_type="remedy",
            entity_id=entity_id
        )
        
        entity_logs = audit_service.get_audit_logs(entity_id=entity_id)
        
        assert len(entity_logs) == 2
        assert all(log.entity_id == entity_id for log in entity_logs)
    
    def test_filter_by_date_range(self, audit_service: AuditService, test_admin: AdminUser):
        """Test filtering by date range"""
        now = datetime.utcnow()
        start_date = now - timedelta(hours=1)
        end_date = now + timedelta(hours=1)
        
        # Create a log within the date range
        audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=str(uuid.uuid4())
        )
        
        logs = audit_service.get_audit_logs(
            start_date=start_date,
            end_date=end_date
        )
        
        assert len(logs) >= 1
        assert all(start_date <= log.created_at <= end_date for log in logs)
    
    def test_combined_filters(self, audit_service: AuditService, test_admin: AdminUser):
        """Test combining multiple filters"""
        entity_id = str(uuid.uuid4())
        
        audit_service.log_action(
            admin_id=test_admin.id,
            action="update",
            entity_type="ngo",
            entity_id=entity_id
        )
        
        logs = audit_service.get_audit_logs(
            entity_type="ngo",
            entity_id=entity_id,
            action="update",
            admin_id=test_admin.id
        )
        
        assert len(logs) == 1
        assert logs[0].entity_type == "ngo"
        assert logs[0].entity_id == entity_id
        assert logs[0].action == "update"
        assert logs[0].admin_id == test_admin.id
    
    def test_pagination(self, audit_service: AuditService, test_admin: AdminUser):
        """Test pagination with limit and offset"""
        # Create 10 logs
        for i in range(10):
            audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type="remedy",
                entity_id=str(uuid.uuid4())
            )
        
        # Get first 5
        page1 = audit_service.get_audit_logs(
            entity_type="remedy",
            limit=5,
            offset=0
        )
        
        # Get next 5
        page2 = audit_service.get_audit_logs(
            entity_type="remedy",
            limit=5,
            offset=5
        )
        
        assert len(page1) == 5
        assert len(page2) == 5
        
        # Ensure no overlap
        page1_ids = {log.id for log in page1}
        page2_ids = {log.id for log in page2}
        assert len(page1_ids.intersection(page2_ids)) == 0
    
    def test_ordering_by_created_at_desc(self, audit_service: AuditService, test_admin: AdminUser):
        """Test that logs are ordered by created_at descending (most recent first)"""
        # Create logs with slight delays
        log1 = audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=str(uuid.uuid4())
        )
        
        log2 = audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=str(uuid.uuid4())
        )
        
        logs = audit_service.get_audit_logs(entity_type="remedy", limit=2)
        
        # Most recent should be first
        assert logs[0].created_at >= logs[1].created_at


class TestGetEntityHistory:
    """Test get_entity_history method"""
    
    def test_get_entity_history(self, audit_service: AuditService, test_admin: AdminUser):
        """Test getting complete history for an entity"""
        entity_id = str(uuid.uuid4())
        
        # Create multiple actions for the same entity
        audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=entity_id,
            new_value={"planet": "Jupiter"}
        )
        
        audit_service.log_action(
            admin_id=test_admin.id,
            action="update",
            entity_type="remedy",
            entity_id=entity_id,
            old_value={"planet": "Jupiter"},
            new_value={"planet": "Venus"}
        )
        
        audit_service.log_action(
            admin_id=test_admin.id,
            action="delete",
            entity_type="remedy",
            entity_id=entity_id,
            old_value={"planet": "Venus"}
        )
        
        history = audit_service.get_entity_history(
            entity_type="remedy",
            entity_id=entity_id
        )
        
        assert len(history) == 3
        assert all(log.entity_id == entity_id for log in history)
        assert all(log.entity_type == "remedy" for log in history)
        
        # Verify order (most recent first)
        assert history[0].action == "delete"
        assert history[1].action == "update"
        assert history[2].action == "create"


class TestGetAdminActivity:
    """Test get_admin_activity method"""
    
    def test_get_admin_activity(self, audit_service: AuditService, test_admin: AdminUser):
        """Test getting all actions by a specific admin"""
        # Create multiple actions
        for i in range(5):
            audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type="remedy",
                entity_id=str(uuid.uuid4())
            )
        
        activity = audit_service.get_admin_activity(admin_id=test_admin.id)
        
        assert len(activity) >= 5
        assert all(log.admin_id == test_admin.id for log in activity)
    
    def test_get_admin_activity_with_date_range(self, audit_service: AuditService, test_admin: AdminUser):
        """Test getting admin activity within a date range"""
        now = datetime.utcnow()
        start_date = now - timedelta(hours=1)
        end_date = now + timedelta(hours=1)
        
        audit_service.log_action(
            admin_id=test_admin.id,
            action="approve",
            entity_type="ngo",
            entity_id=str(uuid.uuid4())
        )
        
        activity = audit_service.get_admin_activity(
            admin_id=test_admin.id,
            start_date=start_date,
            end_date=end_date
        )
        
        assert len(activity) >= 1
        assert all(log.admin_id == test_admin.id for log in activity)
        assert all(start_date <= log.created_at <= end_date for log in activity)


class TestCountAuditLogs:
    """Test count_audit_logs method"""
    
    def test_count_all_logs(self, audit_service: AuditService, test_admin: AdminUser):
        """Test counting all logs"""
        initial_count = audit_service.count_audit_logs()
        
        # Create 3 new logs
        for i in range(3):
            audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type="remedy",
                entity_id=str(uuid.uuid4())
            )
        
        new_count = audit_service.count_audit_logs()
        
        assert new_count == initial_count + 3
    
    def test_count_with_filters(self, audit_service: AuditService, test_admin: AdminUser):
        """Test counting logs with filters"""
        # Create logs of different types
        for i in range(3):
            audit_service.log_action(
                admin_id=test_admin.id,
                action="create",
                entity_type="remedy",
                entity_id=str(uuid.uuid4())
            )
        
        for i in range(2):
            audit_service.log_action(
                admin_id=test_admin.id,
                action="approve",
                entity_type="ngo",
                entity_id=str(uuid.uuid4())
            )
        
        remedy_count = audit_service.count_audit_logs(entity_type="remedy")
        ngo_count = audit_service.count_audit_logs(entity_type="ngo")
        approve_count = audit_service.count_audit_logs(action="approve")
        
        assert remedy_count >= 3
        assert ngo_count >= 2
        assert approve_count >= 2


class TestEdgeCases:
    """Test edge cases and error scenarios"""
    
    def test_log_action_with_empty_values(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging with empty dictionaries"""
        entity_id = str(uuid.uuid4())
        
        log = audit_service.log_action(
            admin_id=test_admin.id,
            action="update",
            entity_type="remedy",
            entity_id=entity_id,
            old_value={},
            new_value={}
        )
        
        assert log.old_value == {}
        assert log.new_value == {}
    
    def test_get_logs_with_no_results(self, audit_service: AuditService):
        """Test querying with filters that return no results"""
        logs = audit_service.get_audit_logs(
            entity_type="nonexistent_type",
            action="nonexistent_action"
        )
        
        assert logs == []
    
    def test_count_with_no_results(self, audit_service: AuditService):
        """Test counting with filters that return no results"""
        count = audit_service.count_audit_logs(
            entity_type="nonexistent_type"
        )
        
        assert count == 0
    
    def test_log_action_with_complex_json_values(self, audit_service: AuditService, test_admin: AdminUser):
        """Test logging with complex nested JSON structures"""
        entity_id = str(uuid.uuid4())
        
        complex_value = {
            "planet": "Jupiter",
            "items": [
                {"name": "Channa Dal", "quantity": 1.5, "unit": "kg"},
                {"name": "Books", "quantity": 10, "unit": "pieces"}
            ],
            "metadata": {
                "priority": 1,
                "tags": ["education", "nutrition"]
            }
        }
        
        log = audit_service.log_action(
            admin_id=test_admin.id,
            action="create",
            entity_type="remedy",
            entity_id=entity_id,
            new_value=complex_value
        )
        
        assert log.new_value == complex_value
        assert log.new_value["items"][0]["name"] == "Channa Dal"
        assert log.new_value["metadata"]["tags"] == ["education", "nutrition"]
