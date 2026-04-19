"""
Tests for KYC Management

Tests cover:
- Update KYC status endpoint
- KYC expiry date calculation
- KYC expiry check background job
- Email notifications

Requirements: BR-1.7, BR-7
"""
import pytest
from datetime import date, timedelta
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.main import app
from src.models.ngo import NGO, NGOStatus
from src.models.admin_user import AdminUser
from src.services.admin_ngo_service import AdminNGOService
from src.services.background_jobs import check_kyc_expiry_job
from src.database import get_db


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
def mock_db():
    """Mock database session"""
    return Mock(spec=Session)


@pytest.fixture
def admin_user():
    """Create test admin user"""
    return AdminUser(
        id="admin-123",
        username="testadmin",
        email="admin@test.com",
        role="super_admin",
        is_active=True
    )


@pytest.fixture
def test_ngo():
    """Create test NGO"""
    return NGO(
        id="ngo-123",
        registration_number="REG123",
        pan="ABCDE1234F",
        name="Test NGO",
        description="Test Description",
        city="Mumbai",
        state="Maharashtra",
        phone_number="+919876543210",
        email="test@ngo.com",
        causes=["Women_skill", "Children_education"],
        bank_account={"account_number": "1234567890", "ifsc": "SBIN0001234"},
        status=NGOStatus.APPROVED,
        kyc_status="pending",
        is_active=True
    )


class TestUpdateKYCStatus:
    """Test KYC status update functionality"""
    
    def test_update_kyc_to_verified_sets_expiry_date(self, mock_db, admin_user, test_ngo):
        """
        Test that updating KYC status to 'verified' sets last_kyc_updated 
        and calculates kyc_expiry_date = last_kyc_updated + 1 year
        
        Requirements: BR-1.7, BR-7
        """
        # Setup
        mock_db.query.return_value.filter.return_value.first.return_value = test_ngo
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        service = AdminNGOService(mock_db)
        
        # Execute
        updated_ngo = service.update_kyc_status(
            ngo_id="ngo-123",
            kyc_status="verified",
            updated_by="admin-123"
        )
        
        # Verify
        assert updated_ngo.kyc_status == "verified"
        assert updated_ngo.last_kyc_updated == date.today()
        assert updated_ngo.kyc_expiry_date == date.today() + timedelta(days=365)
        # Commit is called twice: once for NGO update, once for audit log
        assert mock_db.commit.call_count == 2
    
    def test_update_kyc_to_rejected_does_not_set_expiry(self, mock_db, admin_user, test_ngo):
        """
        Test that updating KYC status to 'rejected' does not set expiry date
        
        Requirements: BR-1.7
        """
        # Setup
        mock_db.query.return_value.filter.return_value.first.return_value = test_ngo
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        service = AdminNGOService(mock_db)
        
        # Execute
        updated_ngo = service.update_kyc_status(
            ngo_id="ngo-123",
            kyc_status="rejected",
            updated_by="admin-123"
        )
        
        # Verify
        assert updated_ngo.kyc_status == "rejected"
        assert updated_ngo.last_kyc_updated is None
        assert updated_ngo.kyc_expiry_date is None
    
    def test_update_kyc_invalid_status_raises_error(self, mock_db, admin_user, test_ngo):
        """
        Test that invalid KYC status raises ValueError
        
        Requirements: BR-1.7
        """
        # Setup
        mock_db.query.return_value.filter.return_value.first.return_value = test_ngo
        
        service = AdminNGOService(mock_db)
        
        # Execute & Verify
        with pytest.raises(ValueError, match="Invalid KYC status"):
            service.update_kyc_status(
                ngo_id="ngo-123",
                kyc_status="invalid_status",
                updated_by="admin-123"
            )
    
    def test_update_kyc_ngo_not_found_raises_error(self, mock_db, admin_user):
        """
        Test that updating KYC for non-existent NGO raises ValueError
        
        Requirements: BR-1.7
        """
        # Setup
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        service = AdminNGOService(mock_db)
        
        # Execute & Verify
        with pytest.raises(ValueError, match="NGO not found"):
            service.update_kyc_status(
                ngo_id="nonexistent",
                kyc_status="verified",
                updated_by="admin-123"
            )
    
    def test_update_kyc_logs_audit_trail(self, mock_db, admin_user, test_ngo):
        """
        Test that KYC update is logged in audit trail
        
        Requirements: BR-1.9
        """
        # Setup
        mock_db.query.return_value.filter.return_value.first.return_value = test_ngo
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        service = AdminNGOService(mock_db)
        
        # Mock audit service
        with patch.object(service.audit_service, 'log_action') as mock_log:
            # Execute
            service.update_kyc_status(
                ngo_id="ngo-123",
                kyc_status="verified",
                updated_by="admin-123",
                ip_address="192.168.1.1",
                user_agent="TestAgent"
            )
            
            # Verify audit log was called
            mock_log.assert_called_once()
            call_args = mock_log.call_args[1]
            assert call_args['admin_id'] == "admin-123"
            assert call_args['action'] == "update_kyc"
            assert call_args['entity_type'] == "ngo"
            assert call_args['entity_id'] == "ngo-123"
            assert call_args['ip_address'] == "192.168.1.1"


class TestKYCExpiryBackgroundJob:
    """Test KYC expiry check background job"""
    
    @patch('src.services.background_jobs.SessionLocal')
    @patch('src.services.email_service.EmailService')
    def test_job_expires_ngos_with_past_expiry_date(self, mock_email_service, mock_session_local):
        """
        Test that job marks NGOs as expired when kyc_expiry_date < today
        
        Requirements: BR-7.2, BR-7.5
        """
        # Setup
        mock_db = Mock(spec=Session)
        mock_session_local.return_value = mock_db
        
        # Create expired NGO
        expired_ngo = NGO(
            id="ngo-expired",
            registration_number="REG999",
            pan="ABCDE9999F",
            name="Expired NGO",
            city="Delhi",
            state="Delhi",
            phone_number="+919999999999",
            email="expired@ngo.com",
            causes=["Women_skill"],
            bank_account={"account_number": "9999999999", "ifsc": "SBIN0009999"},
            status=NGOStatus.APPROVED,
            kyc_status="verified",
            kyc_expiry_date=date.today() - timedelta(days=1),
            is_active=True
        )
        
        # Mock query for expired NGOs
        mock_query_expired = Mock()
        mock_query_expired.filter.return_value.all.return_value = [expired_ngo]
        
        # Mock query for reminder NGOs (empty)
        mock_query_reminder = Mock()
        mock_query_reminder.filter.return_value.all.return_value = []
        
        # Setup query to return different results for different filters
        mock_db.query.return_value = mock_query_expired
        
        def query_side_effect(model):
            if model == NGO:
                # First call returns expired query, second returns reminder query
                if not hasattr(query_side_effect, 'call_count'):
                    query_side_effect.call_count = 0
                query_side_effect.call_count += 1
                
                if query_side_effect.call_count == 1:
                    return mock_query_expired
                else:
                    return mock_query_reminder
            return Mock()
        
        mock_db.query.side_effect = query_side_effect
        mock_db.commit = Mock()
        
        # Mock email service
        mock_email_instance = Mock()
        mock_email_service.return_value = mock_email_instance
        
        # Execute
        check_kyc_expiry_job()
        
        # Verify
        assert expired_ngo.kyc_status == "expired"
        mock_db.commit.assert_called()
        mock_email_instance.send_kyc_expired_email.assert_called_once_with(
            "expired@ngo.com",
            "Expired NGO"
        )
    
    @patch('src.services.background_jobs.SessionLocal')
    @patch('src.services.email_service.EmailService')
    def test_job_sends_reminder_30_days_before_expiry(self, mock_email_service, mock_session_local):
        """
        Test that job sends reminder email 30 days before KYC expiry
        
        Requirements: BR-7.3
        """
        # Setup
        mock_db = Mock(spec=Session)
        mock_session_local.return_value = mock_db
        
        # Create NGO expiring in 30 days
        reminder_ngo = NGO(
            id="ngo-reminder",
            registration_number="REG888",
            pan="ABCDE8888F",
            name="Reminder NGO",
            city="Bangalore",
            state="Karnataka",
            phone_number="+918888888888",
            email="reminder@ngo.com",
            causes=["Children_education"],
            bank_account={"account_number": "8888888888", "ifsc": "SBIN0008888"},
            status=NGOStatus.APPROVED,
            kyc_status="verified",
            kyc_expiry_date=date.today() + timedelta(days=30),
            is_active=True
        )
        
        # Mock query for expired NGOs (empty)
        mock_query_expired = Mock()
        mock_query_expired.filter.return_value.all.return_value = []
        
        # Mock query for reminder NGOs
        mock_query_reminder = Mock()
        mock_query_reminder.filter.return_value.all.return_value = [reminder_ngo]
        
        def query_side_effect(model):
            if model == NGO:
                if not hasattr(query_side_effect, 'call_count'):
                    query_side_effect.call_count = 0
                query_side_effect.call_count += 1
                
                if query_side_effect.call_count == 1:
                    return mock_query_expired
                else:
                    return mock_query_reminder
            return Mock()
        
        mock_db.query.side_effect = query_side_effect
        
        # Mock email service
        mock_email_instance = Mock()
        mock_email_service.return_value = mock_email_instance
        
        # Execute
        check_kyc_expiry_job()
        
        # Verify
        mock_email_instance.send_kyc_expiry_reminder_email.assert_called_once_with(
            "reminder@ngo.com",
            "Reminder NGO",
            30
        )
    
    @patch('src.services.background_jobs.SessionLocal')
    @patch('src.services.email_service.EmailService')
    def test_job_handles_errors_gracefully(self, mock_email_service, mock_session_local):
        """
        Test that job continues processing even if one NGO fails
        
        Requirements: BR-7
        """
        # Setup
        mock_db = Mock(spec=Session)
        mock_session_local.return_value = mock_db
        
        # Create two expired NGOs
        ngo1 = NGO(
            id="ngo-1",
            registration_number="REG001",
            pan="ABCDE0001F",
            name="NGO 1",
            city="Mumbai",
            state="Maharashtra",
            phone_number="+911111111111",
            email="ngo1@test.com",
            causes=["Women_skill"],
            bank_account={"account_number": "1111111111", "ifsc": "SBIN0001111"},
            status=NGOStatus.APPROVED,
            kyc_status="verified",
            kyc_expiry_date=date.today() - timedelta(days=1),
            is_active=True
        )
        
        ngo2 = NGO(
            id="ngo-2",
            registration_number="REG002",
            pan="ABCDE0002F",
            name="NGO 2",
            city="Delhi",
            state="Delhi",
            phone_number="+912222222222",
            email="ngo2@test.com",
            causes=["Children_education"],
            bank_account={"account_number": "2222222222", "ifsc": "SBIN0002222"},
            status=NGOStatus.APPROVED,
            kyc_status="verified",
            kyc_expiry_date=date.today() - timedelta(days=1),
            is_active=True
        )
        
        # Mock query
        mock_query_expired = Mock()
        mock_query_expired.filter.return_value.all.return_value = [ngo1, ngo2]
        
        mock_query_reminder = Mock()
        mock_query_reminder.filter.return_value.all.return_value = []
        
        def query_side_effect(model):
            if model == NGO:
                if not hasattr(query_side_effect, 'call_count'):
                    query_side_effect.call_count = 0
                query_side_effect.call_count += 1
                
                if query_side_effect.call_count == 1:
                    return mock_query_expired
                else:
                    return mock_query_reminder
            return Mock()
        
        mock_db.query.side_effect = query_side_effect
        
        # Mock commit to fail for first NGO
        call_count = [0]
        def commit_side_effect():
            call_count[0] += 1
            if call_count[0] == 1:
                raise Exception("Database error")
        
        mock_db.commit.side_effect = commit_side_effect
        mock_db.rollback = Mock()
        
        # Mock email service
        mock_email_instance = Mock()
        mock_email_service.return_value = mock_email_instance
        
        # Execute - should not raise exception
        check_kyc_expiry_job()
        
        # Verify rollback was called for failed NGO
        mock_db.rollback.assert_called()


class TestKYCEmailNotifications:
    """Test KYC email notifications"""
    
    @patch('src.services.email_service.smtplib.SMTP')
    def test_send_kyc_verified_email(self, mock_smtp):
        """
        Test KYC verified email is sent correctly
        
        Requirements: BR-7.4
        """
        from src.services.email_service import EmailService
        
        # Setup
        email_service = EmailService()
        email_service.smtp_user = "test@sevapath.com"
        email_service.smtp_password = "password"
        
        # Execute
        result = email_service.send_kyc_verified_email("ngo@test.com", "Test NGO")
        
        # Verify
        assert result is True
    
    @patch('src.services.email_service.smtplib.SMTP')
    def test_send_kyc_expiry_reminder_email(self, mock_smtp):
        """
        Test KYC expiry reminder email is sent correctly
        
        Requirements: BR-7.3
        """
        from src.services.email_service import EmailService
        
        # Setup
        email_service = EmailService()
        email_service.smtp_user = "test@sevapath.com"
        email_service.smtp_password = "password"
        
        # Execute
        result = email_service.send_kyc_expiry_reminder_email(
            "ngo@test.com",
            "Test NGO",
            30
        )
        
        # Verify
        assert result is True
    
    @patch('src.services.email_service.smtplib.SMTP')
    def test_send_kyc_expired_email(self, mock_smtp):
        """
        Test KYC expired email is sent correctly
        
        Requirements: BR-7.5
        """
        from src.services.email_service import EmailService
        
        # Setup
        email_service = EmailService()
        email_service.smtp_user = "test@sevapath.com"
        email_service.smtp_password = "password"
        
        # Execute
        result = email_service.send_kyc_expired_email("ngo@test.com", "Test NGO")
        
        # Verify
        assert result is True

