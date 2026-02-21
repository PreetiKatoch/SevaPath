"""NGO API routes"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Annotated, Optional, List
from src.database import get_db
from src.schemas.ngo import (
    NGOCreate,
    NGORegister,
    NGOUpdate,
    NGOResponse,
    BankAccountSchema,
    CertificateSchema,
    LegalDisputeSchema,
    NGORatingSchema
)
from src.schemas.auth import MessageResponse
from src.schemas.vedic_astrology import NGODashaTagRequest, NGODashaTagResponse
from src.services.ngo_service import ngo_service
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.middleware.auth import get_current_active_user, AuthenticatedUser, require_role
from src.models.role import UserRole
from src.config import settings
from src.utils.storage import storage_service
import logging
from src.utils.trace_logging import trace_execution, log_api_request
import json
from pydantic import ValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ngo", tags=["NGO Management"])


@router.post("/register", response_model=NGOResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
async def register_ngo(
    request: Request,
    registration_data: NGORegister,
    db: Session = Depends(get_db)
):
    """Register a new NGO
    
    Creates a new NGO registration with pending verification status.
    Requires registration number, PAN, bank account details, and compliance certificates.
    
    Requirements: 12.1, 12.2, 12.3, 12.4
    """
    try:
        # Extract password and create NGOCreate object
        password = registration_data.password
        ngo_data = NGOCreate(**registration_data.dict(exclude={'password'}))
        
        ngo = ngo_service.register_ngo(
            db=db,
            ngo_data=ngo_data,
            password=password
        )
        
        # Convert to response schema
        response = NGOResponse(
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
            causes=ngo.causes,
            rating=NGORatingSchema(
                overall=ngo.rating_overall,
                compliance=ngo.rating_compliance,
                efficiency=ngo.rating_efficiency,
                transparency=ngo.rating_transparency,
                legal_history=ngo.rating_legal_history,
                last_updated=ngo.rating_last_updated
            ),
            status=ngo.status,
            verified_at=ngo.verified_at,
            created_at=ngo.created_at,
            updated_at=ngo.updated_at
        )
        
        logger.info(f"NGO registered successfully: {ngo.id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to register NGO: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register NGO"
        )


@router.get("/me", response_model=NGOResponse)
@trace_execution
async def get_my_ngo_profile(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Get current NGO's profile
    
    Returns the profile information for the authenticated NGO.
    
    Requirements: 12.1
    """
    ngo = ngo_service.get_ngo_by_id(db, current_user.user_id)
    
    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )
    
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
        causes=ngo.causes,
        rating=NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        ),
        status=ngo.status,
        verified_at=ngo.verified_at,
        created_at=ngo.created_at,
        updated_at=ngo.updated_at
    )


@router.get("/{ngo_id}", response_model=NGOResponse)
@trace_execution
async def get_ngo_by_id(
    ngo_id: str,
    db: Session = Depends(get_db)
):
    """Get NGO by ID
    
    Returns public profile information for any NGO.
    
    Requirements: 2.1
    """
    ngo = ngo_service.get_ngo_by_id(db, ngo_id)
    
    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )
    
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
        causes=ngo.causes,
        rating=NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        ),
        status=ngo.status,
        verified_at=ngo.verified_at,
        created_at=ngo.created_at,
        updated_at=ngo.updated_at
    )


@router.put("/me", response_model=NGOResponse)
@trace_execution
async def update_my_ngo_profile(
    update_data: NGOUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Update current NGO's profile
    
    Allows NGO to update their profile information.
    
    Requirements: 12.1
    """
    ngo = ngo_service.update_ngo_profile(
        db=db,
        ngo_id=current_user.user_id,
        update_data=update_data,
        user_id=current_user.user_id
    )
    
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
        causes=ngo.causes,
        rating=NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        ),
        status=ngo.status,
        verified_at=ngo.verified_at,
        created_at=ngo.created_at,
        updated_at=ngo.updated_at
    )


@router.get("/verification/pending", response_model=List[NGOResponse])
@trace_execution
async def get_pending_verifications(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.COMPLIANCE_OFFICER))],
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get list of NGOs pending verification
    
    Returns list of NGOs awaiting compliance officer verification.
    Only accessible by compliance officers.
    
    Requirements: 12.4, 19.1
    """
    ngos = ngo_service.get_pending_verifications(db, limit=limit, offset=offset)
    
    return [
        NGOResponse(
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
            causes=ngo.causes,
            rating=NGORatingSchema(
                overall=ngo.rating_overall,
                compliance=ngo.rating_compliance,
                efficiency=ngo.rating_efficiency,
                transparency=ngo.rating_transparency,
                legal_history=ngo.rating_legal_history,
                last_updated=ngo.rating_last_updated
            ),
            status=ngo.status,
            verified_at=ngo.verified_at,
            created_at=ngo.created_at,
            updated_at=ngo.updated_at
        )
        for ngo in ngos
    ]


@router.post("/{ngo_id}/verify", response_model=NGOResponse)
@trace_execution
async def verify_ngo(
    ngo_id: str,
    approved: bool,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.COMPLIANCE_OFFICER))],
    db: Session = Depends(get_db),
    notes: Optional[str] = None
):
    """Verify NGO registration
    
    Approve or reject NGO registration after document verification.
    Only accessible by compliance officers.
    
    Requirements: 12.4, 12.5
    """
    ngo = ngo_service.verify_ngo(
        db=db,
        ngo_id=ngo_id,
        compliance_officer_id=current_user.user_id,
        approved=approved,
        notes=notes
    )
    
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
        causes=ngo.causes,
        rating=NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        ),
        status=ngo.status,
        verified_at=ngo.verified_at,
        created_at=ngo.created_at,
        updated_at=ngo.updated_at
    )


@router.post("/{ngo_id}/suspend", response_model=NGOResponse)
@trace_execution
async def suspend_ngo(
    ngo_id: str,
    reason: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.COMPLIANCE_OFFICER))],
    db: Session = Depends(get_db)
):
    """Suspend an NGO
    
    Suspend an NGO for policy violations or compliance issues.
    Only accessible by compliance officers.
    """
    ngo = ngo_service.suspend_ngo(
        db=db,
        ngo_id=ngo_id,
        compliance_officer_id=current_user.user_id,
        reason=reason
    )
    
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
        causes=ngo.causes,
        rating=NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        ),
        status=ngo.status,
        verified_at=ngo.verified_at,
        created_at=ngo.created_at,
        updated_at=ngo.updated_at
    )


@router.post("/me/payment-identifier", response_model=MessageResponse)
@trace_execution
async def register_payment_identifier(
    identifier_type: str,
    identifier_value: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Register official payment identifier
    
    Register QR code or VPA for fraud detection.
    
    Requirements: 15.4
    """
    ngo_service.register_payment_identifier(
        db=db,
        ngo_id=current_user.user_id,
        identifier_type=identifier_type,
        identifier_value=identifier_value
    )
    
    return MessageResponse(
        message=f"Payment identifier registered successfully",
        success=True
    )


@router.post("/me/documents/upload", response_model=MessageResponse)
@trace_execution
async def upload_document(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    document_type: str = Form(...)
):
    """Upload a document for the NGO
    
    Upload compliance certificates, registration documents, or other files.
    
    Requirements: 12.3
    """
    try:
        # Read file content
        file_content = await file.read()
        
        # Validate file
        is_valid, error_message = storage_service.validate_file(
            filename=file.filename,
            file_size=len(file_content)
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Save document
        document_path = storage_service.save_document(
            file_content=file_content,
            filename=file.filename,
            ngo_id=current_user.user_id,
            document_type=document_type
        )
        
        logger.info(f"Document uploaded for NGO {current_user.user_id}: {document_path}")
        
        return MessageResponse(
            message=f"Document uploaded successfully: {document_path}",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload document"
        )


@router.post("/{ngo_id}/dasha-tags", response_model=NGODashaTagResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
async def add_dasha_tag(
    ngo_id: str,
    tag_request: NGODashaTagRequest,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.NGO))],
    db: Session = Depends(get_db)
):
    """Add dasha tag to NGO
    
    Allows NGO to tag themselves with specific planetary remedies they support.
    NGO can only tag their own organization.
    
    Requirements: 10.1, 10.2
    """
    # Verify NGO is tagging their own organization
    if current_user.user_id != ngo_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only add dasha tags to your own NGO"
        )
    
    try:
        # Instantiate planetary mapping service
        planetary_mapping_service = PlanetaryMappingService(db)
        
        # Call planetary mapping service to create tag
        tag = planetary_mapping_service.tag_ngo_with_dasha(
            ngo_id=ngo_id,
            planet=tag_request.planet,
            remedy_types=tag_request.remedy_types
        )
        
        logger.info(f"Dasha tag added for NGO {ngo_id}: {tag_request.planet}")
        
        return tag
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to add dasha tag: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add dasha tag"
        )


@router.get("/{ngo_id}/dasha-tags", response_model=List[NGODashaTagResponse])
@trace_execution
async def get_dasha_tags(
    ngo_id: str,
    db: Session = Depends(get_db)
):
    """Get all dasha tags for an NGO
    
    Returns list of all planetary remedy tags associated with the NGO.
    Public endpoint - anyone can view NGO's dasha tags.
    
    Requirements: 10.3
    """
    try:
        # Verify NGO exists
        ngo = ngo_service.get_ngo_by_id(db, ngo_id)
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        # Get all tags for this NGO
        from src.models.ngo_dasha_tag import NGODashaTag
        tags = db.query(NGODashaTag).filter(NGODashaTag.ngo_id == ngo_id).all()
        
        return [
            NGODashaTagResponse(
                id=tag.id,
                ngo_id=tag.ngo_id,
                planet=tag.planet,
                remedy_types=tag.remedy_types,
                created_at=tag.created_at
            )
            for tag in tags
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get dasha tags: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get dasha tags"
        )

