"""Admin Audit Log Model"""
from sqlalchemy import Column, String, Text, TIMESTAMP, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from src.database import Base


class AdminAuditLog(Base):
    """
    Admin Audit Log model for tracking all admin actions
    Requirements: BR-1.9
    """
    __tablename__ = 'admin_audit_log'
    
    id = Column(String(36), primary_key=True)
    admin_id = Column(String(36), ForeignKey('admin_users.id'), nullable=True)
    action = Column(String(50), nullable=False)  # create, update, delete, approve, reject, map, unmap
    entity_type = Column(String(50), nullable=False)  # remedy, ngo, cause, mapping, donor
    entity_id = Column(String(36), nullable=False)
    old_value = Column(JSON, nullable=True)  # Use JSON instead of JSONB for SQLite compatibility
    new_value = Column(JSON, nullable=True)  # Use JSON instead of JSONB for SQLite compatibility
    reason = Column(Text, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    # Relationships
    admin = relationship("AdminUser", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AdminAuditLog(id={self.id}, action={self.action}, entity_type={self.entity_type})>"
