"""Receipt schemas for API requests and responses"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class DeliveryChannel(str, Enum):
    """Receipt delivery channels"""
    EMAIL = "email"
    WHATSAPP = "whatsapp"


class ReceiptFormat(str, Enum):
    """Receipt export formats"""
    PDF = "pdf"
    JSON = "json"


class ReceiptTemplateCreate(BaseModel):
    """Schema for creating a receipt template"""
    ngo_id: str = Field(..., description="NGO ID")
    campaign_id: Optional[str] = Field(None, description="Campaign ID (optional)")
    template_name: str = Field(..., description="Template name")
    logo_url: Optional[str] = Field(None, description="Logo URL")
    header_text: Optional[str] = Field(None, description="Header text")
    footer_text: Optional[str] = Field(None, description="Footer text")
    custom_fields: Optional[dict] = Field(default_factory=dict, description="Custom fields")


class ReceiptTemplateResponse(BaseModel):
    """Schema for receipt template response"""
    id: str
    ngo_id: str
    campaign_id: Optional[str]
    template_name: str
    logo_url: Optional[str]
    header_text: Optional[str]
    footer_text: Optional[str]
    custom_fields: dict
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReceiptGenerateRequest(BaseModel):
    """Schema for manual receipt generation request"""
    transaction_id: str = Field(..., description="Transaction ID")
    language: Optional[str] = Field("en", description="Receipt language")


class ReceiptResponse(BaseModel):
    """Schema for receipt response"""
    id: str
    transaction_id: str
    donor_id: str
    ngo_id: str
    donor_pan: str
    donor_name: str
    ngo_name: str
    ngo_registration: str
    section_80g_number: Optional[str]
    section_12a_number: Optional[str]
    amount: float
    currency: str
    donation_date: date
    financial_year: str
    receipt_file_url: Optional[str]
    template_id: Optional[str]
    language: str
    created_at: datetime
    # Vedic Astrology Dasha fields (Requirement 5.5)
    is_dasha_remedy: Optional[bool] = Field(None, description="Whether this is a dasha remedy donation")
    dasha_planet: Optional[str] = Field(None, description="Planet for dasha remedy")
    remedy_item_name: Optional[str] = Field(None, description="Remedy item name")
    
    class Config:
        from_attributes = True


class ReceiptDeliveryRequest(BaseModel):
    """Schema for receipt delivery request"""
    receipt_id: str = Field(..., description="Receipt ID")
    channels: List[DeliveryChannel] = Field(..., description="Delivery channels")
    email: Optional[str] = Field(None, description="Email address (if not using donor's)")
    phone: Optional[str] = Field(None, description="Phone number (if not using donor's)")


class ReceiptDeliveryResponse(BaseModel):
    """Schema for receipt delivery response"""
    receipt_id: str
    delivery_status: dict
    message: str


class ReceiptFilterRequest(BaseModel):
    """Schema for filtering receipts"""
    donor_id: Optional[str] = Field(None, description="Filter by donor ID")
    ngo_id: Optional[str] = Field(None, description="Filter by NGO ID")
    start_date: Optional[date] = Field(None, description="Start date")
    end_date: Optional[date] = Field(None, description="End date")
    min_amount: Optional[float] = Field(None, description="Minimum amount")
    max_amount: Optional[float] = Field(None, description="Maximum amount")
    financial_year: Optional[str] = Field(None, description="Financial year")


class BulkReceiptDownloadRequest(BaseModel):
    """Schema for bulk receipt download"""
    receipt_ids: List[str] = Field(..., description="List of receipt IDs")
    format: ReceiptFormat = Field(ReceiptFormat.PDF, description="Archive format")


class BulkReceiptDownloadResponse(BaseModel):
    """Schema for bulk receipt download response"""
    archive_url: str
    receipt_count: int
    message: str
