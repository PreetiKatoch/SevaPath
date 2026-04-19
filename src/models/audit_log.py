"""Audit log model for compliance tracking"""
from sqlalchemy import Column, String, Enum as SQLEnum, JSON, DateTime
from src.database import Base
import enum
from datetime import datetime


class ActionType(str, enum.Enum):
    """Types of auditable actions"""
    VERIFICATION_LOOKUP = "verification_lookup"
    CONSENT_CAPTURE = "consent_capture"
    RECEIPT_ISSUANCE = "receipt_issuance"
    DATA_ACCESS = "data_access"
    PAYMENT_PROCESSED = "payment_processed"
    NGO_APPROVED = "ngo_approved"
    NGO_REJECTED = "ngo_rejected"
    NGO_REGISTERED = "ngo_registered"
    NGO_UPDATED = "ngo_updated"
    NGO_VERIFIED = "ngo_verified"
    NGO_SUSPENDED = "ngo_suspended"
    EXCEPTION_CREATED = "exception_created"
    EXCEPTION_RESOLVED = "exception_resolved"
    DONOR_REGISTERED = "donor_registered"
    DONOR_LOGIN = "donor_login"
    DONOR_LOGOUT = "donor_logout"
    PASSWORD_RESET = "password_reset"
    PRIVACY_SETTINGS_UPDATED = "privacy_settings_updated"
    CAMPAIGN_CREATED = "campaign_created"
    CAMPAIGN_UPDATED = "campaign_updated"
    CAMPAIGN_CLOSED = "campaign_closed"
    CAMPAIGN_NOTIFICATION_SENT = "campaign_notification_sent"
    FRAUD_ALERT_GENERATED = "fraud_alert_generated"
    DISPUTE_CREATED = "dispute_created"
    DISPUTE_RESOLVED = "dispute_resolved"
    UNAUTHORIZED_ACCESS_ATTEMPT = "unauthorized_access_attempt"
    FAMILY_MEMBER_CREATED = "family_member_created"
    FAMILY_MEMBER_UPDATED = "family_member_updated"
    FAMILY_MEMBER_DELETED = "family_member_deleted"
    FAMILY_MEMBER_ACCESS_DENIED = "family_member_access_denied"


class UserRole(str, enum.Enum):
    """User roles in the system"""
    DONOR = "donor"
    NGO = "ngo"
    NGO_ADMIN = "ngo_admin"
    COMPLIANCE_OFFICER = "compliance_officer"
    SYSTEM_ADMIN = "system_admin"
    SYSTEM = "system"


class AuditLog(Base):
    """Audit log entity for compliance and security tracking"""
    
    __tablename__ = "audit_logs"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Action details
    action_type = Column(SQLEnum(ActionType, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    
    # User information
    user_id = Column(String(36), nullable=True, index=True)
    user_role = Column(SQLEnum(UserRole, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    
    # Resource information
    resource_type = Column(String(50), nullable=True, index=True)
    resource_id = Column(String(100), nullable=True, index=True)  # Increased to 100 to accommodate session tokens
    
    # Additional details (stored as JSON for flexibility)
    details = Column(JSON, default=dict)
    
    # Network information
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    
    # Timestamp (immutable)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action_type={self.action_type}, timestamp={self.timestamp})>"
