"""API Key model for NGO API integration"""
from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Date
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
from datetime import datetime


class APIKey(Base, TimestampMixin):
    """API Key for NGO external integrations"""
    
    __tablename__ = "api_keys"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key to NGO
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # API key details
    key_hash = Column(String(255), nullable=False, unique=True, index=True)
    key_prefix = Column(String(20), nullable=False)  # First few chars for identification
    name = Column(String(100), nullable=False)  # Friendly name for the key
    description = Column(String(500))
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Rate limiting
    rate_limit_per_minute = Column(Integer, default=60, nullable=False)
    rate_limit_per_hour = Column(Integer, default=1000, nullable=False)
    
    # Usage tracking
    last_used_at = Column(Date)
    total_requests = Column(Integer, default=0, nullable=False)
    
    # Expiration
    expires_at = Column(Date, nullable=True)
    
    # Relationships
    ngo = relationship("NGO", backref="api_keys")
    
    def __repr__(self):
        return f"<APIKey(id={self.id}, ngo_id={self.ngo_id}, name={self.name})>"
    
    def is_expired(self) -> bool:
        """Check if the API key is expired"""
        if self.expires_at is None:
            return False
        return datetime.utcnow().date() > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if the API key is valid (active and not expired)"""
        return self.is_active and not self.is_expired()
