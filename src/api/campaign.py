"""Campaign API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from src.database import get_db
from src.middleware.auth import get_current_user
from src.models.ngo import NGO
from src.models.campaign import CampaignStatus
from src.services.campaign_service import campaign_service
from src.schemas.campaign import (
    CampaignCreateRequest,
    CampaignUpdateRequest,
    CampaignResponse,
    CampaignListResponse,
    CampaignNotificationRequest,
    CampaignNotificationResponse
)
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
def create_campaign(
    request: CampaignCreateRequest,
    db: Session = Depends(get_db),
    current_user: NGO = Depends(get_current_user)
):
    """
    Create a new campaign
    
    Requirements: 16.1, 16.2, 16.3
    
    This endpoint:
    - Validates campaign data
    - Creates campaign with unique identifier
    - Sets initial status to ACTIVE
    - Logs campaign creation
    """
    try:
        # Ensure NGO can only create campaigns for themselves
        if request.ngo_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot create campaign for another NGO"
            )
        
        campaign = campaign_service.create_campaign(
            db=db,
            ngo_id=request.ngo_id,
            name=request.name,
            cause=request.cause,
            target_amount=request.target_amount,
            start_date=request.start_date,
            end_date=request.end_date,
            description=request.description,
            receipt_template_id=request.receipt_template_id
        )
        
        return CampaignResponse.from_orm(campaign)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create campaign"
        )


@router.get("", response_model=CampaignListResponse)
@trace_execution
def list_campaigns(
    ngo_id: Optional[str] = Query(None, description="Filter by NGO ID"),
    cause: Optional[str] = Query(None, description="Filter by cause"),
    status: Optional[CampaignStatus] = Query(None, description="Filter by status"),
    active_only: bool = Query(False, description="Only return active campaigns"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """
    List campaigns with filtering
    
    Requirements: 16.1
    
    This endpoint:
    - Returns campaigns with optional filtering
    - Supports pagination
    - Can filter by NGO, cause, status
    """
    try:
        result = campaign_service.list_campaigns(
            db=db,
            ngo_id=ngo_id,
            cause=cause,
            status=status,
            active_only=active_only,
            limit=limit,
            offset=offset
        )
        
        return CampaignListResponse(
            campaigns=[CampaignResponse.from_orm(c) for c in result["campaigns"]],
            total_count=result["total_count"],
            limit=result["limit"],
            offset=result["offset"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing campaigns: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list campaigns"
        )


@router.get("/{campaign_id}", response_model=CampaignResponse)
@trace_execution
def get_campaign(
    campaign_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific campaign by ID
    
    This endpoint returns details for a single campaign.
    """
    try:
        campaign = campaign_service.get_campaign(
            db=db,
            campaign_id=campaign_id
        )
        
        return CampaignResponse.from_orm(campaign)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving campaign: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve campaign"
        )


@router.put("/{campaign_id}", response_model=CampaignResponse)
@trace_execution
def update_campaign(
    campaign_id: str,
    request: CampaignUpdateRequest,
    db: Session = Depends(get_db),
    current_user: NGO = Depends(get_current_user)
):
    """
    Update an existing campaign
    
    Requirements: 16.2
    
    This endpoint:
    - Updates campaign details
    - Validates ownership
    - Logs campaign updates
    """
    try:
        campaign = campaign_service.update_campaign(
            db=db,
            campaign_id=campaign_id,
            ngo_id=current_user.id,
            name=request.name,
            description=request.description,
            target_amount=request.target_amount,
            end_date=request.end_date,
            status=request.status,
            receipt_template_id=request.receipt_template_id
        )
        
        return CampaignResponse.from_orm(campaign)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating campaign: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update campaign"
        )


@router.post("/{campaign_id}/notify", response_model=CampaignNotificationResponse)
@trace_execution
def send_campaign_update(
    campaign_id: str,
    request: CampaignNotificationRequest,
    db: Session = Depends(get_db),
    current_user: NGO = Depends(get_current_user)
):
    """
    Send update notification to donors who opted in for campaign updates
    
    Requirements: 16.5
    
    This endpoint:
    - Validates campaign ownership
    - Sends notifications to opted-in donors
    - Logs notification activity
    """
    try:
        # Ensure campaign_id matches request
        if campaign_id != request.campaign_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Campaign ID mismatch"
            )
        
        result = campaign_service.send_campaign_update(
            db=db,
            campaign_id=campaign_id,
            ngo_id=current_user.id,
            message=request.message
        )
        
        return CampaignNotificationResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending campaign update: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send campaign update"
        )


@router.post("/close-expired", response_model=dict)
@trace_execution
def close_expired_campaigns(
    db: Session = Depends(get_db)
):
    """
    Automatically close campaigns that have passed their end date
    
    Requirements: 16.4
    
    This endpoint should be called by a scheduler (e.g., cron job)
    to automatically close expired campaigns.
    
    Note: In production, this should be protected by API key authentication
    and only accessible to internal services.
    """
    try:
        closed_ids = campaign_service.close_expired_campaigns(db=db)
        
        return {
            "status": "completed",
            "closed_campaigns": closed_ids,
            "count": len(closed_ids)
        }
        
    except Exception as e:
        logger.error(f"Error closing expired campaigns: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to close expired campaigns"
        )
