"""Donation and recurring donation models"""
from sqlalchemy import Column, String, Float, Enum as SQLEnum, ForeignKey, Date, JSON, Boolean
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum


class PaymentMethod(str, enum.Enum):
    """Supported payment methods"""
    GOOGLE_PAY = "google_pay"
    PAYTM = "paytm"
    AMAZON_PAY = "amazon_pay"
    UPI_VPA = "upi_vpa"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    NET_BANKING = "net_banking"


class DonationStatus(str, enum.Enum):
    """Donation transaction status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class RecurringFrequency(str, enum.Enum):
    """Recurring donation frequency"""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class RecurringStatus(str, enum.Enum):
    """Recurring donation status"""
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    FAILED = "failed"


class SchedulingType(str, enum.Enum):
    """Scheduling pattern type for recurring donations"""
    SIMPLE = "simple"  # Basic frequency-based scheduling
    DAY_OF_MONTH = "day_of_month"  # Specific day(s) of month
    DAY_OF_WEEK = "day_of_week"  # Specific day(s) of week
    SPECIFIC_DATES = "specific_dates"  # Specific date(s) in year
    ONE_TIME = "one_time"  # One-time scheduled donation


class CalendarSystem(str, enum.Enum):
    """Calendar system for date selection"""
    GREGORIAN = "gregorian"
    HINDU = "hindu"


class ScheduledDonationStatus(str, enum.Enum):
    """Status of scheduled one-time donations"""
    SCHEDULED = "scheduled"
    PROCESSED = "processed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class Donation(Base, TimestampMixin):
    """Donation transaction entity"""
    
    __tablename__ = "donations"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Transaction details
    transaction_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign keys
    donor_id = Column(String(36), ForeignKey("donors.id"), nullable=False, index=True)
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    campaign_id = Column(String(36), ForeignKey("campaigns.id"), nullable=True, index=True)
    recurring_donation_id = Column(String(36), ForeignKey("recurring_donations.id"), nullable=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id"), nullable=True, index=True)
    
    # Amount
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    
    # Payment details
    payment_method = Column(SQLEnum(PaymentMethod, values_callable=lambda x: [e.value for e in x]), nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    payment_gateway_transaction_id = Column(String(100))
    
    # Status
    status = Column(SQLEnum(DonationStatus, values_callable=lambda x: [e.value for e in x]), default=DonationStatus.PENDING, nullable=False, index=True)
    
    # Receipt
    receipt_id = Column(String(36), ForeignKey("receipts.id"), nullable=True)
    
    # Flags
    is_recurring = Column(Boolean, default=False, nullable=False)
    is_anonymous = Column(Boolean, default=False, nullable=False)
    
    # Vedic Astrology Dasha fields (Requirement 5.1)
    dasha_planet = Column(String(50), nullable=True, index=True)
    is_dasha_remedy = Column(Boolean, default=False, nullable=False)
    remedy_item_name = Column(String(200), nullable=True)
    
    # Payment metadata (for additional payment gateway data)
    payment_metadata = Column(JSON, default=dict)
    
    # Completion timestamp
    completed_at = Column(Date)
    
    # Relationships
    donor = relationship("Donor", back_populates="donations")
    ngo = relationship("NGO", back_populates="donations")
    campaign = relationship("Campaign", back_populates="donations")
    recurring_donation = relationship("RecurringDonation", back_populates="donations")
    receipt = relationship("Receipt", back_populates="donation", uselist=False)
    family_member = relationship("FamilyMember", back_populates="donations")
    
    def __repr__(self):
        return f"<Donation(id={self.id}, amount={self.amount}, status={self.status})>"


class RecurringDonation(Base, TimestampMixin):
    """Recurring donation configuration"""
    
    __tablename__ = "recurring_donations"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign keys
    donor_id = Column(String(36), ForeignKey("donors.id"), nullable=False, index=True)
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    campaign_id = Column(String(36), ForeignKey("campaigns.id"), nullable=True)
    
    # Recurring configuration
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    frequency = Column(SQLEnum(RecurringFrequency, values_callable=lambda x: [e.value for e in x]), nullable=False)
    
    # Scheduling
    next_payment_date = Column(Date, nullable=False, index=True)
    last_payment_date = Column(Date)
    
    # Advanced scheduling fields
    scheduling_type = Column(String(20), default='simple', nullable=False)
    calendar_system = Column(String(20), default='gregorian', nullable=False)
    scheduling_config = Column(JSON, default=dict)
    
    # Status
    status = Column(SQLEnum(RecurringStatus, values_callable=lambda x: [e.value for e in x]), default=RecurringStatus.ACTIVE, nullable=False, index=True)
    failure_count = Column(Float, default=0, nullable=False)
    
    # Payment method
    payment_method = Column(SQLEnum(PaymentMethod, values_callable=lambda x: [e.value for e in x]), nullable=False)
    
    # Vedic Astrology Dasha fields (Requirement 5.1)
    dasha_planet = Column(String(50), nullable=True, index=True)
    is_dasha_remedy = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    donor = relationship("Donor", back_populates="recurring_donations")
    ngo = relationship("NGO")
    campaign = relationship("Campaign")
    donations = relationship("Donation", back_populates="recurring_donation", lazy="dynamic")
    
    def __repr__(self):
        return f"<RecurringDonation(id={self.id}, amount={self.amount}, frequency={self.frequency})>"


class ScheduledDonation(Base, TimestampMixin):
    """One-time scheduled donation"""
    
    __tablename__ = "scheduled_donations"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Foreign keys
    donor_id = Column(String(36), ForeignKey("donors.id"), nullable=False, index=True)
    ngo_id = Column(String(36), ForeignKey("ngos.id"), nullable=False, index=True)
    campaign_id = Column(String(36), ForeignKey("campaigns.id"), nullable=True)
    
    # Donation details
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    
    # Payment method
    payment_method = Column(SQLEnum(PaymentMethod, values_callable=lambda x: [e.value for e in x]), nullable=False)
    
    # Scheduling
    scheduled_date = Column(Date, nullable=False, index=True)
    calendar_system = Column(String(20), default='gregorian', nullable=False)
    
    # Status
    status = Column(String(20), default='scheduled', nullable=False, index=True)
    
    # Vedic Astrology Dasha fields (Requirement 5.1)
    dasha_planet = Column(String(50), nullable=True, index=True)
    is_dasha_remedy = Column(Boolean, default=False, nullable=False)
    is_auspicious_date = Column(Boolean, default=False, nullable=False)
    
    # Reference to created donation after processing
    donation_id = Column(String(36), ForeignKey("donations.id"), nullable=True)
    
    # Relationships
    donor = relationship("Donor")
    ngo = relationship("NGO")
    campaign = relationship("Campaign")
    donation = relationship("Donation", foreign_keys=[donation_id])
    
    def __repr__(self):
        return f"<ScheduledDonation(id={self.id}, amount={self.amount}, scheduled_date={self.scheduled_date})>"
