"""Schemas for fraud detection API"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class VerificationRequest(BaseModel):
    """Request to verify a payment identifier"""
    identifier: str = Field(..., description="QR code data or VPA to verify")
    identifier_type: str = Field(..., description="Type of identifier: 'qr_code' or 'vpa'")


class VerificationResponse(BaseModel):
    """Response from verification"""
    is_valid: bool = Field(..., description="Whether the identifier is valid")
    ngo_id: Optional[str] = Field(None, description="ID of the verified NGO")
    ngo_name: Optional[str] = Field(None, description="Name of the verified NGO")
    confidence: str = Field(..., description="Confidence level: low, medium, high")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")


class RegisterIdentifierRequest(BaseModel):
    """Request to register an official payment identifier"""
    identifier_type: str = Field(..., description="Type of identifier: 'qr_code' or 'vpa'")
    identifier_value: str = Field(..., description="Identifier value")


class FraudAlertResponse(BaseModel):
    """Response containing fraud alert details"""
    id: str
    alert_type: str
    ngo_id: Optional[str]
    suspicious_identifier: str
    identifier_type: str
    confidence_score: str
    details: dict
    similar_to_ngo_id: Optional[str]
    status: str
    notification_sent: bool
    created_at: datetime
    resolved_at: Optional[datetime]
    resolved_by: Optional[str]
    resolution_notes: Optional[str]
    
    class Config:
        from_attributes = True


class ResolveFraudAlertRequest(BaseModel):
    """Request to resolve a fraud alert"""
    resolution_notes: str = Field(..., description="Notes about the resolution")
    is_false_positive: bool = Field(False, description="Whether this was a false positive")


class FraudAlertListResponse(BaseModel):
    """Response containing list of fraud alerts"""
    alerts: List[FraudAlertResponse]
    total: int
    limit: int
    offset: int
