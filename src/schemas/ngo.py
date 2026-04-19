"""Pydantic schemas for NGO entity"""
from pydantic import BaseModel, EmailStr, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from src.models.ngo import NGOStatus


class BankAccountSchema(BaseModel):
    """Bank account details schema"""
    account_number: str
    ifsc_code: str
    bank_name: str
    branch_name: str
    account_holder_name: str


class CertificateSchema(BaseModel):
    """Compliance certificate schema"""
    type: str  # section_12a, section_80g, fcra
    number: str
    issue_date: date
    expiry_date: Optional[date] = None
    document_url: str


class LegalDisputeSchema(BaseModel):
    """Legal dispute schema"""
    case_number: str
    description: str
    status: str
    filed_date: date
    resolution_date: Optional[date] = None


class NGORatingSchema(BaseModel):
    """NGO rating schema"""
    overall: float = 0.0
    compliance: float = 0.0
    efficiency: float = 0.0
    transparency: float = 0.0
    legal_history: float = 0.0
    last_updated: Optional[date] = None


class NGOBase(BaseModel):
    """Base NGO schema"""
    name: str = Field(..., min_length=1, max_length=300)
    description: Optional[str] = Field(None, max_length=2000)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    causes: List[str] = Field(..., min_items=1, max_items=3)


class NGOCreate(NGOBase):
    """Schema for creating an NGO"""
    registration_number: str = Field(..., min_length=1, max_length=100)
    pan: str = Field(..., min_length=10, max_length=10)
    address: str = Field(..., max_length=500)
    phone_number: str = Field(..., min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    website: Optional[HttpUrl] = None
    bank_account: BankAccountSchema
    compliance_certificates: List[CertificateSchema] = []
    legal_disputes: List[LegalDisputeSchema] = []


class NGORegister(NGOCreate):
    """Schema for NGO registration with password"""
    password: str = Field(..., min_length=8)


class NGOUpdate(BaseModel):
    """Schema for updating NGO information"""
    name: Optional[str] = Field(None, min_length=1, max_length=300)
    description: Optional[str] = Field(None, max_length=2000)
    address: Optional[str] = Field(None, max_length=500)
    phone_number: Optional[str] = Field(None, min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    website: Optional[HttpUrl] = None
    causes: Optional[List[str]] = None
    bank_account: Optional[BankAccountSchema] = None


class NGOResponse(NGOBase):
    """Schema for NGO response"""
    id: str
    registration_number: str
    pan: str
    address: Optional[str]
    phone_number: str
    email: Optional[str]
    website: Optional[str]
    rating: NGORatingSchema
    status: NGOStatus
    verified_at: Optional[date]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class NGOSearchResult(BaseModel):
    """Schema for NGO search results"""
    id: str
    name: str
    description: Optional[str]
    causes: List[str]
    city: str
    state: str
    rating: NGORatingSchema
    
    class Config:
        from_attributes = True
