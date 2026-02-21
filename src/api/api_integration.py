"""API integration endpoints for NGO external access"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from src.database import get_db
from src.middleware.auth import get_current_active_user, require_role, AuthenticatedUser, get_api_key_user, APIKeyUser
from src.models.role import UserRole
from src.models.donation import Donation, DonationStatus
from src.models.donor import Donor
from src.models.campaign import Campaign
from src.models.api_key import APIKey
from src.services.api_key_service import APIKeyService
from src.services.webhook_service import WebhookService
from src.utils.rate_limiter import RateLimiter
from src.schemas.api_integration import (
    APIKeyCreate,
    APIKeyResponse,
    APIKeyUpdate,
    APIKeyList,
    WebhookCreate,
    WebhookResponse,
    WebhookUpdate,
    WebhookList,
    DonationAPIResponse,
    DonationListAPIResponse,
    DonationStatsAPIResponse
)
from src.utils.trace_logging import trace_execution, log_api_request
from datetime import datetime, timedelta
from sqlalchemy import func
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/integration", tags=["API Integration"])


# ============================================================================
# API Key Management Endpoints (for NGO users via JWT)
# ============================================================================

@router.post("/api-keys", response_model=APIKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    key_data: APIKeyCreate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Create a new API key for the authenticated NGO
    
    Requirements: 28.1, 28.2
    """
    try:
        api_key, full_key = APIKeyService.create_api_key(db, current_user.user_id, key_data)
        
        # Return response with full key (only time it's shown)
        response = APIKeyResponse.model_validate(api_key)
        response.api_key = full_key
        
        logger.info(f"API key created for NGO {current_user.user_id}: {api_key.id}")
        return response
    
    except Exception as e:
        logger.error(f"Failed to create API key: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create API key"
        )


@router.get("/api-keys", response_model=APIKeyList)
async def list_api_keys(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """List all API keys for the authenticated NGO
    
    Requirements: 28.1
    """
    keys = APIKeyService.get_api_keys_by_ngo(db, current_user.user_id)
    
    return APIKeyList(
        keys=[APIKeyResponse.model_validate(k) for k in keys],
        total=len(keys)
    )


@router.get("/api-keys/{key_id}", response_model=APIKeyResponse)
async def get_api_key(
    key_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Get details of a specific API key
    
    Requirements: 28.1
    """
    api_key = APIKeyService.get_api_key_by_id(db, key_id, current_user.user_id)
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    return APIKeyResponse.model_validate(api_key)


@router.patch("/api-keys/{key_id}", response_model=APIKeyResponse)
async def update_api_key(
    key_id: str,
    update_data: APIKeyUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Update an API key
    
    Requirements: 28.1
    """
    api_key = APIKeyService.update_api_key(db, key_id, current_user.user_id, update_data)
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    logger.info(f"API key updated: {key_id}")
    return APIKeyResponse.model_validate(api_key)


@router.post("/api-keys/{key_id}/revoke", response_model=APIKeyResponse)
async def revoke_api_key(
    key_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Revoke (deactivate) an API key
    
    Requirements: 28.1
    """
    api_key = APIKeyService.revoke_api_key(db, key_id, current_user.user_id)
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    logger.info(f"API key revoked: {key_id}")
    return APIKeyResponse.model_validate(api_key)


@router.delete("/api-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    key_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Delete an API key
    
    Requirements: 28.1
    """
    success = APIKeyService.delete_api_key(db, key_id, current_user.user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    logger.info(f"API key deleted: {key_id}")


# ============================================================================
# Webhook Management Endpoints (for NGO users via JWT)
# ============================================================================

@router.post("/webhooks", response_model=WebhookResponse, status_code=status.HTTP_201_CREATED)
async def create_webhook(
    webhook_data: WebhookCreate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Create a new webhook for the authenticated NGO
    
    Requirements: 28.1
    """
    try:
        webhook, secret = WebhookService.create_webhook(db, current_user.user_id, webhook_data)
        
        # Return response with secret (only time it's shown)
        response = WebhookResponse.model_validate(webhook)
        response.secret = secret
        
        logger.info(f"Webhook created for NGO {current_user.user_id}: {webhook.id}")
        return response
    
    except Exception as e:
        logger.error(f"Failed to create webhook: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create webhook"
        )


@router.get("/webhooks", response_model=WebhookList)
async def list_webhooks(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """List all webhooks for the authenticated NGO
    
    Requirements: 28.1
    """
    webhooks = WebhookService.get_webhooks_by_ngo(db, current_user.user_id)
    
    return WebhookList(
        webhooks=[WebhookResponse.model_validate(w) for w in webhooks],
        total=len(webhooks)
    )


@router.get("/webhooks/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Get details of a specific webhook
    
    Requirements: 28.1
    """
    webhook = WebhookService.get_webhook_by_id(db, webhook_id, current_user.user_id)
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return WebhookResponse.model_validate(webhook)


@router.patch("/webhooks/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: str,
    update_data: WebhookUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Update a webhook
    
    Requirements: 28.1
    """
    webhook = WebhookService.update_webhook(db, webhook_id, current_user.user_id, update_data)
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    logger.info(f"Webhook updated: {webhook_id}")
    return WebhookResponse.model_validate(webhook)


@router.delete("/webhooks/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook(
    webhook_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Delete a webhook
    
    Requirements: 28.1
    """
    success = WebhookService.delete_webhook(db, webhook_id, current_user.user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    logger.info(f"Webhook deleted: {webhook_id}")


# ============================================================================
# External API Endpoints (authenticated via API key)
# ============================================================================

async def check_rate_limit(api_key_user: APIKeyUser, db: Session):
    """Check rate limits for API key"""
    api_key = db.query(APIKey).filter(APIKey.id == api_key_user.api_key_id).first()
    if api_key:
        RateLimiter.check_api_key_rate_limit(
            api_key_user.api_key_id,
            api_key.rate_limit_per_minute,
            api_key.rate_limit_per_hour
        )


@router.get("/external/donations/stats", response_model=DonationStatsAPIResponse)
async def get_donation_stats_external(
    api_key_user: Annotated[APIKeyUser, Depends(get_api_key_user)],
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    campaign_id: Optional[str] = Query(None, description="Filter by campaign")
):
    """Get donation statistics via API key authentication
    
    Requirements: 28.2, 28.3, 28.4
    Property 102: API authentication
    Property 103: API JSON response format
    """
    # Check rate limits
    await check_rate_limit(api_key_user, db)
    
    # Build query for completed donations only
    query = db.query(Donation).filter(
        Donation.ngo_id == api_key_user.ngo_id,
        Donation.status == DonationStatus.COMPLETED
    )
    
    # Apply filters
    if start_date:
        query = query.filter(Donation.completed_at >= start_date)
    
    if end_date:
        query = query.filter(Donation.completed_at <= end_date)
    
    if campaign_id:
        query = query.filter(Donation.campaign_id == campaign_id)
    
    # Calculate statistics
    stats = db.query(
        func.count(Donation.id).label('total_donations'),
        func.sum(Donation.amount).label('total_amount'),
        func.avg(Donation.amount).label('average_donation'),
        func.count(func.distinct(Donation.donor_id)).label('unique_donors')
    ).filter(
        Donation.ngo_id == api_key_user.ngo_id,
        Donation.status == DonationStatus.COMPLETED
    )
    
    if start_date:
        stats = stats.filter(Donation.completed_at >= start_date)
    if end_date:
        stats = stats.filter(Donation.completed_at <= end_date)
    if campaign_id:
        stats = stats.filter(Donation.campaign_id == campaign_id)
    
    result = stats.first()
    
    # Count recurring vs one-time
    recurring_count = query.filter(Donation.is_recurring == True).count()
    one_time_count = query.filter(Donation.is_recurring == False).count()
    
    return DonationStatsAPIResponse(
        total_donations=result.total_donations or 0,
        total_amount=float(result.total_amount or 0),
        currency="INR",
        average_donation=float(result.average_donation or 0),
        unique_donors=result.unique_donors or 0,
        recurring_donations=recurring_count,
        one_time_donations=one_time_count
    )



@router.get("/external/donations", response_model=DonationListAPIResponse)
async def get_donations_external(
    api_key_user: Annotated[APIKeyUser, Depends(get_api_key_user)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    campaign_id: Optional[str] = Query(None, description="Filter by campaign"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date")
):
    """Get donations for the NGO via API key authentication
    
    Requirements: 28.2, 28.3, 28.4, 28.5
    Property 102: API authentication
    Property 103: API JSON response format
    Property 104: API rate limit error
    """
    # Check rate limits
    await check_rate_limit(api_key_user, db)
    
    # Build query
    query = db.query(Donation).filter(Donation.ngo_id == api_key_user.ngo_id)
    
    # Apply filters
    if status:
        try:
            query = query.filter(Donation.status == DonationStatus(status))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}"
            )
    
    if campaign_id:
        query = query.filter(Donation.campaign_id == campaign_id)
    
    if start_date:
        query = query.filter(Donation.created_at >= start_date)
    
    if end_date:
        query = query.filter(Donation.created_at <= end_date)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    donations = query.order_by(Donation.created_at.desc()).offset(offset).limit(page_size).all()
    
    # Build response
    donation_responses = []
    for donation in donations:
        # Get donor name if not anonymous
        donor_name = None
        if not donation.is_anonymous:
            donor = db.query(Donor).filter(Donor.id == donation.donor_id).first()
            if donor:
                donor_name = donor.name
        
        # Get campaign name if applicable
        campaign_name = None
        if donation.campaign_id:
            campaign = db.query(Campaign).filter(Campaign.id == donation.campaign_id).first()
            if campaign:
                campaign_name = campaign.name
        
        donation_responses.append(DonationAPIResponse(
            id=donation.id,
            transaction_id=donation.transaction_id,
            donor_name=donor_name,
            amount=donation.amount,
            currency=donation.currency,
            payment_method=donation.payment_method.value,
            status=donation.status.value,
            is_recurring=donation.is_recurring,
            campaign_id=donation.campaign_id,
            campaign_name=campaign_name,
            receipt_id=donation.receipt_id,
            completed_at=donation.completed_at,
            created_at=donation.created_at
        ))
    
    total_pages = (total + page_size - 1) // page_size
    
    return DonationListAPIResponse(
        donations=donation_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/external/donations/{donation_id}", response_model=DonationAPIResponse)
async def get_donation_external(
    donation_id: str,
    api_key_user: Annotated[APIKeyUser, Depends(get_api_key_user)],
    db: Session = Depends(get_db)
):
    """Get a specific donation by ID via API key authentication
    
    Requirements: 28.2, 28.3, 28.4
    Property 102: API authentication
    Property 103: API JSON response format
    """
    # Check rate limits
    await check_rate_limit(api_key_user, db)
    
    # Get donation
    donation = db.query(Donation).filter(
        Donation.id == donation_id,
        Donation.ngo_id == api_key_user.ngo_id
    ).first()
    
    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )
    
    # Get donor name if not anonymous
    donor_name = None
    if not donation.is_anonymous:
        donor = db.query(Donor).filter(Donor.id == donation.donor_id).first()
        if donor:
            donor_name = donor.name
    
    # Get campaign name if applicable
    campaign_name = None
    if donation.campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == donation.campaign_id).first()
        if campaign:
            campaign_name = campaign.name
    
    return DonationAPIResponse(
        id=donation.id,
        transaction_id=donation.transaction_id,
        donor_name=donor_name,
        amount=donation.amount,
        currency=donation.currency,
        payment_method=donation.payment_method.value,
        status=donation.status.value,
        is_recurring=donation.is_recurring,
        campaign_id=donation.campaign_id,
        campaign_name=campaign_name,
        receipt_id=donation.receipt_id,
        completed_at=donation.completed_at,
        created_at=donation.created_at
    )
