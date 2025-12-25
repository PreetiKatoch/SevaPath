"""NGO Dasha tag model for Vedic astrology-based NGO categorization"""
from sqlalchemy import Column, String, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin


class NGODashaTag(Base, TimestampMixin):
    """NGO Dasha tag entity for tagging NGOs with planetary remedies they support"""
    
    __tablename__ = "ngo_dasha_tags"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # Planet name
    planet = Column(String(50), nullable=False, index=True)
    
    # Remedy types supported (stored as JSON array)
    # Example: ["food_grains", "clothing", "education_materials"]
    remedy_types = Column(JSON, default=list)
    
    # Relationships
    ngo = relationship("NGO", backref="dasha_tags")
    
    # Composite index for efficient lookups
    __table_args__ = (
        Index('idx_ngo_planet', 'ngo_id', 'planet'),
    )
    
    def __repr__(self):
        return f"<NGODashaTag(id={self.id}, ngo_id={self.ngo_id}, planet={self.planet})>"
