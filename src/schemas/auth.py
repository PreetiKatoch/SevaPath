"""Authentication schemas for request/response validation"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from src.models.role import UserRole
import re


class LoginRequest(BaseModel):
    """Login request schema"""
    phone_number: str = Field(..., description="Phone number")
    password: str = Field(..., min_length=8, description="Password")
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        # Remove any spaces or special characters
        phone = re.sub(r'[^\d+]', '', v)
        if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
            raise ValueError('Invalid phone number format')
        return phone


class LoginResponse(BaseModel):
    """Login response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    role: UserRole
    session_id: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""
    refresh_token: str = Field(..., description="Refresh token")


class RefreshTokenResponse(BaseModel):
    """Refresh token response schema"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class OTPRequest(BaseModel):
    """OTP request schema"""
    phone_number: str = Field(..., description="Phone number")
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        phone = re.sub(r'[^\d+]', '', v)
        if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
            raise ValueError('Invalid phone number format')
        return phone


class OTPVerifyRequest(BaseModel):
    """OTP verification request schema"""
    phone_number: str = Field(..., description="Phone number")
    otp: str = Field(..., min_length=4, max_length=4, description="4-digit OTP")
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        phone = re.sub(r'[^\d+]', '', v)
        if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
            raise ValueError('Invalid phone number format')
        return phone
    
    @validator('otp')
    def validate_otp(cls, v):
        """Validate OTP format"""
        if not v.isdigit():
            raise ValueError('OTP must contain only digits')
        return v


class PasswordResetRequest(BaseModel):
    """Password reset request schema"""
    phone_number: str = Field(..., description="Phone number")
    otp: str = Field(..., min_length=4, max_length=4, description="4-digit OTP")
    new_password: str = Field(..., min_length=8, description="New password")
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        phone = re.sub(r'[^\d+]', '', v)
        if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
            raise ValueError('Invalid phone number format')
        return phone
    
    @validator('otp')
    def validate_otp(cls, v):
        """Validate OTP format"""
        if not v.isdigit():
            raise ValueError('OTP must contain only digits')
        return v
    
    @validator('new_password')
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v


class LogoutRequest(BaseModel):
    """Logout request schema"""
    session_id: Optional[str] = Field(None, description="Session ID to invalidate")


class ChangePasswordRequest(BaseModel):
    """Change password request schema"""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")
    
    @validator('new_password')
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool = True

