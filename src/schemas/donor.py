"""Pydantic schemas for Donor entity"""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from src.models.donor import LanguageEnum
import re


class PrivacySettingsSchema(BaseModel):
    """Privacy settings schema"""
    share_contact_with_ngos: bool = False
    share_contact_with_third_parties: bool = False
    allow_marketing_communications: bool = False


class DonorBase(BaseModel):
    """Base donor schema"""
    name: str = Field(..., min_length=1, max_length=200)
    address: Optional[str] = Field(None, max_length=500)
    preferred_language: LanguageEnum = LanguageEnum.ENGLISH


class DonorCreate(DonorBase):
    """Schema for creating a donor"""
    pan: str = Field(..., min_length=10, max_length=10)
    aadhaar: str = Field(..., min_length=12, max_length=12)
    email: EmailStr
    phone_number: str = Field(..., min_length=10, max_length=15)
    password: str = Field(..., min_length=8)
    privacy_settings: PrivacySettingsSchema = PrivacySettingsSchema()
    
    @field_validator('pan')
    @classmethod
    def validate_pan(cls, v: str) -> str:
        """Validate PAN format (Requirement 10.2)"""
        pan_pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$'
        if not re.match(pan_pattern, v.upper()):
            raise ValueError('Invalid PAN format. Expected format: ABCDE1234F')
        return v.upper()
    
    @field_validator('aadhaar')
    @classmethod
    def validate_aadhaar(cls, v: str) -> str:
        """Validate Aadhaar format (Requirement 10.2)"""
        if not v.isdigit() or len(v) != 12:
            raise ValueError('Invalid Aadhaar format. Expected 12 digits')
        return v
    
    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate phone number format"""
        phone_pattern = r'^\+?[1-9]\d{9,14}$'
        if not re.match(phone_pattern, v):
            raise ValueError('Invalid phone number format')
        return v


class DonorUpdate(BaseModel):
    """Schema for updating donor information"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    address: Optional[str] = Field(None, max_length=500)
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = Field(None, min_length=10, max_length=15)
    preferred_language: Optional[LanguageEnum] = None
    privacy_settings: Optional[PrivacySettingsSchema] = None


class DonorResponse(DonorBase):
    """Schema for donor response"""
    id: str
    email: str
    phone_number: str
    share_contact_with_ngos: bool
    share_contact_with_third_parties: bool
    allow_marketing_communications: bool
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DonorLogin(BaseModel):
    """Schema for donor login"""
    email: EmailStr
    password: str
