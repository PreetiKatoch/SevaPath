"""Admin NGOs API - Search and filter endpoints for NGO management"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated, Optional, List
from pydantic import BaseModel, Field
from decimal import Decimal

from src.database import get_db
from src.models.admin_user import AdminUser
from src.middleware.admin_auth import get_current_admin_user
from src.services.admin_ngo_service import AdminNGOService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/ngos", tags=["Admin NGOs"])


class NGOResponse(BaseModel):
    """Response schema for NGO"""
    id: str
    registration_number: str
    pan: str
    name: str
    description: Optional[str]
    address: Optional[str]
    city: str
    state: str
    phone_number: str
    email: Optional[str]
    website: Optional[str]
    causes: List[str]
    status: str
    kyc_status: Optional[str]
    rating_overall: float
    is_active: bool
    created_at: str
    updated_at: str


class NGOListResponse(BaseModel):
    """Response schema for NGO list with pagination"""
    ngos: List[NGOResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UpdateNGORequest(BaseModel):
    """Request schema for updating an NGO"""
    name: Optional[str] = Field(None, min_length=1, max_length=300, description="NGO name")
    description: Optional[str] = Field(None, max_length=2000, description="NGO description")
    address: Optional[str] = Field(None, max_length=500, description="Address")
    city: Optional[str] = Field(None, min_length=1, max_length=100, description="City")
    state: Optional[str] = Field(None, min_length=1, max_length=100, description="State")
    phone_number: Optional[str] = Field(None, min_length=10, max_length=20, description="Phone number")
    email: Optional[str] = Field(None, max_length=255, description="Email address")
    website: Optional[str] = Field(None, max_length=255, description="Website URL")
    causes: Optional[List[str]] = Field(None, min_items=1, max_items=3, description="List of causes (1-3)")


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool


@router.get("", response_model=NGOListResponse)
async def search_ngos(
    request: Request,
    query: Optional[str] = None,
    status_filter: Optional[str] = None,
    cause: Optional[str] = None,
    kyc_status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Search and filter NGOs with pagination
    
    Query Parameters:
    - query: Search by name or registration_number (partial match, case-insensitive)
    - status_filter: Filter by NGO status (pending, approved, rejected)
    - cause: Filter by cause (NGOs with this cause in their causes array)
    - kyc_status: Filter by KYC status (pending, verified, expired, rejected)
    - page: Page number (default 1)
    - page_size: Items per page (default 20, max 100)
    
    Requirements: BR-1.4
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Cap page_size at 100
        actual_page_size = min(page_size, 100)
        
        # Search NGOs
        ngos, total = ngo_service.search_ngos(
            query=query,
            status=status_filter,
            cause=cause,
            kyc_status=kyc_status,
            page=page,
            page_size=actual_page_size
        )
        
        # Calculate total pages
        total_pages = (total + actual_page_size - 1) // actual_page_size if total > 0 else 0
        
        # Convert to response format
        ngo_responses = []
        for ngo in ngos:
            ngo_responses.append(NGOResponse(
                id=ngo.id,
                registration_number=ngo.registration_number,
                pan=ngo.pan,
                name=ngo.name,
                description=ngo.description,
                address=ngo.address,
                city=ngo.city,
                state=ngo.state,
                phone_number=ngo.phone_number,
                email=ngo.email,
                website=ngo.website,
                causes=ngo.causes if isinstance(ngo.causes, list) else [],
                status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
                kyc_status=ngo.kyc_status,
                rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
                is_active=ngo.is_active,
                created_at=ngo.created_at.isoformat() if ngo.created_at else "",
                updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
            ))
        
        logger.info(
            f"Admin {current_admin.username} searched NGOs: "
            f"query={query}, status={status_filter}, cause={cause}, "
            f"kyc_status={kyc_status}, page={page}, results={len(ngos)}"
        )
        
        return NGOListResponse(
            ngos=ngo_responses,
            total=total,
            page=page,
            page_size=actual_page_size,
            total_pages=total_pages
        )
    
    except Exception as e:
        logger.error(f"Error searching NGOs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search NGOs: {str(e)}"
        )


@router.get("/{ngo_id}", response_model=NGOResponse)
async def get_ngo(
    ngo_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get NGO details by ID
    
    Requirements: BR-1
    """
    try:
        ngo_service = AdminNGOService(db)
        ngo = ngo_service.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"NGO not found: {ngo_id}"
            )
        
        logger.info(f"Admin {current_admin.username} retrieved NGO: {ngo_id}")
        
        return NGOResponse(
            id=ngo.id,
            registration_number=ngo.registration_number,
            pan=ngo.pan,
            name=ngo.name,
            description=ngo.description,
            address=ngo.address,
            city=ngo.city,
            state=ngo.state,
            phone_number=ngo.phone_number,
            email=ngo.email,
            website=ngo.website,
            causes=ngo.causes if isinstance(ngo.causes, list) else [],
            status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
            kyc_status=ngo.kyc_status,
            rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
            is_active=ngo.is_active,
            created_at=ngo.created_at.isoformat() if ngo.created_at else "",
            updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve NGO: {str(e)}"
        )


@router.put("/{ngo_id}", response_model=NGOResponse)
async def update_ngo(
    request: Request,
    ngo_id: str,
    ngo_data: UpdateNGORequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update NGO details
    
    Updates: name, description, address, city, state, phone, email, website, causes
    
    Requirements: BR-1
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Convert to dict, excluding None values
        updates = ngo_data.dict(exclude_none=True)
        
        if len(updates) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        # Update NGO
        ngo = ngo_service.update_ngo(
            ngo_id=ngo_id,
            updates=updates,
            updated_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Admin {current_admin.username} updated NGO: {ngo_id}")
        
        return NGOResponse(
            id=ngo.id,
            registration_number=ngo.registration_number,
            pan=ngo.pan,
            name=ngo.name,
            description=ngo.description,
            address=ngo.address,
            city=ngo.city,
            state=ngo.state,
            phone_number=ngo.phone_number,
            email=ngo.email,
            website=ngo.website,
            causes=ngo.causes if isinstance(ngo.causes, list) else [],
            status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
            kyc_status=ngo.kyc_status,
            rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
            is_active=ngo.is_active,
            created_at=ngo.created_at.isoformat() if ngo.created_at else "",
            updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
        )
    
    except HTTPException:
        # Re-raise HTTPExceptions (like our 400 error for empty updates)
        raise
    except ValueError as e:
        logger.warning(f"Validation error updating NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update NGO: {str(e)}"
        )


@router.delete("/{ngo_id}", response_model=MessageResponse)
async def delete_ngo(
    request: Request,
    ngo_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Soft delete NGO (set is_active = False)
    
    Requirements: BR-1
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Delete NGO
        ngo_service.delete_ngo(
            ngo_id=ngo_id,
            deleted_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Admin {current_admin.username} deleted NGO: {ngo_id}")
        
        return MessageResponse(
            message=f"NGO {ngo_id} deleted successfully",
            success=True
        )
    
    except ValueError as e:
        logger.warning(f"Error deleting NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error deleting NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete NGO: {str(e)}"
        )


class ApproveNGORequest(BaseModel):
    """Request schema for approving an NGO (empty body)"""
    pass


class RejectNGORequest(BaseModel):
    """Request schema for rejecting an NGO"""
    reason: str = Field(..., min_length=10, description="Rejection reason (min 10 characters)")


@router.post("/{ngo_id}/approve", response_model=NGOResponse)
async def approve_ngo(
    request: Request,
    ngo_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Approve an NGO (change status from pending to approved)
    
    - Changes NGO status from 'pending' to 'approved'
    - Sends email notification to NGO
    - Logs action in audit log
    - Requires admin authentication
    
    Requirements: BR-1.5
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Approve NGO
        ngo = ngo_service.approve_ngo(
            ngo_id=ngo_id,
            approved_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Send email notification
        if ngo.email:
            from src.services.email_service import EmailService
            email_service = EmailService()
            email_service.send_ngo_approval_email(ngo.email, ngo.name)
        
        logger.info(f"Admin {current_admin.username} approved NGO: {ngo_id}")
        
        return NGOResponse(
            id=ngo.id,
            registration_number=ngo.registration_number,
            pan=ngo.pan,
            name=ngo.name,
            description=ngo.description,
            address=ngo.address,
            city=ngo.city,
            state=ngo.state,
            phone_number=ngo.phone_number,
            email=ngo.email,
            website=ngo.website,
            causes=ngo.causes if isinstance(ngo.causes, list) else [],
            status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
            kyc_status=ngo.kyc_status,
            rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
            is_active=ngo.is_active,
            created_at=ngo.created_at.isoformat() if ngo.created_at else "",
            updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
        )
    
    except ValueError as e:
        logger.warning(f"Error approving NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error approving NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve NGO: {str(e)}"
        )


@router.post("/{ngo_id}/reject", response_model=NGOResponse)
async def reject_ngo(
    request: Request,
    ngo_id: str,
    reject_data: RejectNGORequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Reject an NGO (change status from pending to rejected)
    
    - Changes NGO status from 'pending' to 'rejected'
    - Requires rejection reason (min 10 characters)
    - Sends email notification to NGO with reason
    - Logs action in audit log with reason
    - Requires admin authentication
    
    Requirements: BR-1.5
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Reject NGO
        ngo = ngo_service.reject_ngo(
            ngo_id=ngo_id,
            rejected_by=current_admin.id,
            reason=reject_data.reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Send email notification with reason
        if ngo.email:
            from src.services.email_service import EmailService
            email_service = EmailService()
            email_service.send_ngo_rejection_email(ngo.email, ngo.name, reject_data.reason)
        
        logger.info(f"Admin {current_admin.username} rejected NGO: {ngo_id}")
        
        return NGOResponse(
            id=ngo.id,
            registration_number=ngo.registration_number,
            pan=ngo.pan,
            name=ngo.name,
            description=ngo.description,
            address=ngo.address,
            city=ngo.city,
            state=ngo.state,
            phone_number=ngo.phone_number,
            email=ngo.email,
            website=ngo.website,
            causes=ngo.causes if isinstance(ngo.causes, list) else [],
            status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
            kyc_status=ngo.kyc_status,
            rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
            is_active=ngo.is_active,
            created_at=ngo.created_at.isoformat() if ngo.created_at else "",
            updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
        )
    
    except ValueError as e:
        logger.warning(f"Error rejecting NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error rejecting NGO: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject NGO: {str(e)}"
        )



# ============================================================================
# NGO Remedy Mapping Endpoints
# ============================================================================

class MapRemedyRequest(BaseModel):
    """Request schema for mapping NGO to remedy"""
    remedy_id: str = Field(..., description="Remedy ID to map")
    mapping_reason: str = Field(..., min_length=10, description="Reason for mapping (min 10 characters)")


class MappingResponse(BaseModel):
    """Response schema for NGO remedy mapping"""
    id: str
    ngo_id: str
    remedy_id: str
    planet: Optional[str] = None
    remedy_item: Optional[str] = None
    remedy_quantity: Optional[str] = None
    remedy_unit: Optional[str] = None
    status: str
    mapped_by: Optional[str] = None
    mapped_at: str
    mapping_reason: str
    is_active: bool


class MappingListResponse(BaseModel):
    """Response schema for list of mappings"""
    mappings: List[MappingResponse]
    total: int


@router.post("/{ngo_id}/map-remedy", response_model=MappingResponse)
async def map_ngo_to_remedy(
    request: Request,
    ngo_id: str,
    mapping_data: MapRemedyRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Map an NGO to a remedy (admin-controlled)
    
    - NGO must be approved before mapping
    - Remedy must be active
    - Cannot create duplicate mappings (ngo_id + remedy_id unique)
    - Mapping reason required (min 10 characters)
    - Logs action in audit log
    
    Requirements: BR-1.6
    """
    try:
        from src.services.ngo_remedy_mapping_service import NGORemedyMappingService
        
        mapping_service = NGORemedyMappingService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Create mapping
        mapping = mapping_service.map_ngo_to_remedy(
            ngo_id=ngo_id,
            remedy_id=mapping_data.remedy_id,
            mapped_by=current_admin.id,
            mapping_reason=mapping_data.mapping_reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} mapped NGO {ngo_id} to remedy {mapping_data.remedy_id}. "
            f"Mapping ID: {mapping.id}"
        )
        
        # Look up remedy details for response
        planet = None
        remedy_item = None
        remedy_quantity = None
        remedy_unit = None
        try:
            from src.models.remedy import Remedy
            remedy = db.query(Remedy).filter(Remedy.id == mapping.remedy_id).first()
            if remedy:
                planet = remedy.planet
                remedy_item = remedy.item
                remedy_quantity = remedy.quantity
                remedy_unit = remedy.unit
        except Exception as e:
            logger.warning(f"Could not load remedy details for response: {e}")
        
        return MappingResponse(
            id=mapping.id,
            ngo_id=mapping.ngo_id,
            remedy_id=mapping.remedy_id,
            planet=planet,
            remedy_item=remedy_item,
            remedy_quantity=remedy_quantity,
            remedy_unit=remedy_unit,
            status=mapping.status,
            mapped_by=mapping.mapped_by,
            mapped_at=mapping.mapped_at.isoformat() if mapping.mapped_at else "",
            mapping_reason=mapping.mapping_reason,
            is_active=mapping.is_active
        )
    
    except ValueError as e:
        logger.warning(f"Error mapping NGO to remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error mapping NGO to remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to map NGO to remedy: {str(e)}"
        )


class UnmapRemedyRequest(BaseModel):
    """Request schema for unmapping NGO from remedy"""
    reason: str = Field(..., min_length=10, description="Reason for unmapping (min 10 characters)")


@router.delete("/{ngo_id}/mappings/{mapping_id}", response_model=MessageResponse)
async def unmap_ngo_from_remedy(
    request: Request,
    ngo_id: str,
    mapping_id: str,
    unmap_data: UnmapRemedyRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Unmap an NGO from a remedy (soft delete)
    
    - Requires unmapping reason (min 10 characters)
    - Soft deletes the mapping (sets is_active = False)
    - Logs action in audit log
    
    Requirements: BR-1.6
    """
    try:
        from src.services.ngo_remedy_mapping_service import NGORemedyMappingService
        
        mapping_service = NGORemedyMappingService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Unmap
        mapping_service.unmap_ngo_from_remedy(
            mapping_id=mapping_id,
            unmapped_by=current_admin.id,
            reason=unmap_data.reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Admin {current_admin.username} unmapped NGO {ngo_id} from remedy. "
            f"Mapping ID: {mapping_id}"
        )
        
        return MessageResponse(
            message=f"Mapping {mapping_id} unmapped successfully",
            success=True
        )
    
    except ValueError as e:
        logger.warning(f"Error unmapping NGO from remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error unmapping NGO from remedy: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unmap NGO from remedy: {str(e)}"
        )


@router.get("/{ngo_id}/mappings", response_model=MappingListResponse)
async def get_ngo_mappings(
    ngo_id: str,
    include_inactive: bool = False,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get all remedy mappings for an NGO
    
    Query Parameters:
    - include_inactive: Whether to include inactive mappings (default: False)
    
    Requirements: BR-1.6
    """
    try:
        from src.services.ngo_remedy_mapping_service import NGORemedyMappingService
        
        mapping_service = NGORemedyMappingService(db)
        
        # Get mappings
        mappings = mapping_service.get_mappings_for_ngo(
            ngo_id=ngo_id,
            include_inactive=include_inactive
        )
        
        # Convert to response format with remedy details
        mapping_responses = []
        for mapping in mappings:
            # Look up remedy details
            planet = None
            remedy_item = None
            remedy_quantity = None
            remedy_unit = None
            try:
                from src.models.remedy import Remedy
                remedy = db.query(Remedy).filter(Remedy.id == mapping.remedy_id).first()
                if remedy:
                    planet = remedy.planet
                    remedy_item = remedy.item
                    remedy_quantity = remedy.quantity
                    remedy_unit = remedy.unit
            except Exception as e:
                logger.warning(f"Could not load remedy details for {mapping.remedy_id}: {e}")
            
            mapping_responses.append(MappingResponse(
                id=mapping.id,
                ngo_id=mapping.ngo_id,
                remedy_id=mapping.remedy_id,
                planet=planet,
                remedy_item=remedy_item,
                remedy_quantity=remedy_quantity,
                remedy_unit=remedy_unit,
                status=mapping.status,
                mapped_by=mapping.mapped_by,
                mapped_at=mapping.mapped_at.isoformat() if mapping.mapped_at else "",
                mapping_reason=mapping.mapping_reason,
                is_active=mapping.is_active
            ))
        
        logger.info(
            f"Admin {current_admin.username} retrieved {len(mappings)} mappings for NGO {ngo_id}"
        )
        
        return MappingListResponse(
            mappings=mapping_responses,
            total=len(mappings)
        )
    
    except Exception as e:
        logger.error(f"Error retrieving NGO mappings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve NGO mappings: {str(e)}"
        )


# ============================================================================
# KYC Management Endpoints
# ============================================================================

class UpdateKYCRequest(BaseModel):
    """Request schema for updating KYC status"""
    kyc_status: str = Field(..., description="KYC status: verified, rejected, pending, expired")


@router.post("/{ngo_id}/update-kyc", response_model=NGOResponse)
async def update_kyc_status(
    request: Request,
    ngo_id: str,
    kyc_data: UpdateKYCRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update NGO KYC status
    
    When status set to 'verified':
    - Set last_kyc_updated = current date
    - Calculate kyc_expiry_date = last_kyc_updated + 1 year
    
    Valid statuses: verified, rejected, pending, expired
    
    Requirements: BR-1.7, BR-7
    """
    try:
        ngo_service = AdminNGOService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Update KYC status
        ngo = ngo_service.update_kyc_status(
            ngo_id=ngo_id,
            kyc_status=kyc_data.kyc_status,
            updated_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Send email notification if verified
        if kyc_data.kyc_status == 'verified' and ngo.email:
            from src.services.email_service import EmailService
            email_service = EmailService()
            email_service.send_kyc_verified_email(ngo.email, ngo.name)
        
        logger.info(f"Admin {current_admin.username} updated KYC for NGO: {ngo_id} to {kyc_data.kyc_status}")
        
        return NGOResponse(
            id=ngo.id,
            registration_number=ngo.registration_number,
            pan=ngo.pan,
            name=ngo.name,
            description=ngo.description,
            address=ngo.address,
            city=ngo.city,
            state=ngo.state,
            phone_number=ngo.phone_number,
            email=ngo.email,
            website=ngo.website,
            causes=ngo.causes if isinstance(ngo.causes, list) else [],
            status=ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status),
            kyc_status=ngo.kyc_status,
            rating_overall=float(ngo.rating_overall) if ngo.rating_overall else 0.0,
            is_active=ngo.is_active,
            created_at=ngo.created_at.isoformat() if ngo.created_at else "",
            updated_at=ngo.updated_at.isoformat() if ngo.updated_at else ""
        )
    
    except ValueError as e:
        logger.warning(f"Error updating KYC status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating KYC status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update KYC status: {str(e)}"
        )
