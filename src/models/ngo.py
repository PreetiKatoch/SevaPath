"""NGO model with rating and verification"""
from sqlalchemy import Column, String, Float, JSON, Enum as SQLEnum, Boolean, Date
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum


class NGOStatus(str, enum.Enum):
    """NGO verification status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class CertificateType(str, enum.Enum):
    """Types of compliance certificates"""
    SECTION_12A = "section_12a"
    SECTION_80G = "section_80g"
    FCRA = "fcra"


class NGO(Base, TimestampMixin):
    """NGO entity with ratings and compliance information"""
    
    __tablename__ = "ngos"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Basic information
    registration_number = Column(String(100), nullable=False, unique=True)
    pan = Column(String(20), nullable=False, unique=True)
    name = Column(String(300), nullable=False, index=True)
    description = Column(String(2000))
    
    # Location
    address = Column(String(500))
    city = Column(String(100), nullable=False, index=True)
    state = Column(String(100), nullable=False, index=True)
    
    # Contact
    phone_number = Column(String(20), nullable=False)
    email = Column(String(255))
    website = Column(String(255))
    
    # Authentication
    password_hash = Column(String(255), nullable=True)  # Nullable for backward compatibility
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Causes (stored as JSON array)
    causes = Column(JSON, nullable=False)
    
    # Bank account details (stored as JSON for flexibility)
    bank_account = Column(JSON, nullable=False)
    
    # Rating components (Requirement 1.1, 1.2)
    rating_overall = Column(Float, default=0.0)
    rating_compliance = Column(Float, default=0.0)
    rating_efficiency = Column(Float, default=0.0)
    rating_transparency = Column(Float, default=0.0)
    rating_legal_history = Column(Float, default=0.0)
    rating_last_updated = Column(Date)
    
    # Compliance certificates (stored as JSON array)
    compliance_certificates = Column(JSON, default=list)
    
    # Legal disputes (stored as JSON array)
    legal_disputes = Column(JSON, default=list)
    
    # Status
    status = Column(SQLEnum(NGOStatus, values_callable=lambda x: [e.value for e in x]), default=NGOStatus.PENDING, nullable=False, index=True)
    
    # KYC fields (added in migration 016)
    last_kyc_updated = Column(Date, nullable=True)
    kyc_status = Column(String(20), default='pending', nullable=True)
    kyc_expiry_date = Column(Date, nullable=True)
    
    # Verification
    verified_at = Column(Date)
    verified_by = Column(String(36))
    
    # Payment identifiers for fraud detection
    official_qr_codes = Column(JSON, default=list)
    official_vpas = Column(JSON, default=list)
    
    # Relationships
    campaigns = relationship("Campaign", back_populates="ngo", lazy="dynamic")
    donations = relationship("Donation", back_populates="ngo", lazy="dynamic")
    
    def __repr__(self):
        return f"<NGO(id={self.id}, name={self.name}, status={self.status})>"
