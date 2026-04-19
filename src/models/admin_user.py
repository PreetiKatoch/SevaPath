"""Admin user model for admin portal authentication"""
from sqlalchemy import Column, String, Boolean, TIMESTAMP
from sqlalchemy.orm import relationship
from src.database import Base
from datetime import datetime


class AdminUser(Base):
    """Admin user entity for admin portal access"""
    
    __tablename__ = "admin_users"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Authentication
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Profile
    email = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default='super_admin')
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    last_login = Column(TIMESTAMP, nullable=True)
    
    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.now, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # Relationships
    audit_logs = relationship("AdminAuditLog", back_populates="admin")
    
    def __repr__(self):
        return f"<AdminUser(id={self.id}, username={self.username}, role={self.role})>"
