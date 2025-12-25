"""Schemas for API integration and webhooks"""
from pydantic import BaseModel, Field, HttpUrl, validator
from typing import List, Optional
from datetime import datetime, date
from src.models.webhook import WebhookEvent


# API Key Schemas
class APIKeyCreate(BaseModel):
    """Schema for creating a new API key"""
    name: str = Field(..., min_length=1, max_length=100, description="Friendly name for the API key")
    description: Optional[str] = Field(None, max_length=500, description="Description of the API key purpose")
    rate_limit_per_minute: int = Field(60, ge=1, le=1000, description="Rate limit per minute")
    rate_limit_per_hour: int = Field(1000, ge=1, le=100000, description="Rate limit per hour")
    expires_at: Optional[date] = Field(None, description="Expiration date for the API key")
    
    @validator('expires_at')
    def validate_expiration(cls, v):
        if v and v <= datetime.utcnow().date():
            raise ValueError('Expiration date must be in the future')
        return v


class APIKeyResponse(BaseModel):
    """Schema for API key response (includes the actual key only on creation)"""
    id: str
    ngo_id: str
    key_prefix: str
    name: str
    description: Optional[str]
    is_active: bool
    rate_limit_per_minute: int
    rate_limit_per_hour: int
    last_used_at: Optional[datetime]
    total_requests: int
    expires_at: Optional[date]
    created_at: datetime
    api_key: Optional[str] = Field(None, description="Full API key (only returned on creation)")
    
    class Config:
        from_attributes = True


class APIKeyUpdate(BaseModel):
    """Schema for updating an API key"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None
    rate_limit_per_minute: Optional[int] = Field(None, ge=1, le=1000)
    rate_limit_per_hour: Optional[int] = Field(None, ge=1, le=100000)
    expires_at: Optional[date] = None


class APIKeyList(BaseModel):
    """Schema for listing API keys"""
    keys: List[APIKeyResponse]
    total: int


# Webhook Schemas
class WebhookCreate(BaseModel):
    """Schema for creating a webhook"""
    url: HttpUrl = Field(..., description="Webhook endpoint URL")
    events: List[WebhookEvent] = Field(..., min_items=1, description="Events to subscribe to")
    max_retries: int = Field(3, ge=0, le=10, description="Maximum retry attempts")
    retry_delay_seconds: int = Field(60, ge=10, le=3600, description="Delay between retries in seconds")
    
    @validator('events')
    def validate_events(cls, v):
        if not v:
            raise ValueError('At least one event must be specified')
        # Remove duplicates
        return list(set(v))


class WebhookResponse(BaseModel):
    """Schema for webhook response"""
    id: str
    ngo_id: str
    url: str
    events: List[str]
    is_active: bool
    max_retries: int
    retry_delay_seconds: int
    total_deliveries: int
    failed_deliveries: int
    created_at: datetime
    secret: Optional[str] = Field(None, description="Webhook secret (only returned on creation)")
    
    class Config:
        from_attributes = True


class WebhookUpdate(BaseModel):
    """Schema for updating a webhook"""
    url: Optional[HttpUrl] = None
    events: Optional[List[WebhookEvent]] = None
    is_active: Optional[bool] = None
    max_retries: Optional[int] = Field(None, ge=0, le=10)
    retry_delay_seconds: Optional[int] = Field(None, ge=10, le=3600)


class WebhookList(BaseModel):
    """Schema for listing webhooks"""
    webhooks: List[WebhookResponse]
    total: int


# Donation API Schemas (for external API access)
class DonationAPIResponse(BaseModel):
    """Schema for donation data returned via API"""
    id: str
    transaction_id: str
    donor_name: Optional[str] = Field(None, description="Donor name (if not anonymous)")
    amount: float
    currency: str
    payment_method: str
    status: str
    is_recurring: bool
    campaign_id: Optional[str]
    campaign_name: Optional[str]
    receipt_id: Optional[str]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class DonationListAPIResponse(BaseModel):
    """Schema for paginated donation list via API"""
    donations: List[DonationAPIResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DonationStatsAPIResponse(BaseModel):
    """Schema for donation statistics via API"""
    total_donations: int
    total_amount: float
    currency: str
    average_donation: float
    unique_donors: int
    recurring_donations: int
    one_time_donations: int


# Webhook Payload Schemas
class WebhookPayload(BaseModel):
    """Base webhook payload"""
    event: str
    timestamp: datetime
    data: dict


class DonationWebhookData(BaseModel):
    """Donation data in webhook payload"""
    donation_id: str
    transaction_id: str
    amount: float
    currency: str
    status: str
    ngo_id: str
    campaign_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]


class DonationWebhookPayload(BaseModel):
    """Webhook payload for donation events"""
    event: WebhookEvent
    timestamp: datetime
    data: DonationWebhookData


# Rate Limit Error Response
class RateLimitError(BaseModel):
    """Schema for rate limit error response"""
    error: str = "rate_limit_exceeded"
    message: str
    retry_after: int = Field(..., description="Seconds to wait before retrying")
    limit: int = Field(..., description="Rate limit threshold")
    window: str = Field(..., description="Rate limit window (minute/hour)")
