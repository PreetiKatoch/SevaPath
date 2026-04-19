"""NGO Cause model for admin-controlled cause definitions"""
from sqlalchemy import Column, String, Text, Integer, Boolean, TIMESTAMP
from src.database import Base
from datetime import datetime


class NGOCause(Base):
    """
    NGO Cause entity for admin-controlled cause definitions
    Requirements: BR-1.3
    """
    __tablename__ = "ngo_causes"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Cause definition
    cause_code = Column(String(50), unique=True, nullable=False, index=True)
    display_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Display settings
    is_active = Column(Boolean, default=True, nullable=False)
    display_order = Column(Integer, default=1, nullable=False)
    
    # Audit fields
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<NGOCause(id={self.id}, cause_code={self.cause_code}, display_name={self.display_name})>"
    
    def to_dict(self):
        """Convert cause to dictionary for API responses"""
        return {
            'id': self.id,
            'cause_code': self.cause_code,
            'display_name': self.display_name,
            'description': self.description,
            'is_active': self.is_active,
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
