"""Admin Remedies API - CRUD endpoints for remedy management"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated, Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, validator

from src.database import get_db
from src.models.admin_user import AdminUser
from src.middleware.admin_auth import get_current_admin_user
from src.services.remedy_service import RemedyService, VALID_PLANETS
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/remedies", tags=["Admin Remedies"])


class CreateRemedyRequest(BaseModel):
    """Request schema for creating a remedy"""
    planet: str = Field(..., description="Planet name (one of 9 Navagraha)")
    item: str = Field(..., min_length=1, max_length=100, description="Remedy item name")
    quantity: str = Field(..., min_length=1, max_length=50, description="Quantity")
    unit: str = Field(..., min_length=1, max_length=20, description="Unit of measurement")
    recipient_type: Optional[str] = Field(None, max_length=100, description="Recipient type (optional)")
    base_price_inr: Decimal = Field(..., gt=0, description="Base price in INR (must be > 0)")
    priority: int = Field(..., ge=1, le=99, description="Priority (1-99)")
    
    @validator('planet')
    def validate_planet(cls, v):
        if v not in VALID_PLANETS:
            raise ValueError(f"Planet must be one of: {', '.join(VALID_PLANETS)}")
        return v


class UpdateRemedyRequest(BaseModel):
    """Request schema for updating a remedy"""
    planet: Optional[str] = Field(None, description="Planet name (one of 9 Navagraha)")
    item: Optional[str] = Field(None, min_length=1, max_length=100, description="Remedy item name")
    quantity: Optional[str] = Field(None, min_length=1, max_length=50, description="Quantity")
    unit: Optional[str] = Field(None, min_length=1, max_length=20, description="Unit of measurement")
    recipient_type: Optional[str] = Field(None, max_length=100, description="Recipient type")
    base_price_inr: Optional[Decimal] = Field(None, gt=0, description="Base price in INR")
    priority: Optional[int] = Field(None, ge=1, le=99, description="Priority (1-99)")
    is_active: Optional[bool] = Field(None, description="Active status")
    
    @validator('planet')
    def validate_planet(cls, v):
        if v is not None and v not in VALID_PLANETS:
            raise ValueError(f"Planet must be one of: {', '.join(VALID_PLANETS)}")
        return v


class RemedyResponse(BaseModel):
    """Response schema for remedy"""
    id: str
    planet: str
    item: str
    quantity: str
    unit: str
    recipient_type: Optional[str]
    base_price_inr: float
    priority: int
    is_active: bool
    created_by: Optional[str]
    created_at: str
    updated_at: str


class RemedyListResponse(BaseModel):
    """Response schema for remedy list"""
    remedies: List[RemedyResponse]
    total: int
    limit: int
    offset: int


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool


@router.get("", response_model=RemedyListResponse)
async def list_remedies(
    request: Request,
    planet: Optional[str] = None,
    is_active: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    List remedies with optional filters
    
    Query Parameters:
    - planet: Filter by planet name
    - is_active: Filter by active status (default: all)
    - limit: Maximum number of results (default: 100)
    - offset: Number of results to skip (default: 0)
    
    Requirements: BR-1.2
    """
    try:
        remedy_service = RemedyService(db)
        
        # Get remedies
        remedies = remedy_service.get_remedies(
            planet=planet,
            is_active=is_active,
            limit=limit,
            offset=offset
        )
        
        # Get total count
        total = remedy_service.count_remedies(planet=planet, is_active=is_active)
        
        # Convert to response format
        remedy_responses = [
            RemedyResponse(**remedy.to_dict())
            for remedy in remedies
        ]
        
        logger.info(
            f"Admin {current_admin.username} listed remedies: "
            f"planet={planet}, is_active={is_active}, count={len(remedies)}"
        )
        
        return RemedyListResponse(
            remedies=remedy_responses,
            total=total,
            limit=limit,
            offset=offset
        )
    
    except Exception as e:
        logger.error(f"Error listing remedies: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list remedies: {str(e)}"
        )


@router.post("", response_model=RemedyResponse, status_code=status.HTTP_201_CREATED)
async def create_remedy(
    request: Request,
    remedy_data: CreateRemedyRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Create a new remedy
    
    Requirements: BR-1.2, BR-1.9
    """
    try:
        remedy_service = RemedyService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Create remedy
        remedy = remedy_service.create_remedy(
            planet=remedy_data.planet,
            item=remedy_data.item,
            quantity=remedy_data.quantity,
            unit=remedy_data.unit,
            base_price_inr=remedy_data.base_price_inr,
            priority=remedy_data.priority,
            recipient_type=remedy_data.recipient_type,
            created_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} created remedy: {remedy.id} - "
            f"{remedy.planet} - {remedy.item}"
        )
        
        return RemedyResponse(**remedy.to_dict())
    
    except ValueError as e:
        logger.warning(f"Validation error creating remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create remedy: {str(e)}"
        )


@router.get("/{remedy_id}", response_model=RemedyResponse)
async def get_remedy(
    remedy_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get a remedy by ID
    
    Requirements: BR-1.2
    """
    try:
        remedy_service = RemedyService(db)
        remedy = remedy_service.get_remedy_by_id(remedy_id)
        
        if not remedy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Remedy not found: {remedy_id}"
            )
        
        logger.info(f"Admin {current_admin.username} retrieved remedy: {remedy_id}")
        
        return RemedyResponse(**remedy.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve remedy: {str(e)}"
        )


@router.put("/{remedy_id}", response_model=RemedyResponse)
async def update_remedy(
    request: Request,
    remedy_id: str,
    remedy_data: UpdateRemedyRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update a remedy
    
    Requirements: BR-1.2, BR-1.9
    """
    try:
        remedy_service = RemedyService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Convert to dict, excluding None values
        updates = remedy_data.dict(exclude_none=True)
        
        if not updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        # Update remedy
        remedy = remedy_service.update_remedy(
            remedy_id=remedy_id,
            updates=updates,
            updated_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} updated remedy: {remedy_id}"
        )
        
        return RemedyResponse(**remedy.to_dict())
    
    except ValueError as e:
        logger.warning(f"Validation error updating remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update remedy: {str(e)}"
        )


@router.delete("/{remedy_id}", response_model=MessageResponse)
async def delete_remedy(
    request: Request,
    remedy_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Soft delete a remedy (set is_active = False)
    
    Requirements: BR-1.2, BR-1.9
    """
    try:
        remedy_service = RemedyService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Delete remedy
        remedy_service.delete_remedy(
            remedy_id=remedy_id,
            deleted_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} deleted remedy: {remedy_id}"
        )
        
        return MessageResponse(
            message=f"Remedy {remedy_id} deleted successfully",
            success=True
        )
    
    except ValueError as e:
        logger.warning(f"Error deleting remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error deleting remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete remedy: {str(e)}"
        )
