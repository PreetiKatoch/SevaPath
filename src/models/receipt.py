"""Receipt model for tax documentation"""
from sqlalchemy import Column, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin


class Receipt(Base, TimestampMixin):
    """Receipt entity for tax-compliant donation documentation"""
    
    __tablename__ = "receipts"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key
    transaction_id = Column(String(100), nullable=False, unique=True, index=True)
    donor_id = Column(String(36), ForeignKey("donors.id"), nullable=False, index=True)
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    
    # Receipt details (Requirement 6.2)
    donor_pan = Column(String(20), nullable=False)
    donor_name = Column(String(200), nullable=False)
    ngo_name = Column(String(300), nullable=False)
    ngo_registration = Column(String(100), nullable=False)
    
    # Section 80G details
    section_80g_number = Column(String(100))
    section_12a_number = Column(String(100))
    
    # Amount
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    
    # Date
    donation_date = Column(Date, nullable=False)
    financial_year = Column(String(10), nullable=False)
    
    # Receipt file
    receipt_file_url = Column(String(500))
    receipt_file_path = Column(String(500))
    
    # Template used
    template_id = Column(String(36))
    
    # Language
    language = Column(String(10), default="en")
    
    # Relationships
    donation = relationship("Donation", back_populates="receipt")
    donor = relationship("Donor")
    ngo = relationship("NGO")
    
    def __repr__(self):
        return f"<Receipt(id={self.id}, transaction_id={self.transaction_id})>"
