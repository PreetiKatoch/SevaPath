"""Family Member model with encrypted PII fields"""
from sqlalchemy import Column, String, Float, Date, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin, encryption_helper
from typing import Optional
from datetime import date, time, datetime
import enum


class RelationshipType(str, enum.Enum):
    """Supported relationship types"""
    CHILD = "Child"
    SPOUSE = "Spouse"
    PARENT = "Parent"
    SIBLING = "Sibling"
    GRANDPARENT = "Grandparent"
    GRANDCHILD = "Grandchild"
    OTHER = "Other"


class FamilyMember(Base, TimestampMixin):
    """Family Member entity with encrypted PII fields"""
    
    __tablename__ = "family_members"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign key to donor
    donor_id = Column(String(36), ForeignKey("donors.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Encrypted PII fields (Requirements 10.1, 10.2)
    encrypted_name = Column(String(500), nullable=False)
    encrypted_birth_date = Column(String(500), nullable=False)
    encrypted_birth_time = Column(String(500), nullable=False)
    encrypted_birth_place = Column(String(500), nullable=False)
    
    # Non-encrypted fields
    relationship_type = Column(
        SQLEnum(RelationshipType, values_callable=lambda x: [e.value for e in x]),
        nullable=False
    )
    
    # Birth location coordinates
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
    dasha_source = Column(String(20), default='calculated', nullable=True)
    
    # Soft delete
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    donor = relationship("Donor", back_populates="family_members")
    donations = relationship("Donation", back_populates="family_member", lazy="dynamic")
    dasha_recommendations = relationship("DashaRecommendation", back_populates="family_member", lazy="dynamic")
    
    # Encryption Properties (Requirements 10.1, 10.2)
    
    @property
    def name(self) -> str:
        """Decrypt and return name"""
        return encryption_helper.decrypt(self.encrypted_name)
    
    @name.setter
    def name(self, value: str):
        """Encrypt and store name"""
        self.encrypted_name = encryption_helper.encrypt(value)
    
    @property
    def birth_date(self) -> date:
        """Decrypt and return birth date"""
        decrypted = encryption_helper.decrypt(self.encrypted_birth_date)
        return datetime.strptime(decrypted, "%Y-%m-%d").date()
    
    @birth_date.setter
    def birth_date(self, value: date):
        """Encrypt and store birth date"""
        date_str = value.strftime("%Y-%m-%d") if isinstance(value, date) else value
        self.encrypted_birth_date = encryption_helper.encrypt(date_str)
    
    @property
    def birth_time(self) -> time:
        """Decrypt and return birth time"""
        decrypted = encryption_helper.decrypt(self.encrypted_birth_time)
        return datetime.strptime(decrypted, "%H:%M:%S").time()
    
    @birth_time.setter
    def birth_time(self, value: time):
        """Encrypt and store birth time"""
        time_str = value.strftime("%H:%M:%S") if isinstance(value, time) else value
        self.encrypted_birth_time = encryption_helper.encrypt(time_str)
    
    @property
    def birth_place(self) -> str:
        """Decrypt and return birth place"""
        return encryption_helper.decrypt(self.encrypted_birth_place)
    
    @birth_place.setter
    def birth_place(self, value: str):
        """Encrypt and store birth place"""
        self.encrypted_birth_place = encryption_helper.encrypt(value)
    
    def can_calculate_dasha(self) -> bool:
        """Check if family member has complete birth details for dasha calculation"""
        return (
            self.encrypted_birth_date is not None and
            self.encrypted_birth_time is not None and
            self.birth_latitude is not None and
            self.birth_longitude is not None
        )
    
    def is_deleted(self) -> bool:
        """Check if family member is soft-deleted"""
        return self.deleted_at is not None
    
    def __repr__(self):
        return f"<FamilyMember(id={self.id}, donor_id={self.donor_id}, relationship={self.relationship_type})>"
