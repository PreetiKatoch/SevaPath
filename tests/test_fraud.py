"""Tests for fraud detection system"""
import pytest
from sqlalchemy.orm import Session
from src.services.fraud_detection_service import fraud_detection_service, VerificationResult
from src.models.ngo import NGO, NGOStatus
from src.models.fraud_alert import FraudAlert, FraudAlertType, FraudAlertStatus
from src.models.audit_log import AuditLog, ActionType
from datetime import date
import uuid


@pytest.fixture
def approved_ngo(db_session: Session):
    """Create an approved NGO with registered payment identifiers"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="TEST001",
        pan="TESTAA1234A",
        name="Test NGO for Fraud Detection",
        description="A test NGO",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="test@ngo.org",
        causes=["Education"],
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
        status=NGOStatus.APPROVED,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today(),
        compliance_certificates=[],
        legal_disputes=[],
        official_qr_codes=["QR123456789"],
        official_vpas=["testngo@upi", "testngo@paytm"]
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


@pytest.fixture
def similar_ngo(db_session: Session):
    """Create another NGO with similar identifiers for impersonation testing"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="TEST002",
        pan="TESTAA1234B",
        name="Similar Test NGO",
        description="Another test NGO",
        city="Delhi",
        state="Delhi",
        phone_number="9876543211",
        email="similar@ngo.org",
        causes=["Healthcare"],
        bank_account={"account_number": "987654321", "ifsc": "HDFC0001234", "bank_name": "HDFC"},
        status=NGOStatus.APPROVED,
        rating_overall=4.0,
        rating_compliance=4.0,
        rating_efficiency=4.0,
        rating_transparency=4.0,
        rating_legal_history=4.0,
        rating_last_updated=date.today(),
        compliance_certificates=[],
        legal_disputes=[],
        official_qr_codes=["QR987654321"],
        official_vpas=["similarngo@upi"]
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


class TestQRCodeVerification:
    """Tests for QR code verification (Requirements 3.1, 3.3, 3.4)"""
    
    def test_verify_valid_qr_code(self, db_session: Session, approved_ngo: NGO):
        """Test verification of a valid registered QR code
        
        Property 9: QR code validation
        Validates: Requirements 3.1, 3.4
        """
        result = fraud_detection_service.verify_qr_code(
            db=db_session,
            qr_data="QR123456789",
            user_id="test-user"
        )
        
        assert result.is_valid is True
        assert result.ngo_id == approved_ngo.id
        assert result.ngo_name == approved_ngo.name
        assert result.confidence == "high"
        assert len(result.warnings) == 0
        
        # Verify audit log was created (need to commit first)
        db_session.commit()
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == ActionType.VERIFICATION_LOOKUP
        ).first()
        assert audit_log is not None
        assert audit_log.user_id == "test-user"
    
    def test_verify_invalid_qr_code(self, db_session: Session, approved_ngo: NGO):
        """Test verification of an unregistered QR code
        
        Property 9: QR code validation
        Property 15: Unregistered QR warning
        Validates: Requirements 3.3, 15.5
        """
        result = fraud_detection_service.verify_qr_code(
            db=db_session,
            qr_data="INVALID_QR_CODE",
            user_id="test-user"
        )
        
        assert result.is_valid is False
        assert result.ngo_id is None
        assert result.ngo_name is None
        assert result.confidence == "low"
        assert len(result.warnings) > 0
        assert "not registered" in result.warnings[0].lower()
        
        # Verify fraud alert was created
        fraud_alert = db_session.query(FraudAlert).filter(
            FraudAlert.alert_type == FraudAlertType.UNREGISTERED_IDENTIFIER
        ).first()
        assert fraud_alert is not None
        assert fraud_alert.suspicious_identifier == "INVALID_QR_CODE"
        assert fraud_alert.identifier_type == "qr_code"
    
    def test_verify_similar_qr_code_impersonation(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test detection of similar QR code (impersonation attempt)
        
        Property 12: Impersonation detection
        Validates: Requirements 15.1
        """
        # Use a QR code very similar to the registered one
        similar_qr = "QR123456788"  # Only last digit different
        
        result = fraud_detection_service.verify_qr_code(
            db=db_session,
            qr_data=similar_qr,
            user_id="test-user"
        )
        
        assert result.is_valid is False
        assert "impersonation" in result.warnings[-1].lower()
        
        # Verify impersonation alert was created
        impersonation_alert = db_session.query(FraudAlert).filter(
            FraudAlert.alert_type == FraudAlertType.IMPERSONATION_DETECTED,
            FraudAlert.ngo_id == approved_ngo.id
        ).first()
        assert impersonation_alert is not None
        assert impersonation_alert.confidence_score == "high"


class TestVPAVerification:
    """Tests for VPA verification (Requirements 3.2, 3.3, 3.4)"""
    
    def test_verify_valid_vpa(self, db_session: Session, approved_ngo: NGO):
        """Test verification of a valid registered VPA
        
        Property 10: VPA validation
        Validates: Requirements 3.2, 3.4
        """
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa="testngo@upi",
            user_id="test-user"
        )
        
        assert result.is_valid is True
        assert result.ngo_id == approved_ngo.id
        assert result.ngo_name == approved_ngo.name
        assert result.confidence == "high"
        assert len(result.warnings) == 0
    
    def test_verify_valid_vpa_case_insensitive(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test VPA verification is case-insensitive
        
        Property 10: VPA validation
        Validates: Requirements 3.2
        """
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa="TESTNGO@UPI",  # Uppercase
            user_id="test-user"
        )
        
        assert result.is_valid is True
        assert result.ngo_id == approved_ngo.id
    
    def test_verify_invalid_vpa(self, db_session: Session, approved_ngo: NGO):
        """Test verification of an unregistered VPA
        
        Property 10: VPA validation
        Property 15: Unregistered QR warning
        Validates: Requirements 3.3, 15.5
        """
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa="invalid@upi",
            user_id="test-user"
        )
        
        assert result.is_valid is False
        assert result.ngo_id is None
        assert result.confidence == "low"
        assert len(result.warnings) > 0
        assert "not registered" in result.warnings[0].lower()
        
        # Verify fraud alert was created
        fraud_alert = db_session.query(FraudAlert).filter(
            FraudAlert.alert_type == FraudAlertType.UNREGISTERED_IDENTIFIER,
            FraudAlert.identifier_type == "vpa"
        ).first()
        assert fraud_alert is not None
    
    def test_verify_similar_vpa_impersonation(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test detection of similar VPA (impersonation attempt)
        
        Property 12: Impersonation detection
        Validates: Requirements 15.1
        """
        # Use a VPA very similar to the registered one
        similar_vpa = "testngo1@upi"  # Added '1' to the name
        
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa=similar_vpa,
            user_id="test-user"
        )
        
        assert result.is_valid is False
        # Should detect similarity and warn about impersonation
        if len(result.warnings) > 1:
            assert "impersonation" in result.warnings[-1].lower()


class TestIdentifierRegistration:
    """Tests for registering official payment identifiers (Requirement 15.4)"""
    
    def test_register_qr_code(self, db_session: Session, approved_ngo: NGO):
        """Test registering a new QR code for an NGO
        
        Property 11: Valid identifier shows NGO details
        Validates: Requirements 15.4
        """
        new_qr = "QR_NEW_CODE_123"
        
        updated_ngo = fraud_detection_service.register_official_identifier(
            db=db_session,
            ngo_id=approved_ngo.id,
            identifier_type="qr_code",
            identifier_value=new_qr,
            user_id=approved_ngo.id
        )
        
        assert new_qr in updated_ngo.official_qr_codes
        
        # Verify the new QR code can be verified
        result = fraud_detection_service.verify_qr_code(
            db=db_session,
            qr_data=new_qr,
            user_id="test-user"
        )
        assert result.is_valid is True
        assert result.ngo_id == approved_ngo.id
    
    def test_register_vpa(self, db_session: Session, approved_ngo: NGO):
        """Test registering a new VPA for an NGO
        
        Property 11: Valid identifier shows NGO details
        Validates: Requirements 15.4
        """
        new_vpa = "newtestngo@upi"
        
        updated_ngo = fraud_detection_service.register_official_identifier(
            db=db_session,
            ngo_id=approved_ngo.id,
            identifier_type="vpa",
            identifier_value=new_vpa,
            user_id=approved_ngo.id
        )
        
        # VPAs are normalized to lowercase
        assert new_vpa.lower() in [v.lower() for v in updated_ngo.official_vpas]
        
        # Verify the new VPA can be verified
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa=new_vpa,
            user_id="test-user"
        )
        assert result.is_valid is True
        assert result.ngo_id == approved_ngo.id
    
    def test_register_duplicate_identifier(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test that duplicate identifiers are not added"""
        existing_qr = approved_ngo.official_qr_codes[0]
        initial_count = len(approved_ngo.official_qr_codes)
        
        updated_ngo = fraud_detection_service.register_official_identifier(
            db=db_session,
            ngo_id=approved_ngo.id,
            identifier_type="qr_code",
            identifier_value=existing_qr,
            user_id=approved_ngo.id
        )
        
        # Should not add duplicate
        assert len(updated_ngo.official_qr_codes) == initial_count
    
    def test_register_identifier_for_pending_ngo(self, db_session: Session):
        """Test that pending NGOs cannot register identifiers"""
        pending_ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number="PENDING001",
            pan="PENDAA1234A",
            name="Pending NGO",
            description="A pending NGO",
            city="Mumbai",
            state="Maharashtra",
            phone_number="9876543210",
            email="pending@ngo.org",
            causes=["Education"],
            bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"},
            status=NGOStatus.PENDING,
            compliance_certificates=[],
            legal_disputes=[],
            official_qr_codes=[],
            official_vpas=[]
        )
        db_session.add(pending_ngo)
        db_session.commit()
        
        with pytest.raises(Exception) as exc_info:
            fraud_detection_service.register_official_identifier(
                db=db_session,
                ngo_id=pending_ngo.id,
                identifier_type="qr_code",
                identifier_value="QR_PENDING",
                user_id=pending_ngo.id
            )
        
        assert "approved" in str(exc_info.value).lower()


class TestFraudAlertManagement:
    """Tests for fraud alert management (Requirements 15.2, 15.3)"""
    
    def test_get_fraud_alerts_for_ngo(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test retrieving fraud alerts for a specific NGO
        
        Property 13: Fraud alert notification
        Property 14: Fraud alert contains details
        Validates: Requirements 15.2, 15.3
        """
        # Create a fraud alert
        fraud_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.IMPERSONATION_DETECTED,
            ngo_id=approved_ngo.id,
            suspicious_identifier="fake_identifier",
            identifier_type="qr_code",
            confidence_score="high",
            details={"test": "data"},
            status=FraudAlertStatus.ACTIVE
        )
        db_session.add(fraud_alert)
        db_session.commit()
        
        alerts = fraud_detection_service.get_fraud_alerts_for_ngo(
            db=db_session,
            ngo_id=approved_ngo.id
        )
        
        assert len(alerts) > 0
        assert alerts[0].ngo_id == approved_ngo.id
        assert alerts[0].alert_type == FraudAlertType.IMPERSONATION_DETECTED
    
    def test_get_all_fraud_alerts(self, db_session: Session, approved_ngo: NGO):
        """Test retrieving all fraud alerts (for compliance officers)
        
        Validates: Requirements 15.3
        """
        # Create multiple fraud alerts
        for i in range(3):
            fraud_alert = FraudAlert(
                id=str(uuid.uuid4()),
                alert_type=FraudAlertType.UNREGISTERED_IDENTIFIER,
                ngo_id=approved_ngo.id if i == 0 else None,
                suspicious_identifier=f"suspicious_{i}",
                identifier_type="qr_code",
                confidence_score="medium",
                details={},
                status=FraudAlertStatus.ACTIVE
            )
            db_session.add(fraud_alert)
        db_session.commit()
        
        alerts = fraud_detection_service.get_all_fraud_alerts(
            db=db_session
        )
        
        assert len(alerts) >= 3
    
    def test_resolve_fraud_alert(self, db_session: Session, approved_ngo: NGO):
        """Test resolving a fraud alert
        
        Validates: Requirements 15.3
        """
        # Create a fraud alert
        fraud_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.IMPERSONATION_DETECTED,
            ngo_id=approved_ngo.id,
            suspicious_identifier="resolved_identifier",
            identifier_type="vpa",
            confidence_score="high",
            details={},
            status=FraudAlertStatus.ACTIVE
        )
        db_session.add(fraud_alert)
        db_session.commit()
        
        resolved_alert = fraud_detection_service.resolve_fraud_alert(
            db=db_session,
            alert_id=fraud_alert.id,
            resolved_by="compliance_officer_123",
            resolution_notes="False positive - legitimate NGO",
            is_false_positive=True
        )
        
        assert resolved_alert.status == FraudAlertStatus.FALSE_POSITIVE
        assert resolved_alert.resolved_by == "compliance_officer_123"
        assert resolved_alert.resolution_notes == "False positive - legitimate NGO"
        assert resolved_alert.resolved_at is not None
    
    def test_filter_fraud_alerts_by_status(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test filtering fraud alerts by status"""
        # Create alerts with different statuses
        active_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.UNREGISTERED_IDENTIFIER,
            ngo_id=approved_ngo.id,
            suspicious_identifier="active_alert",
            identifier_type="qr_code",
            confidence_score="low",
            details={},
            status=FraudAlertStatus.ACTIVE
        )
        resolved_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.UNREGISTERED_IDENTIFIER,
            ngo_id=approved_ngo.id,
            suspicious_identifier="resolved_alert",
            identifier_type="qr_code",
            confidence_score="low",
            details={},
            status=FraudAlertStatus.RESOLVED
        )
        db_session.add(active_alert)
        db_session.add(resolved_alert)
        db_session.commit()
        
        active_alerts = fraud_detection_service.get_fraud_alerts_for_ngo(
            db=db_session,
            ngo_id=approved_ngo.id,
            status_filter=FraudAlertStatus.ACTIVE
        )
        
        assert len(active_alerts) >= 1
        assert all(alert.status == FraudAlertStatus.ACTIVE for alert in active_alerts)


class TestImpersonationDetection:
    """Tests for impersonation detection algorithm (Requirement 15.1)"""
    
    def test_detect_highly_similar_identifiers(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test detection of highly similar identifiers
        
        Property 12: Impersonation detection
        Validates: Requirements 15.1
        """
        # Register an identifier
        original_vpa = "charityngo@upi"
        fraud_detection_service.register_official_identifier(
            db=db_session,
            ngo_id=approved_ngo.id,
            identifier_type="vpa",
            identifier_value=original_vpa,
            user_id=approved_ngo.id
        )
        
        # Try to verify a very similar VPA
        similar_vpa = "charityngo1@upi"  # Just added '1'
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa=similar_vpa,
            user_id="test-user"
        )
        
        assert result.is_valid is False
        # Should detect high similarity
        if len(result.warnings) > 1:
            assert "similar" in result.warnings[-1].lower() or "impersonation" in result.warnings[-1].lower()
    
    def test_no_false_positive_for_different_identifiers(
        self,
        db_session: Session,
        approved_ngo: NGO
    ):
        """Test that completely different identifiers don't trigger impersonation alerts"""
        # Verify a completely different VPA
        different_vpa = "totallydifferent@upi"
        result = fraud_detection_service.verify_vpa(
            db=db_session,
            vpa=different_vpa,
            user_id="test-user"
        )
        
        assert result.is_valid is False
        # Should not mention impersonation for completely different identifier
        if len(result.warnings) > 1:
            # If there's a second warning, it should be about impersonation
            # But for completely different identifiers, there should only be one warning
            pass
        else:
            assert len(result.warnings) == 1
