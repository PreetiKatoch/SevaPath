"""Donor model with encrypted PII fields"""
from sqlalchemy import Column, String, Boolean, Enum as SQLEnum, Date, Time, Float, DateTime
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin, encryption_helper
from typing import Optional
from datetime import date, time, datetime
import enum


class LanguageEnum(str, enum.Enum):
    """Supported languages"""
    ENGLISH = "en"
    HINDI = "hi"
    TAMIL = "ta"
    TELUGU = "te"
    BENGALI = "bn"
    MARATHI = "mr"
    GUJARATI = "gu"
    KANNADA = "kn"
    MALAYALAM = "ml"
    PUNJABI = "pa"


class Donor(Base, TimestampMixin):
    """Donor entity with encrypted PII fields"""
    
    __tablename__ = "donors"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Encrypted PII fields (Requirements 4.4, 10.3, 25.2)
    # Note: No unique constraints because Fernet encryption is non-deterministic
    # Uniqueness is enforced in application code by decrypting and comparing
    pan_encrypted = Column(String(500), nullable=False)
    aadhaar_encrypted = Column(String(500), nullable=False)
    email_encrypted = Column(String(500), nullable=False)
    phone_number_encrypted = Column(String(500), nullable=False)
    
    # Non-encrypted fields
    name = Column(String(200), nullable=False)
    address = Column(String(500))
    
    # Privacy settings (Requirement 4.2)
    share_contact_with_ngos = Column(Boolean, default=False, nullable=False)
    share_contact_with_third_parties = Column(Boolean, default=False, nullable=False)
    allow_marketing_communications = Column(Boolean, default=False, nullable=False)
    
    # Preferences
    # Use values_callable to ensure enum values (not names) are stored in database
    preferred_language = Column(
        SQLEnum(LanguageEnum, values_callable=lambda x: [e.value for e in x]),
        default=LanguageEnum.ENGLISH,
        nullable=False
    )
    
    # Vedic Astrology Birth Details (Requirements 1.1, 1.5)
    # Encrypted fields for privacy
    date_of_birth_encrypted = Column(String(500), nullable=True)
    time_of_birth_encrypted = Column(String(500), nullable=True)
    
    # Non-encrypted fields
    place_of_birth = Column(String(200), nullable=True)
    birth_latitude = Column(Float, nullable=True)
    birth_longitude = Column(Float, nullable=True)
    
    # Current Dasha periods
    current_mahadasha = Column(String(50), nullable=True)
    current_antardasha = Column(String(50), nullable=True)
    mahadasha_start_date = Column(Date, nullable=True)
    mahadasha_end_date = Column(Date, nullable=True)
    antardasha_start_date = Column(Date, nullable=True)
    antardasha_end_date = Column(Date, nullable=True)
    dasha_last_calculated = Column(DateTime, nullable=True)
    dasha_source = Column(String(20), default='calculated', nullable=True)  # 'calculated' or 'manual_override'
    
    # KYC fields (optional)
    kyc_status = Column(String(20), nullable=True)
    kyc_document_url = Column(String(500), nullable=True)
    
    # Authentication
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    donations = relationship("Donation", back_populates="donor", lazy="dynamic")
    recurring_donations = relationship("RecurringDonation", back_populates="donor", lazy="dynamic")
    dasha_recommendations = relationship("DashaRecommendation", back_populates="donor", lazy="dynamic")
    family_members = relationship("FamilyMember", back_populates="donor", lazy="dynamic")
    
    @property
    def pan(self) -> str:
        """Decrypt and return PAN"""
        return encryption_helper.decrypt(self.pan_encrypted)
    
    @pan.setter
    def pan(self, value: str):
        """Encrypt and store PAN"""
        self.pan_encrypted = encryption_helper.encrypt(value)
    
    @property
    def aadhaar(self) -> str:
        """Decrypt and return Aadhaar"""
        return encryption_helper.decrypt(self.aadhaar_encrypted)
    
    @aadhaar.setter
    def aadhaar(self, value: str):
        """Encrypt and store Aadhaar"""
        self.aadhaar_encrypted = encryption_helper.encrypt(value)
    
    @property
    def email(self) -> str:
        """Decrypt and return email"""
        return encryption_helper.decrypt(self.email_encrypted)
    
    @email.setter
    def email(self, value: str):
        """Encrypt and store email"""
        self.email_encrypted = encryption_helper.encrypt(value)
    
    @property
    def phone_number(self) -> str:
        """Decrypt and return phone number"""
        return encryption_helper.decrypt(self.phone_number_encrypted)
    
    @phone_number.setter
    def phone_number(self, value: str):
        """Encrypt and store phone number"""
        self.phone_number_encrypted = encryption_helper.encrypt(value)
    
    @property
    def date_of_birth(self) -> Optional[date]:
        """Decrypt and return date of birth"""
        if not self.date_of_birth_encrypted:
            return None
        decrypted = encryption_helper.decrypt(self.date_of_birth_encrypted)
        return datetime.strptime(decrypted, "%Y-%m-%d").date()
    
    @date_of_birth.setter
    def date_of_birth(self, value: Optional[date]):
        """Encrypt and store date of birth"""
        if value is None:
            self.date_of_birth_encrypted = None
        else:
            date_str = value.strftime("%Y-%m-%d") if isinstance(value, date) else value
            self.date_of_birth_encrypted = encryption_helper.encrypt(date_str)
    
    @property
    def time_of_birth(self) -> Optional[time]:
        """Decrypt and return time of birth"""
        if not self.time_of_birth_encrypted:
            return None
        decrypted = encryption_helper.decrypt(self.time_of_birth_encrypted)
        return datetime.strptime(decrypted, "%H:%M:%S").time()
    
    @time_of_birth.setter
    def time_of_birth(self, value: Optional[time]):
        """Encrypt and store time of birth"""
        if value is None:
            self.time_of_birth_encrypted = None
        else:
            time_str = value.strftime("%H:%M:%S") if isinstance(value, time) else value
            self.time_of_birth_encrypted = encryption_helper.encrypt(time_str)
    
    def can_calculate_dasha(self) -> bool:
        """Check if donor has complete birth details for dasha calculation"""
        return (
            self.date_of_birth_encrypted is not None and
            self.time_of_birth_encrypted is not None and
            self.birth_latitude is not None and
            self.birth_longitude is not None
        )
    
    def __repr__(self):
        return f"<Donor(id={self.id}, name={self.name})>"
