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
from src.utils.trace_logging import trace_execution, log_api_request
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
@trace_execution
def create_one_time_donation(
    request: OneTimeDonationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Create a one-time donation
    
    Requirements: 5.1, 7.1, 7.2, 7.3, 7.4, 11.5, 18.1, 18.4, 26.1
    
    This endpoint:
    - Validates donor, NGO, and campaign
    - Creates donation record
    - Initiates payment session
    - Stores dasha fields if provided
    - Stores family_member_id if provided (beneficiary)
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
            recurring_donation_id=request.recurring_donation_id,
            family_member_id=request.family_member_id,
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
@trace_execution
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


@router.get("/ngo/me", response_model=DonationHistoryResponse)
@trace_execution
def get_ngo_donations(
    status_filter: Optional[DonationStatus] = Query(None, alias="status", description="Filter by status"),
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get donations received by the authenticated NGO.
    
    This endpoint is for NGO users to see donations made to their organization.
    Filters by ngo_id = current_user.user_id (the logged-in NGO).
    """
    try:
        from src.models.role import UserRole
        
        # Verify the user is an NGO
        if current_user.role != UserRole.NGO:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only NGO users can access this endpoint"
            )
        
        ngo_id = current_user.user_id
        
        # Build query
        query = db.query(Donation).filter(Donation.ngo_id == ngo_id)
        
        # Apply filters
        if status_filter:
            query = query.filter(Donation.status == status_filter)
        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            from datetime import datetime as dt, timedelta
            end_datetime = dt.combine(end_date, dt.max.time())
            query = query.filter(Donation.created_at <= end_datetime)
        
        # Get total count
        total_count = query.count()
        
        # Apply pagination and ordering
        donations = query.order_by(Donation.created_at.desc()).offset(offset).limit(limit).all()
        
        # Convert to response using DonationResponse.from_attributes
        from src.schemas.donation import DonationResponse as DR
        donation_responses = []
        for d in donations:
            try:
                resp = DR(
                    id=d.id,
                    transaction_id=d.transaction_id,
                    donor_id=d.donor_id,
                    ngo_id=d.ngo_id,
                    campaign_id=d.campaign_id,
                    amount=d.amount,
                    currency=d.currency or "INR",
                    payment_method=d.payment_method,
                    payment_gateway=d.payment_gateway or "",
                    status=d.status,
                    is_recurring=d.is_recurring or False,
                    is_anonymous=d.is_anonymous or False,
                    recurring_donation_id=d.recurring_donation_id,
                    receipt_id=d.receipt_id,
                    dasha_planet=getattr(d, 'dasha_planet', None),
                    is_dasha_remedy=getattr(d, 'is_dasha_remedy', False),
                    remedy_item_name=getattr(d, 'remedy_item_name', None),
                    family_member_id=getattr(d, 'family_member_id', None),
                    created_at=d.created_at,
                    updated_at=d.updated_at
                )
                donation_responses.append(resp)
            except Exception as e:
                logger.warning(f"Error converting donation {d.id}: {e}")
                continue
        
        logger.info(f"NGO {ngo_id} retrieved {len(donation_responses)} donations (total: {total_count})")
        
        return DonationHistoryResponse(
            donations=donation_responses,
            total_count=total_count,
            limit=limit,
            offset=offset
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching NGO donations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch donations: {str(e)}"
        )


@router.get("", response_model=DonationHistoryResponse)
@router.get("/history", response_model=DonationHistoryResponse)
@trace_execution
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
    family_member_id: Optional[str] = Query(None, description="Filter by family member beneficiary"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get donation history with filtering
    
    Requirements: 5.2, 7.1, 7.2, 8.1, 8.2, 8.3, 8.4, 8.5
    
    This endpoint:
    - Returns all donations for the authenticated donor
    - Supports filtering by NGO, campaign, status, date range, amount, dasha fields, and family member
    - Includes family member name and relationship in response (Requirements: 8.2, 8.5)
    - Returns donations for soft-deleted family members with their names (Requirement: 8.5)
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
            family_member_id=family_member_id,
            limit=limit,
            offset=offset
        )
        
        # Manually construct donation responses to ensure NGO and family member data is included
        donation_responses = []
        for d in result["donations"]:
            # Debug: Log NGO and family member data
            logger.info(f"Processing donation {d.id}, NGO: {d.ngo}, NGO ID: {d.ngo_id}")
            if d.ngo:
                logger.info(f"NGO name: {d.ngo.name}, causes: {d.ngo.causes}")
            else:
                logger.warning(f"Donation {d.id} has no NGO object!")
            
            if d.family_member:
                logger.info(f"Family member: {d.family_member.name}, relationship: {d.family_member.relationship_type}")
            
            # Convert donation to dict
            donation_dict = {
                "id": d.id,
                "transaction_id": d.transaction_id,
                "donor_id": d.donor_id,
                "ngo_id": d.ngo_id,
                "campaign_id": d.campaign_id,
                "amount": d.amount,
                "currency": d.currency,
                "payment_method": d.payment_method,
                "payment_gateway": d.payment_gateway,
                "status": d.status,
                "is_recurring": d.is_recurring,
                "is_anonymous": d.is_anonymous,
                "receipt_id": d.receipt_id,
                "completed_at": d.completed_at,
                "created_at": d.created_at,
                "updated_at": d.updated_at,
                "dasha_planet": d.dasha_planet,
                "is_dasha_remedy": d.is_dasha_remedy,
                "remedy_item_name": d.remedy_item_name,
                "mahadasha_planet": d.dasha_planet,  # Alias for backward compatibility
                "antardasha_planet": None,
                "recurring_donation_id": d.recurring_donation_id,
                "next_payment_date": None,
                "family_member_id": d.family_member_id,
                "family_member_name": None,
                "family_member_relationship": None,
            }
            
            # Add NGO data if available
            if d.ngo:
                donation_dict["ngo"] = {
                    "id": d.ngo.id,
                    "name": d.ngo.name,
                    "causes": d.ngo.causes,
                    "city": d.ngo.city,
                    "state": d.ngo.state,
                }
                logger.info(f"Added NGO data to response: {donation_dict['ngo']}")
            else:
                donation_dict["ngo"] = None
                logger.warning(f"No NGO data for donation {d.id}")
            
            # Add family member data if available (Requirements: 8.2, 8.5)
            if d.family_member:
                donation_dict["family_member_name"] = d.family_member.name
                donation_dict["family_member_relationship"] = d.family_member.relationship_type.value
                logger.info(f"Added family member data: {donation_dict['family_member_name']}")
            
            # Add recurring donation data if available
            if d.recurring_donation:
                donation_dict["next_payment_date"] = d.recurring_donation.next_payment_date
                logger.info(f"Added recurring donation data: next_payment_date={d.recurring_donation.next_payment_date}")
            
            donation_responses.append(DonationResponse(**donation_dict))
        
        logger.info(f"Returning {len(donation_responses)} donations with NGO and family member data")
        
        return DonationHistoryResponse(
            donations=donation_responses,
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
@trace_execution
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
