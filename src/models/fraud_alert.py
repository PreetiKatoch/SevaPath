"""Fraud alert model for tracking fraud detection events"""
from sqlalchemy import Column, String, Enum as SQLEnum, JSON, DateTime, Boolean
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum
from datetime import datetime


class FraudAlertType(str, enum.Enum):
    """Types of fraud alerts"""
    INVALID_QR_CODE = "invalid_qr_code"
    INVALID_VPA = "invalid_vpa"
    IMPERSONATION_DETECTED = "impersonation_detected"
    UNREGISTERED_IDENTIFIER = "unregistered_identifier"
    SUSPICIOUS_SIMILARITY = "suspicious_similarity"


class FraudAlertStatus(str, enum.Enum):
    """Status of fraud alert"""
    ACTIVE = "active"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class FraudAlert(Base, TimestampMixin):
    """Fraud alert entity for tracking fraud detection events"""
    
    __tablename__ = "fraud_alerts"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Alert type
    alert_type = Column(SQLEnum(FraudAlertType, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    
    # Affected NGO (if applicable)
    ngo_id = Column(String(36), nullable=True, index=True)
    
    # Suspicious identifier
    suspicious_identifier = Column(String(500), nullable=False)
    identifier_type = Column(String(50), nullable=False)  # qr_code, vpa, domain
    
    # Detection details
    confidence_score = Column(String(20), nullable=False)  # low, medium, high
    details = Column(JSON, default=dict)
    
    # Similar to (for impersonation)
    similar_to_ngo_id = Column(String(36), nullable=True)
    similar_to_identifier = Column(String(500), nullable=True)
    
    # Status
    status = Column(SQLEnum(FraudAlertStatus, values_callable=lambda x: [e.value for e in x]), default=FraudAlertStatus.ACTIVE, nullable=False, index=True)
    
    # Notification tracking
    notification_sent = Column(Boolean, default=False)
    notification_sent_at = Column(DateTime, nullable=True)
    
    # Resolution
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(36), nullable=True)
    resolution_notes = Column(String(2000), nullable=True)
    
    def __repr__(self):
        return f"<FraudAlert(id={self.id}, type={self.alert_type}, status={self.status})>"
