"""NGO Remedy Mapping model for admin-controlled NGO-to-remedy mappings"""
from sqlalchemy import Column, String, Boolean, TIMESTAMP, ForeignKey, CheckConstraint, UniqueConstraint, Text
from sqlalchemy.orm import relationship
from src.database import Base
from datetime import datetime


class NGORemedyMapping(Base):
    """
    NGO Remedy Mapping entity for admin-controlled mappings between NGOs and remedies
    Requirements: BR-1.6
    """
    __tablename__ = "ngo_remedy_mappings"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign keys
    ngo_id = Column(String(36), ForeignKey('ngos.id', ondelete='CASCADE'), nullable=False, index=True)
    remedy_id = Column(String(36), ForeignKey('remedies.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Mapping metadata
    status = Column(String(20), default='approved', nullable=False)
    mapped_by = Column(String(36), ForeignKey('admin_users.id'), nullable=True)
    mapped_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    mapping_reason = Column(Text, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    ngo = relationship("NGO", foreign_keys=[ngo_id])
    remedy = relationship("Remedy", foreign_keys=[remedy_id])
    mapper = relationship("AdminUser", foreign_keys=[mapped_by])
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('ngo_id', 'remedy_id', name='uq_ngo_remedy_mapping'),
        CheckConstraint(
            "status IN ('approved', 'pending', 'rejected')",
            name='ck_mapping_status'
        ),
    )
    
    def __repr__(self):
        return f"<NGORemedyMapping(id={self.id}, ngo_id={self.ngo_id}, remedy_id={self.remedy_id})>"
    
    def to_dict(self):
        """Convert mapping to dictionary for API responses"""
        return {
            'id': self.id,
            'ngo_id': self.ngo_id,
            'remedy_id': self.remedy_id,
            'status': self.status,
            'mapped_by': self.mapped_by,
            'mapped_at': self.mapped_at.isoformat() if self.mapped_at else None,
            'mapping_reason': self.mapping_reason,
            'is_active': self.is_active
        }
