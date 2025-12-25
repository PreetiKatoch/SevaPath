"""Campaign model for fundraising initiatives"""
from sqlalchemy import Column, String, Float, Date, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum


class CampaignStatus(str, enum.Enum):
    """Campaign status"""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Campaign(Base, TimestampMixin):
    """Campaign entity for time-limited fundraising"""
    
    __tablename__ = "campaigns"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # Campaign details
    name = Column(String(300), nullable=False)
    description = Column(String(2000))
    cause = Column(String(100), nullable=False, index=True)
    
    # Financial targets
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0, nullable=False)
    
    # Timeline
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False, index=True)
    
    # Status
    status = Column(SQLEnum(CampaignStatus, values_callable=lambda x: [e.value for e in x]), default=CampaignStatus.ACTIVE, nullable=False, index=True)
    
    # Receipt template
    receipt_template_id = Column(String(36), nullable=True)
    
    # Relationships
    ngo = relationship("NGO", back_populates="campaigns")
    donations = relationship("Donation", back_populates="campaign", lazy="dynamic")
    
    def __repr__(self):
        return f"<Campaign(id={self.id}, name={self.name}, status={self.status})>"
