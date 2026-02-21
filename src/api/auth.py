"""Authentication API routes"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated
from src.database import get_db
from src.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    OTPRequest,
    OTPVerifyRequest,
    PasswordResetRequest,
    LogoutRequest,
    MessageResponse
)
from src.services.auth_service import auth_service
from src.models.role import UserRole
from src.middleware.auth import get_current_active_user, AuthenticatedUser
from src.config import settings
import logging
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/donor/login", response_model=LoginResponse)
@trace_execution
async def donor_login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Donor login endpoint
    
    Authenticates a donor using phone number and password.
    Returns access token, refresh token, and session ID.
    
    Requirements: 10.4, 10.5, 24.1
    """
    # Authenticate donor
    donor = auth_service.authenticate_donor(
        db=db,
        phone_number=login_data.phone_number,
        password=login_data.password
    )
    
    if not donor:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password"
        )
    
    # Check if donor is verified
    if not donor.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account not verified. Please verify your phone number."
        )
    
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Create tokens and session
    access_token, refresh_token, session_id = auth_service.create_tokens_and_session(
        db=db,
        user_id=donor.id,
        user_role=UserRole.DONOR,
        ip_address=client_ip
    )
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user_id=donor.id,
        role=UserRole.DONOR,
        session_id=session_id
    )


@router.post("/ngo/login", response_model=LoginResponse)
@trace_execution
async def ngo_login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """NGO login endpoint
    
    Authenticates an NGO using phone number and password.
    Returns access token, refresh token, and session ID.
    
    Requirements: 24.1
    """
    # Authenticate NGO
    ngo = auth_service.authenticate_ngo(
        db=db,
        phone_number=login_data.phone_number,
        password=login_data.password
    )
    
    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password"
        )
    
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Create tokens and session
    access_token, refresh_token, session_id = auth_service.create_tokens_and_session(
        db=db,
        user_id=ngo.id,
        user_role=UserRole.NGO,
        ip_address=client_ip
    )
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user_id=ngo.id,
        role=UserRole.NGO,
        session_id=session_id
    )


@router.post("/refresh", response_model=RefreshTokenResponse)
@trace_execution
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Refresh access token endpoint
    
    Generates a new access token using a valid refresh token.
    Implements refresh token rotation for security.
    
    Requirements: 24.1
    """
    access_token = auth_service.refresh_access_token(
        db=db,
        refresh_token=refresh_data.refresh_token
    )
    
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    return RefreshTokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60
    )


@router.post("/logout", response_model=MessageResponse)
@trace_execution
async def logout(
    logout_data: LogoutRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
):
    """Logout endpoint
    
    Invalidates the current session and optionally all user sessions.
    
    Requirements: 24.1
    """
    session_id = logout_data.session_id or current_user.session_id
    
    auth_service.logout(
        db=db,
        user_id=current_user.user_id,
        session_id=session_id
    )
    
    return MessageResponse(
        message="Logged out successfully",
        success=True
    )


@router.post("/otp/send", response_model=MessageResponse)
@trace_execution
async def send_otp(otp_request: OTPRequest):
    """Send OTP for registration
    
    Generates and sends a 4-digit OTP to the provided phone number.
    OTP is valid for 10 minutes.
    
    Requirements: 10.4
    """
    try:
        otp = auth_service.send_registration_otp(otp_request.phone_number)
        
        # In production, OTP would be sent via SMS
        # For development/testing, we return it in the response
        return MessageResponse(
            message=f"OTP sent successfully to {otp_request.phone_number}",
            success=True
        )
    except Exception as e:
        logger.error(f"Failed to send OTP: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP"
        )


@router.post("/otp/verify", response_model=MessageResponse)
@trace_execution
async def verify_otp(verify_request: OTPVerifyRequest):
    """Verify OTP for registration
    
    Verifies the OTP sent to the phone number.
    
    Requirements: 10.5
    """
    is_valid = auth_service.verify_registration_otp(
        phone_number=verify_request.phone_number,
        otp=verify_request.otp
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )
    
    return MessageResponse(
        message="OTP verified successfully",
        success=True
    )


@router.post("/password/reset/otp", response_model=MessageResponse)
@trace_execution
async def send_password_reset_otp(
    otp_request: OTPRequest,
    db: Session = Depends(get_db)
):
    """Send OTP for password reset
    
    Generates and sends a 4-digit OTP for password reset.
    OTP is valid for 10 minutes.
    
    Requirements: 11.1
    """
    try:
        otp = auth_service.send_password_reset_otp(
            db=db,
            phone_number=otp_request.phone_number
        )
        
        return MessageResponse(
            message=f"Password reset OTP sent to {otp_request.phone_number}",
            success=True
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to send password reset OTP: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send password reset OTP"
        )


@router.post("/password/reset", response_model=MessageResponse)
@trace_execution
async def reset_password(
    reset_data: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Reset password using OTP
    
    Resets user password after OTP verification.
    Invalidates all existing sessions.
    
    Requirements: 11.1, 11.2, 11.5
    """
    success = auth_service.reset_password(
        db=db,
        phone_number=reset_data.phone_number,
        otp=reset_data.otp,
        new_password=reset_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP or password reset failed"
        )
    
    return MessageResponse(
        message="Password reset successfully. Please login with your new password.",
        success=True
    )


@router.get("/me")
@trace_execution
async def get_current_user_info(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_active_user)]
):
    """Get current authenticated user information
    
    Returns information about the currently authenticated user.
    
    Requirements: 24.1
    """
    return {
        "user_id": current_user.user_id,
        "role": current_user.role.value,
        "session_id": current_user.session_id
    }

