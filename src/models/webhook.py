"""Webhook model for real-time donation notifications"""
from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum


class WebhookEvent(str, enum.Enum):
    """Types of webhook events"""
    DONATION_CREATED = "donation.created"
    DONATION_COMPLETED = "donation.completed"
    DONATION_FAILED = "donation.failed"
    DONATION_REFUNDED = "donation.refunded"
    RECURRING_PAYMENT_PROCESSED = "recurring_payment.processed"
    RECURRING_PAYMENT_FAILED = "recurring_payment.failed"


class WebhookStatus(str, enum.Enum):
    """Webhook delivery status"""
    PENDING = "pending"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETRYING = "retrying"


class Webhook(Base, TimestampMixin):
    """Webhook configuration for NGO"""
    
    __tablename__ = "webhooks"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key to NGO
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # Webhook details
    url = Column(String(500), nullable=False)
    secret = Column(String(255), nullable=False)  # For HMAC signature verification
    
    # Events to subscribe to
    events = Column(JSON, nullable=False)  # List of WebhookEvent values
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Retry configuration
    max_retries = Column(Integer, default=3, nullable=False)
    retry_delay_seconds = Column(Integer, default=60, nullable=False)
    
    # Statistics
    total_deliveries = Column(Integer, default=0, nullable=False)
    failed_deliveries = Column(Integer, default=0, nullable=False)
    
    # Relationships
    ngo = relationship("NGO", backref="webhooks")
    
    def __repr__(self):
        return f"<Webhook(id={self.id}, ngo_id={self.ngo_id}, url={self.url})>"


class WebhookDelivery(Base, TimestampMixin):
    """Webhook delivery attempt log"""
    
    __tablename__ = "webhook_deliveries"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign keys
    webhook_id = Column(String(36), ForeignKey("webhooks.id"), nullable=False, index=True)
    
    # Event details
    event_type = Column(SQLEnum(WebhookEvent, values_callable=lambda x: [e.value for e in x]), nullable=False)
    payload = Column(JSON, nullable=False)
    
    # Delivery details
    status = Column(SQLEnum(WebhookStatus, values_callable=lambda x: [e.value for e in x]), default=WebhookStatus.PENDING, nullable=False)
    attempt_count = Column(Integer, default=0, nullable=False)
    
    # Response details
    response_status_code = Column(Integer)
    response_body = Column(String(2000))
    error_message = Column(String(1000))
    
    # Relationships
    webhook = relationship("Webhook", backref="deliveries")
    
    def __repr__(self):
        return f"<WebhookDelivery(id={self.id}, event_type={self.event_type}, status={self.status})>"
