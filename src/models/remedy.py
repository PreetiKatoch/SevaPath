"""Remedy model for admin-controlled remedy definitions"""
from sqlalchemy import Column, String, Numeric, Integer, Boolean, TIMESTAMP, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from src.database import Base
from datetime import datetime


class Remedy(Base):
    """
    Remedy entity for admin-controlled remedy definitions
    Requirements: BR-1.2
    """
    __tablename__ = "remedies"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Remedy definition
    planet = Column(String(50), nullable=False, index=True)  # One of 9 Navagraha
    item = Column(String(100), nullable=False)
    quantity = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    recipient_type = Column(String(100), nullable=True)  # Optional: "widows", "women", "children"
    
    # Pricing and priority
    base_price_inr = Column(Numeric(10, 2), nullable=False)
    priority = Column(Integer, default=1, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Audit fields
    created_by = Column(String(36), ForeignKey('admin_users.id'), nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    creator = relationship("AdminUser", foreign_keys=[created_by])
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('planet', 'item', 'quantity', 'unit', name='uq_remedy_definition'),
        CheckConstraint(
            "planet IN ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu')",
            name='ck_remedy_planet'
        ),
        CheckConstraint('base_price_inr > 0', name='ck_remedy_price'),
        CheckConstraint('priority BETWEEN 1 AND 99', name='ck_remedy_priority'),
    )
    
    def __repr__(self):
        return f"<Remedy(id={self.id}, planet={self.planet}, item={self.item})>"
    
    def to_dict(self):
        """Convert remedy to dictionary for API responses"""
        return {
            'id': self.id,
            'planet': self.planet,
            'item': self.item,
            'quantity': self.quantity,
            'unit': self.unit,
            'recipient_type': self.recipient_type,
            'base_price_inr': float(self.base_price_inr) if self.base_price_inr else None,
            'priority': self.priority,
            'is_active': self.is_active,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
