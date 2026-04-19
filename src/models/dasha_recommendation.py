"""Dasha recommendation model for Vedic astrology-based donation suggestions"""
from sqlalchemy import Column, String, Float, ForeignKey, Boolean, Integer, JSON, DateTime
from sqlalchemy.orm import relationship
from src.database import Base
from datetime import datetime


class DashaRecommendation(Base):
    """Dasha-based donation recommendation entity"""
    
    __tablename__ = "dasha_recommendations"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key
    donor_id = Column(String(36), ForeignKey("donors.id"), nullable=False, index=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id"), nullable=True, index=True)
    
    # Dasha periods
    mahadasha_planet = Column(String(50), nullable=False, index=True)
    antardasha_planet = Column(String(50), nullable=True, index=True)
    
    # Remedy item details
    remedy_item_name = Column(String(200), nullable=False)
    remedy_item_quantity = Column(String(100), nullable=True)
    remedy_item_unit = Column(String(50), nullable=True)
    
    # Equivalent amount
    equivalent_amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    
    # Recommendation details
    recommended_cause = Column(String(100), nullable=True)
    description = Column(String(2000), nullable=True)
    
    # Auspicious dates (stored as JSON array)
    auspicious_dates = Column(JSON, default=list)
    
    # Priority and status
    priority = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Expiry
    expires_at = Column(DateTime, nullable=True)
    
    # Relationships
    donor = relationship("Donor", back_populates="dasha_recommendations")
    family_member = relationship("FamilyMember", back_populates="dasha_recommendations")
    
    def __repr__(self):
        return f"<DashaRecommendation(id={self.id}, donor_id={self.donor_id}, mahadasha={self.mahadasha_planet})>"

