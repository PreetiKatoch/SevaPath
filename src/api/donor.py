"""Donor API routes"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated
from src.database import get_db
from src.schemas.donor import (
    DonorCreate,
    DonorUpdate,
    DonorResponse,
    PrivacySettingsSchema
)
from src.services.donor_service import donor_service
from src.services.auth_service import auth_service
from src.middleware.auth import get_current_active_user, AuthenticatedUser, require_role
from src.models.role import UserRole
import logging
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/donors", tags=["Donors"])


@router.post("/register", response_model=DonorResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
async def register_donor(
    donor_data: DonorCreate,
    db: Session = Depends(get_db)
):
    """Register a new donor
    
    Creates a donor account with PAN and Aadhaar validation.
    Sends OTP to phone number for verification.
    
    Requirements: 10.1, 10.2, 10.3, 4.1
    """
    try:
        # Create donor
        donor = donor_service.create_donor(
            db=db,
            pan=donor_data.pan,
            aadhaar=donor_data.aadhaar,
            name=donor_data.name,
            email=donor_data.email,
            phone_number=donor_data.phone_number,
            password=donor_data.password,
            address=donor_data.address,
            privacy_settings={
                'share_contact_with_ngos': donor_data.privacy_settings.share_contact_with_ngos,
                'share_contact_with_third_parties': donor_data.privacy_settings.share_contact_with_third_parties,
                'allow_marketing_communications': donor_data.privacy_settings.allow_marketing_communications
            },
            preferred_language=donor_data.preferred_language
        )
        
        # Send OTP for verification (Requirement 10.4)
        otp = auth_service.send_registration_otp(donor_data.phone_number)
        
        logger.info(f"Donor registered: {donor.id}, OTP sent")
        
        return donor
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to register donor: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register donor"
        )


@router.post("/verify", response_model=DonorResponse)
@trace_execution
async def verify_donor(
    phone_number: str,
    otp: str,
    db: Session = Depends(get_db)
):
    """Verify donor account using OTP
    
    Verifies the OTP sent during registration and activates the account.
    
    Requirements: 10.5
    """
    try:
        donor = donor_service.verify_donor_account(
            db=db,
            phone_number=phone_number,
            otp=otp
        )
        
        return donor
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to verify donor: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify donor account"
        )


@router.get("/me", response_model=DonorResponse)
@trace_execution
async def get_current_donor(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """Get current donor profile
    
    Returns the profile of the currently authenticated donor.
    
    Requirements: 4.1
    """
    donor = donor_service.get_donor_by_id(db, current_user.user_id)
    
    if not donor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donor not found"
        )
    
    return donor


@router.put("/me", response_model=DonorResponse)
@trace_execution
async def update_current_donor(
    donor_update: DonorUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """Update current donor profile
    
    Updates profile information for the currently authenticated donor.
    
    Requirements: 4.1
    """
    try:
        donor = donor_service.update_donor_profile(
            db=db,
            donor_id=current_user.user_id,
            name=donor_update.name,
            address=donor_update.address,
            email=donor_update.email,
            phone_number=donor_update.phone_number,
            preferred_language=donor_update.preferred_language
        )
        
        return donor
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update donor profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update donor profile"
        )


@router.get("/me/privacy", response_model=DonorResponse)
@trace_execution
async def get_privacy_settings(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """Get donor privacy settings
    
    Returns the privacy preferences for the currently authenticated donor.
    
    Requirements: 4.2, 4.5
    """
    donor = donor_service.get_donor_by_id(db, current_user.user_id)
    
    if not donor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donor not found"
        )
    
    return donor


@router.put("/me/privacy", response_model=DonorResponse)
@trace_execution
async def update_privacy_settings(
    privacy_settings: PrivacySettingsSchema,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """Update donor privacy settings
    
    Updates privacy preferences for the currently authenticated donor.
    Changes are applied immediately to all future transactions.
    
    Requirements: 4.2, 4.5
    """
    try:
        donor = donor_service.update_privacy_settings(
            db=db,
            donor_id=current_user.user_id,
            share_contact_with_ngos=privacy_settings.share_contact_with_ngos,
            share_contact_with_third_parties=privacy_settings.share_contact_with_third_parties,
            allow_marketing_communications=privacy_settings.allow_marketing_communications
        )
        
        return donor
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update privacy settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update privacy settings"
        )


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
@trace_execution
async def deactivate_current_donor(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """Deactivate current donor account
    
    Deactivates the account of the currently authenticated donor.
    
    Requirements: 4.1
    """
    try:
        donor_service.deactivate_donor(db, current_user.user_id)
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to deactivate donor: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate donor account"
        )
