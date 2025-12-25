"""Donation API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date
import logging
from pydantic import ValidationError

from src.database import get_db
from src.middleware.auth import get_current_user
from src.models.donor import Donor
from src.models.donation import (
    Donation, RecurringDonation, PaymentMethod,
    DonationStatus, RecurringFrequency, RecurringStatus,
    ScheduledDonationStatus
)
from src.services.donation_service import donation_service
from src.schemas.donation import (
    OneTimeDonationRequest,
    RecurringDonationRequest,
    RecurringDonationUpdateRequest,
    DonationResponse,
    RecurringDonationResponse,
    DonationHistoryResponse,
    DonationHistoryFilters,
    ScheduledDonationRequest,
    ScheduledDonationResponse
)
from src.utils.error_messages import error_messages, ErrorMessages

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/donations", tags=["donations"])


@router.post("/one-time", response_model=dict)
def create_one_time_donation(
    request: OneTimeDonationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Create a one-time donation
    
    Requirements: 5.1, 11.5, 26.1
    
    This endpoint:
    - Validates donor, NGO, and campaign
    - Creates donation record
    - Initiates payment session
    - Stores dasha fields if provided
    - Updates recommendation donation count if applicable
    - Returns payment session details for client-side processing
    """
    try:
        # Ensure donor_id matches authenticated user
        if request.donor_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot create donation for another donor"
            )
        
        session_data = donation_service.create_one_time_donation(
            db=db,
            donor_id=request.donor_id,
            ngo_id=request.ngo_id,
            amount=request.amount,
            currency=request.currency,
            payment_method=request.payment_method,
            campaign_id=request.campaign_id,
            is_anonymous=request.is_anonymous,
            dasha_planet=request.dasha_planet,
            is_dasha_remedy=request.is_dasha_remedy,
            remedy_item_name=request.remedy_item_name
        )
        
        return session_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating one-time donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create donation"
        )


@router.post("/scheduled", response_model=ScheduledDonationResponse)
def create_scheduled_donation(
    request: ScheduledDonationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Create a scheduled one-time donation
    
    Requirements: 5.1, 7.1, 7.2, 7.3
    
    This endpoint:
    - Validates donor, NGO, and campaign
    - Creates scheduled donation record
    - Stores dasha fields if provided
    - Donation will be processed automatically on the scheduled date
    """
    try:
        # Ensure donor_id matches authenticated user
        if request.donor_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot create scheduled donation for another donor"
            )
        
        scheduled_donation = donation_service.create_scheduled_donation(
            db=db,
            donor_id=request.donor_id,
            ngo_id=request.ngo_id,
            amount=request.amount,
            currency=request.currency,
            payment_method=request.payment_method,
            scheduled_date=request.scheduled_date,
            calendar_system=request.calendar_system,
            campaign_id=request.campaign_id,
            dasha_planet=request.dasha_planet,
            is_dasha_remedy=request.is_dasha_remedy,
            is_auspicious_date=request.is_auspicious_date
        )
        
        return ScheduledDonationResponse.model_validate(scheduled_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating scheduled donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create scheduled donation"
        )


@router.get("/scheduled", response_model=List[ScheduledDonationResponse])
def get_scheduled_donations(
    status: Optional[ScheduledDonationStatus] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get scheduled donations for the authenticated donor
    
    Requirements: 7.7
    
    This endpoint returns all scheduled donations with optional status filtering.
    """
    try:
        scheduled_donations = donation_service.get_scheduled_donations(
            db=db,
            donor_id=current_user.user_id,
            status=status
        )
        
        return [ScheduledDonationResponse.model_validate(sd) for sd in scheduled_donations]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving scheduled donations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve scheduled donations"
        )


@router.get("/scheduled/{scheduled_donation_id}", response_model=ScheduledDonationResponse)
def get_scheduled_donation(
    scheduled_donation_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get a specific scheduled donation by ID
    
    Requirements: 7.7
    
    This endpoint returns details for a single scheduled donation.
    """
    try:
        scheduled_donation = donation_service.get_scheduled_donation_by_id(
            db=db,
            scheduled_donation_id=scheduled_donation_id,
            donor_id=current_user.user_id
        )
        
        return ScheduledDonationResponse.model_validate(scheduled_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving scheduled donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve scheduled donation"
        )


@router.delete("/scheduled/{scheduled_donation_id}", response_model=ScheduledDonationResponse)
def cancel_scheduled_donation(
    scheduled_donation_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Cancel a scheduled donation
    
    Requirements: 7.4
    
    This endpoint cancels a scheduled donation, preventing it from being processed.
    """
    try:
        scheduled_donation = donation_service.cancel_scheduled_donation(
            db=db,
            scheduled_donation_id=scheduled_donation_id,
            donor_id=current_user.user_id
        )
        
        return ScheduledDonationResponse.model_validate(scheduled_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling scheduled donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel scheduled donation"
        )


@router.post("/recurring", response_model=RecurringDonationResponse)
def setup_recurring_donation(
    request: RecurringDonationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Set up a recurring donation
    
    Requirements: 5.1, 5.2, 5.5, 1.1, 2.1, 3.1, 8.1, 9.1, 10.1
    
    This endpoint:
    - Validates donor, NGO, and campaign
    - Creates recurring donation configuration
    - Supports advanced scheduling patterns
    - Stores dasha fields if provided
    - Schedules first payment
    """
    try:
        # Ensure donor_id matches authenticated user
        if request.donor_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot create recurring donation for another donor"
            )
        
        recurring_donation = donation_service.setup_recurring_donation(
            db=db,
            donor_id=request.donor_id,
            ngo_id=request.ngo_id,
            amount=request.amount,
            currency=request.currency,
            frequency=request.frequency,
            payment_method=request.payment_method,
            campaign_id=request.campaign_id,
            start_date=request.start_date,
            scheduling_type=request.scheduling_type,
            calendar_system=request.calendar_system,
            scheduling_config=request.scheduling_config,
            dasha_planet=request.dasha_planet,
            is_dasha_remedy=request.is_dasha_remedy
        )
        
        return RecurringDonationResponse.model_validate(recurring_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting up recurring donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to set up recurring donation"
        )


@router.put("/recurring/{recurring_donation_id}", response_model=RecurringDonationResponse)
def update_recurring_donation(
    recurring_donation_id: str,
    request: RecurringDonationUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update a recurring donation
    
    Requirements: 5.5, 5.1, 5.2, 11.1-11.7
    
    This endpoint allows donors to:
    - Change donation amount
    - Change frequency
    - Change scheduling pattern
    - Pause or resume recurring donation
    """
    try:
        recurring_donation = donation_service.update_recurring_donation(
            db=db,
            recurring_donation_id=recurring_donation_id,
            donor_id=current_user.user_id,
            amount=request.amount,
            frequency=request.frequency,
            status=request.status,
            scheduling_type=request.scheduling_type,
            calendar_system=request.calendar_system,
            scheduling_config=request.scheduling_config
        )
        
        return RecurringDonationResponse.model_validate(recurring_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating recurring donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update recurring donation"
        )


@router.delete("/recurring/{recurring_donation_id}", response_model=RecurringDonationResponse)
def cancel_recurring_donation(
    recurring_donation_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Cancel a recurring donation
    
    Requirements: 5.5
    
    This endpoint cancels a recurring donation, preventing future payments.
    """
    try:
        recurring_donation = donation_service.cancel_recurring_donation(
            db=db,
            recurring_donation_id=recurring_donation_id,
            donor_id=current_user.user_id
        )
        
        return RecurringDonationResponse.model_validate(recurring_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling recurring donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel recurring donation"
        )


@router.get("", response_model=DonationHistoryResponse)
@router.get("/history", response_model=DonationHistoryResponse)
def get_donation_history(
    ngo_id: Optional[str] = Query(None, description="Filter by NGO ID"),
    campaign_id: Optional[str] = Query(None, description="Filter by campaign ID"),
    status: Optional[DonationStatus] = Query(None, description="Filter by status"),
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    min_amount: Optional[float] = Query(None, description="Filter by minimum amount"),
    max_amount: Optional[float] = Query(None, description="Filter by maximum amount"),
    is_dasha_remedy: Optional[bool] = Query(None, description="Filter by dasha remedy donations"),
    dasha_planet: Optional[str] = Query(None, description="Filter by specific dasha planet"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get donation history with filtering
    
    Requirements: 5.2, 7.1, 7.2
    
    This endpoint:
    - Returns all donations for the authenticated donor
    - Supports filtering by NGO, campaign, status, date range, amount, and dasha fields
    - Supports pagination
    """
    try:
        result = donation_service.get_donation_history(
            db=db,
            donor_id=current_user.user_id,
            ngo_id=ngo_id,
            campaign_id=campaign_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            is_dasha_remedy=is_dasha_remedy,
            dasha_planet=dasha_planet,
            limit=limit,
            offset=offset
        )
        
        return DonationHistoryResponse(
            donations=[DonationResponse.model_validate(d) for d in result["donations"]],
            total_count=result["total_count"],
            limit=result["limit"],
            offset=result["offset"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving donation history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve donation history"
        )


@router.get("/recurring", response_model=List[RecurringDonationResponse])
def get_recurring_donations(
    status: Optional[RecurringStatus] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get recurring donations for the authenticated donor
    
    Requirements: 5.5
    
    This endpoint returns all recurring donations with optional status filtering.
    """
    try:
        recurring_donations = donation_service.get_recurring_donations(
            db=db,
            donor_id=current_user.user_id,
            status=status
        )
        
        return [RecurringDonationResponse.model_validate(rd) for rd in recurring_donations]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving recurring donations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recurring donations"
        )


@router.get("/{donation_id}", response_model=DonationResponse)
def get_donation(
    donation_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get a specific donation by ID
    
    This endpoint returns details for a single donation.
    """
    try:
        donation = donation_service.get_donation_by_id(
            db=db,
            donation_id=donation_id,
            donor_id=current_user.user_id
        )
        
        return DonationResponse.model_validate(donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve donation"
        )


@router.get("/recurring/{recurring_donation_id}", response_model=RecurringDonationResponse)
def get_recurring_donation(
    recurring_donation_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get a specific recurring donation by ID
    
    This endpoint returns details for a single recurring donation.
    """
    try:
        recurring_donation = donation_service.get_recurring_donation_by_id(
            db=db,
            recurring_donation_id=recurring_donation_id,
            donor_id=current_user.user_id
        )
        
        return RecurringDonationResponse.model_validate(recurring_donation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving recurring donation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recurring donation"
        )


@router.post("/process-recurring")
def process_recurring_payments(
    db: Session = Depends(get_db)
):
    """
    Process all due recurring payments
    
    Requirements: 5.3, 5.4
    
    This endpoint should be called by a scheduler (e.g., cron job)
    to process recurring payments that are due.
    
    Note: In production, this should be protected by API key authentication
    and only accessible to internal services.
    """
    try:
        results = donation_service.process_due_recurring_payments(db=db)
        
        return {
            "status": "completed",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error processing recurring payments: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process recurring payments"
        )
