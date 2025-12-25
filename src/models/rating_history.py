"""Rating history model for tracking NGO rating changes over time"""
from sqlalchemy import Column, String, Float, Date, ForeignKey, JSON
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin


class RatingHistory(Base, TimestampMixin):
    """Rating history entity for tracking rating changes"""
    
    __tablename__ = "rating_history"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key to NGO
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # Rating components
    overall = Column(Float, nullable=False)
    compliance = Column(Float, nullable=False)
    efficiency = Column(Float, nullable=False)
    transparency = Column(Float, nullable=False)
    legal_history = Column(Float, nullable=False)
    
    # Calculation date
    calculated_at = Column(Date, nullable=False, index=True)
    
    # Metadata about calculation
    calculation_metadata = Column(JSON, default=dict)
    
    # Relationship
    ngo = relationship("NGO", backref="rating_history_records")
    
    def __repr__(self):
        return f"<RatingHistory(id={self.id}, ngo_id={self.ngo_id}, overall={self.overall})>"
