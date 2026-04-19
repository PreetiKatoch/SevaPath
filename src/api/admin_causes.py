"""Admin Causes API - CRUD endpoints for cause management"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated, Optional, List
from pydantic import BaseModel, Field

from src.database import get_db
from src.models.admin_user import AdminUser
from src.middleware.admin_auth import get_current_admin_user
from src.services.cause_service import CauseService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/causes", tags=["Admin Causes"])


class CreateCauseRequest(BaseModel):
    """Request schema for creating a cause"""
    cause_code: str = Field(..., min_length=1, max_length=50, description="Unique cause code")
    display_name: str = Field(..., min_length=1, max_length=100, description="Display name")
    description: Optional[str] = Field(None, description="Optional description")
    display_order: int = Field(1, ge=1, description="Display order (default: 1)")


class UpdateCauseRequest(BaseModel):
    """Request schema for updating a cause"""
    cause_code: Optional[str] = Field(None, min_length=1, max_length=50, description="Unique cause code")
    display_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Display name")
    description: Optional[str] = Field(None, description="Description")
    display_order: Optional[int] = Field(None, ge=1, description="Display order")
    is_active: Optional[bool] = Field(None, description="Active status")


class CauseResponse(BaseModel):
    """Response schema for cause"""
    id: str
    cause_code: str
    display_name: str
    description: Optional[str]
    is_active: bool
    display_order: int
    created_at: str


class CauseListResponse(BaseModel):
    """Response schema for cause list"""
    causes: List[CauseResponse]
    total: int
    limit: int
    offset: int


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool


@router.get("", response_model=CauseListResponse)
async def list_causes(
    request: Request,
    is_active: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    List causes with optional filters (Admin view - includes inactive)
    
    Query Parameters:
    - is_active: Filter by active status (default: all)
    - limit: Maximum number of results (default: 100)
    - offset: Number of results to skip (default: 0)
    
    Requirements: BR-1.3
    """
    try:
        cause_service = CauseService(db)
        
        # Get causes
        causes = cause_service.get_causes(
            is_active=is_active,
            limit=limit,
            offset=offset
        )
        
        # Get total count
        total = cause_service.count_causes(is_active=is_active)
        
        # Convert to response format
        cause_responses = [
            CauseResponse(**cause.to_dict())
            for cause in causes
        ]
        
        logger.info(
            f"Admin {current_admin.username} listed causes: "
            f"is_active={is_active}, count={len(causes)}"
        )
        
        return CauseListResponse(
            causes=cause_responses,
            total=total,
            limit=limit,
            offset=offset
        )
    
    except Exception as e:
        logger.error(f"Error listing causes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list causes: {str(e)}"
        )


@router.post("", response_model=CauseResponse, status_code=status.HTTP_201_CREATED)
async def create_cause(
    request: Request,
    cause_data: CreateCauseRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Create a new cause
    
    Requirements: BR-1.3, BR-1.9
    """
    try:
        cause_service = CauseService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Create cause
        cause = cause_service.create_cause(
            cause_code=cause_data.cause_code,
            display_name=cause_data.display_name,
            description=cause_data.description,
            display_order=cause_data.display_order,
            created_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} created cause: {cause.id} - "
            f"{cause.cause_code}"
        )
        
        return CauseResponse(**cause.to_dict())
    
    except ValueError as e:
        logger.warning(f"Validation error creating cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create cause: {str(e)}"
        )


@router.get("/{cause_id}", response_model=CauseResponse)
async def get_cause(
    cause_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get a cause by ID
    
    Requirements: BR-1.3
    """
    try:
        cause_service = CauseService(db)
        cause = cause_service.get_cause_by_id(cause_id)
        
        if not cause:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cause not found: {cause_id}"
            )
        
        logger.info(f"Admin {current_admin.username} retrieved cause: {cause_id}")
        
        return CauseResponse(**cause.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve cause: {str(e)}"
        )


@router.put("/{cause_id}", response_model=CauseResponse)
async def update_cause(
    request: Request,
    cause_id: str,
    cause_data: UpdateCauseRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update a cause
    
    Requirements: BR-1.3, BR-1.9
    """
    try:
        cause_service = CauseService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Convert to dict, excluding None values
        updates = cause_data.dict(exclude_none=True)
        
        if not updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        # Update cause
        cause = cause_service.update_cause(
            cause_id=cause_id,
            updates=updates,
            updated_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} updated cause: {cause_id}"
        )
        
        return CauseResponse(**cause.to_dict())
    
    except ValueError as e:
        logger.warning(f"Validation error updating cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update cause: {str(e)}"
        )


@router.delete("/{cause_id}", response_model=MessageResponse)
async def delete_cause(
    request: Request,
    cause_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Soft delete a cause (set is_active = False)
    
    Requirements: BR-1.3, BR-1.9
    """
    try:
        cause_service = CauseService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Delete cause
        cause_service.delete_cause(
            cause_id=cause_id,
            deleted_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} deleted cause: {cause_id}"
        )
        
        return MessageResponse(
            message=f"Cause {cause_id} deleted successfully",
            success=True
        )
    
    except ValueError as e:
        logger.warning(f"Error deleting cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error deleting cause: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete cause: {str(e)}"
        )
