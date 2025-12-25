"""Campaign schemas for API requests and responses"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date
from src.models.campaign import CampaignStatus


class CampaignCreateRequest(BaseModel):
    """Request schema for creating a campaign"""
    ngo_id: str = Field(..., description="NGO ID")
    name: str = Field(..., min_length=1, max_length=300, description="Campaign name")
    description: Optional[str] = Field(None, max_length=2000, description="Campaign description")
    cause: str = Field(..., min_length=1, max_length=100, description="Campaign cause")
    target_amount: float = Field(..., gt=0, description="Target amount to raise")
    start_date: date = Field(..., description="Campaign start date")
    end_date: date = Field(..., description="Campaign end date")
    receipt_template_id: Optional[str] = Field(None, description="Custom receipt template ID")
    
    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Validate that end date is after start date"""
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('end_date must be after start_date')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "ngo_id": "ngo-123",
                "name": "Education for All 2024",
                "description": "Providing quality education to underprivileged children",
                "cause": "Education",
                "target_amount": 100000.0,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "receipt_template_id": "template-123"
            }
        }


class CampaignUpdateRequest(BaseModel):
    """Request schema for updating a campaign"""
    name: Optional[str] = Field(None, min_length=1, max_length=300, description="Campaign name")
    description: Optional[str] = Field(None, max_length=2000, description="Campaign description")
    target_amount: Optional[float] = Field(None, gt=0, description="Target amount to raise")
    end_date: Optional[date] = Field(None, description="Campaign end date")
    status: Optional[CampaignStatus] = Field(None, description="Campaign status")
    receipt_template_id: Optional[str] = Field(None, description="Custom receipt template ID")
    
    class Config:
        schema_extra = {
            "example": {
                "name": "Updated Campaign Name",
                "target_amount": 150000.0,
                "status": "active"
            }
        }


class CampaignResponse(BaseModel):
    """Response schema for campaign data"""
    id: str
    ngo_id: str
    name: str
    description: Optional[str]
    cause: str
    target_amount: float
    current_amount: float
    start_date: date
    end_date: date
    status: CampaignStatus
    receipt_template_id: Optional[str]
    created_at: str
    updated_at: str
    
    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "id": "campaign-123",
                "ngo_id": "ngo-123",
                "name": "Education for All 2024",
                "description": "Providing quality education to underprivileged children",
                "cause": "Education",
                "target_amount": 100000.0,
                "current_amount": 25000.0,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "status": "active",
                "receipt_template_id": "template-123",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }


class CampaignListResponse(BaseModel):
    """Response schema for campaign list"""
    campaigns: list[CampaignResponse]
    total_count: int
    limit: int
    offset: int
    
    class Config:
        schema_extra = {
            "example": {
                "campaigns": [],
                "total_count": 10,
                "limit": 100,
                "offset": 0
            }
        }


class CampaignNotificationRequest(BaseModel):
    """Request schema for sending campaign update notifications"""
    campaign_id: str = Field(..., description="Campaign ID")
    message: str = Field(..., min_length=1, max_length=1000, description="Update message")
    
    class Config:
        schema_extra = {
            "example": {
                "campaign_id": "campaign-123",
                "message": "We've reached 50% of our fundraising goal! Thank you for your support."
            }
        }


class CampaignNotificationResponse(BaseModel):
    """Response schema for campaign notification"""
    campaign_id: str
    notifications_sent: int
    message: str
    
    class Config:
        schema_extra = {
            "example": {
                "campaign_id": "campaign-123",
                "notifications_sent": 150,
                "message": "Notifications sent successfully"
            }
        }
