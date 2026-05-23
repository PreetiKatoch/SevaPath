"""Admin Donors API - Search and filter endpoints for donor management"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated, Optional, List
from pydantic import BaseModel, Field
from datetime import date, time

from src.database import get_db
from src.models.admin_user import AdminUser
from src.middleware.admin_auth import get_current_admin_user
from src.services.admin_donor_service import AdminDonorService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/donors", tags=["Admin Donors"])


class DonorResponse(BaseModel):
    """Response schema for Donor"""
    id: str
    name: str
    email: str
    phone_number: str
    address: Optional[str]
    place_of_birth: Optional[str]
    current_mahadasha: Optional[str]
    current_antardasha: Optional[str]
    dasha_source: Optional[str]
    kyc_status: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: str
    updated_at: str


class DonorListResponse(BaseModel):
    """Response schema for Donor list with pagination"""
    donors: List[DonorResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UpdateDonorRequest(BaseModel):
    """Request schema for updating a donor"""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="Donor name")
    address: Optional[str] = Field(None, max_length=500, description="Address")
    place_of_birth: Optional[str] = Field(None, max_length=200, description="Place of birth")
    current_mahadasha: Optional[str] = Field(None, description="Current Mahadasha planet")
    current_antardasha: Optional[str] = Field(None, description="Current Antardasha planet")
    is_active: Optional[bool] = Field(None, description="Active status")


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool


@router.get("", response_model=DonorListResponse)
async def search_donors(
    request: Request,
    query: Optional[str] = None,
    dasha_source: Optional[str] = None,
    kyc_status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Search and filter donors with pagination
    
    Query Parameters:
    - query: Search by name or email (partial match, case-insensitive)
    - dasha_source: Filter by dasha source (calculated, manual_override)
    - kyc_status: Filter by KYC status (pending, verified, expired, rejected)
    - page: Page number (default 1)
    - page_size: Items per page (default 20, max 100)
    
    Requirements: BR-1
    """
    try:
        donor_service = AdminDonorService(db)
        
        # Cap page_size at 100
        actual_page_size = min(page_size, 100)
        
        # Search donors
        donors, total = donor_service.search_donors(
            query=query,
            dasha_source=dasha_source,
            kyc_status=kyc_status,
            page=page,
            page_size=actual_page_size
        )
        
        # Calculate total pages
        total_pages = (total + actual_page_size - 1) // actual_page_size if total > 0 else 0
        
        # Convert to response format
        donor_responses = []
        for donor in donors:
            try:
                donor_responses.append(DonorResponse(
                    id=donor.id,
                    name=donor.name,
                    email=donor.email,  # Property will decrypt
                    phone_number=donor.phone_number,  # Property will decrypt
                    address=donor.address,
                    place_of_birth=donor.place_of_birth,
                    current_mahadasha=donor.current_mahadasha,
                    current_antardasha=donor.current_antardasha,
                    dasha_source=donor.dasha_source,
                    kyc_status=donor.kyc_status,
                    is_active=donor.is_active,
                    is_verified=donor.is_verified,
                    created_at=donor.created_at.isoformat() if donor.created_at else "",
                    updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
                ))
            except Exception as e:
                logger.error(f"Error decrypting donor {donor.id} data: {str(e)}")
                # Skip donors with decryption errors
                continue
        
        logger.info(
            f"Admin {current_admin.username} searched donors: "
            f"query={query}, dasha_source={dasha_source}, "
            f"kyc_status={kyc_status}, page={page}, results={len(donor_responses)}"
        )
        
        return DonorListResponse(
            donors=donor_responses,
            total=total,
            page=page,
            page_size=actual_page_size,
            total_pages=total_pages
        )
    
    except Exception as e:
        logger.error(f"Error searching donors: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search donors: {str(e)}"
        )


@router.get("/{donor_id}", response_model=DonorResponse)
async def get_donor(
    donor_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get donor details by ID
    
    Requirements: BR-1
    """
    try:
        donor_service = AdminDonorService(db)
        donor = donor_service.get_donor_by_id(donor_id)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Donor with ID {donor_id} not found"
            )
        
        logger.info(f"Admin {current_admin.username} retrieved donor {donor_id}")
        
        return DonorResponse(
            id=donor.id,
            name=donor.name,
            email=donor.email,
            phone_number=donor.phone_number,
            address=donor.address,
            place_of_birth=donor.place_of_birth,
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            kyc_status=donor.kyc_status,
            is_active=donor.is_active,
            is_verified=donor.is_verified,
            created_at=donor.created_at.isoformat() if donor.created_at else "",
            updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving donor {donor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve donor: {str(e)}"
        )


class DonorUpdateRequest(BaseModel):
    """Request schema for updating donor"""
    name: Optional[str] = None
    address: Optional[str] = None
    place_of_birth: Optional[str] = None
    is_active: Optional[bool] = None


@router.put("/{donor_id}", response_model=DonorResponse)
async def update_donor(
    donor_id: str,
    request: Request,
    update_data: DonorUpdateRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update donor details
    
    Requirements: BR-1
    """
    try:
        donor_service = AdminDonorService(db)
        
        # Get existing donor
        donor = donor_service.get_donor_by_id(donor_id)
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Donor with ID {donor_id} not found"
            )
        
        # Update donor
        updated_donor = donor_service.update_donor(
            donor_id=donor_id,
            updates=update_data.model_dump(exclude_unset=True),
            admin_id=current_admin.id
        )
        
        logger.info(f"Admin {current_admin.username} updated donor {donor_id}")
        
        return DonorResponse(
            id=updated_donor.id,
            name=updated_donor.name,
            email=updated_donor.email,
            phone_number=updated_donor.phone_number,
            address=updated_donor.address,
            place_of_birth=updated_donor.place_of_birth,
            current_mahadasha=updated_donor.current_mahadasha,
            current_antardasha=updated_donor.current_antardasha,
            dasha_source=updated_donor.dasha_source,
            kyc_status=updated_donor.kyc_status,
            is_active=updated_donor.is_active,
            is_verified=updated_donor.is_verified,
            created_at=updated_donor.created_at.isoformat() if updated_donor.created_at else "",
            updated_at=updated_donor.updated_at.isoformat() if updated_donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating donor {donor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update donor: {str(e)}"
        )



@router.get("/{donor_id}", response_model=DonorResponse)
async def get_donor(
    donor_id: str,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get donor details by ID
    
    Requirements: BR-1
    """
    try:
        donor_service = AdminDonorService(db)
        donor = donor_service.get_donor_by_id(donor_id)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Donor not found: {donor_id}"
            )
        
        logger.info(f"Admin {current_admin.username} retrieved donor: {donor_id}")
        
        return DonorResponse(
            id=donor.id,
            name=donor.name,
            email=donor.email,  # Property will decrypt
            phone_number=donor.phone_number,  # Property will decrypt
            address=donor.address,
            place_of_birth=donor.place_of_birth,
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            kyc_status=donor.kyc_status,
            is_active=donor.is_active,
            is_verified=donor.is_verified,
            created_at=donor.created_at.isoformat() if donor.created_at else "",
            updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving donor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve donor: {str(e)}"
        )


@router.put("/{donor_id}", response_model=DonorResponse)
async def update_donor(
    request: Request,
    donor_id: str,
    donor_data: UpdateDonorRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update donor information
    
    Updates: name, address, place_of_birth, current_mahadasha, current_antardasha, is_active
    
    Requirements: BR-1
    """
    try:
        donor_service = AdminDonorService(db)
        
        # Get client info for audit
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Convert to dict, excluding None values
        updates = donor_data.dict(exclude_none=True)
        
        if len(updates) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        # Update donor
        donor = donor_service.update_donor(
            donor_id=donor_id,
            updates=updates,
            updated_by=current_admin.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Admin {current_admin.username} updated donor: {donor_id}")
        
        return DonorResponse(
            id=donor.id,
            name=donor.name,
            email=donor.email,  # Property will decrypt
            phone_number=donor.phone_number,  # Property will decrypt
            address=donor.address,
            place_of_birth=donor.place_of_birth,
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            kyc_status=donor.kyc_status,
            is_active=donor.is_active,
            is_verified=donor.is_verified,
            created_at=donor.created_at.isoformat() if donor.created_at else "",
            updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
        )
    
    except HTTPException:
        # Re-raise HTTPExceptions (like our 400 error for empty updates)
        raise
    except ValueError as e:
        logger.warning(f"Validation error updating donor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating donor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update donor: {str(e)}"
        )



class DonorKYCUpdateRequest(BaseModel):
    """Request schema for updating donor KYC status"""
    kyc_status: str
    kyc_document_url: Optional[str] = None


@router.post("/{donor_id}/verify-kyc", response_model=DonorResponse)
async def verify_donor_kyc(
    donor_id: str,
    request: Request,
    kyc_data: DonorKYCUpdateRequest,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Update donor KYC status (optional feature)
    
    Requirements: BR-1
    """
    try:
        # Validate KYC status
        valid_statuses = ["pending", "verified", "expired", "rejected"]
        if kyc_data.kyc_status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid KYC status. Must be one of: {', '.join(valid_statuses)}"
            )
        
        donor_service = AdminDonorService(db)
        
        # Get existing donor
        donor = donor_service.get_donor_by_id(donor_id)
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Donor with ID {donor_id} not found"
            )
        
        # Update KYC status
        updated_donor = donor_service.update_donor_kyc(
            donor_id=donor_id,
            kyc_status=kyc_data.kyc_status,
            kyc_document_url=kyc_data.kyc_document_url,
            admin_id=current_admin.id
        )
        
        logger.info(
            f"Admin {current_admin.username} updated donor {donor_id} KYC status to {kyc_data.kyc_status}"
        )
        
        return DonorResponse(
            id=updated_donor.id,
            name=updated_donor.name,
            email=updated_donor.email,
            phone_number=updated_donor.phone_number,
            address=updated_donor.address,
            place_of_birth=updated_donor.place_of_birth,
            current_mahadasha=updated_donor.current_mahadasha,
            current_antardasha=updated_donor.current_antardasha,
            dasha_source=updated_donor.dasha_source,
            kyc_status=updated_donor.kyc_status,
            is_active=updated_donor.is_active,
            is_verified=updated_donor.is_verified,
            created_at=updated_donor.created_at.isoformat() if updated_donor.created_at else "",
            updated_at=updated_donor.updated_at.isoformat() if updated_donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating donor {donor_id} KYC: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update donor KYC: {str(e)}"
        )



@router.post("/{donor_id}/verify", response_model=DonorResponse)
async def verify_donor_account(
    donor_id: str,
    request: Request,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Verify a donor account (admin action)
    
    Marks the donor as verified, allowing them to login.
    """
    try:
        donor_service = AdminDonorService(db)
        
        # Get existing donor
        donor = donor_service.get_donor_by_id(donor_id)
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Update verification status
        donor.is_verified = True
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Admin {current_admin.username} verified donor {donor_id}")
        
        return DonorResponse(
            id=donor.id,
            name=donor.name,
            email=donor.email,
            phone_number=donor.phone_number,
            address=donor.address,
            place_of_birth=donor.place_of_birth,
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            kyc_status=donor.kyc_status,
            is_active=donor.is_active,
            is_verified=donor.is_verified,
            created_at=donor.created_at.isoformat() if donor.created_at else "",
            updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying donor {donor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify donor: {str(e)}"
        )


@router.post("/{donor_id}/unverify", response_model=DonorResponse)
async def unverify_donor_account(
    donor_id: str,
    request: Request,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Unverify a donor account (admin action)
    
    Marks the donor as unverified, preventing them from logging in.
    """
    try:
        donor_service = AdminDonorService(db)
        
        # Get existing donor
        donor = donor_service.get_donor_by_id(donor_id)
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Update verification status
        donor.is_verified = False
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Admin {current_admin.username} unverified donor {donor_id}")
        
        return DonorResponse(
            id=donor.id,
            name=donor.name,
            email=donor.email,
            phone_number=donor.phone_number,
            address=donor.address,
            place_of_birth=donor.place_of_birth,
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            kyc_status=donor.kyc_status,
            is_active=donor.is_active,
            is_verified=donor.is_verified,
            created_at=donor.created_at.isoformat() if donor.created_at else "",
            updated_at=donor.updated_at.isoformat() if donor.updated_at else ""
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error unverifying donor {donor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unverify donor: {str(e)}"
        )
