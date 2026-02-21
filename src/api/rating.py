"""Rating API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from src.database import get_db
from src.services.rating_service import rating_service
from src.services.ngo_service import ngo_service
from src.middleware.auth import get_current_user, require_role
from src.models.role import UserRole
from src.schemas.ngo import NGORatingSchema
from pydantic import BaseModel
from datetime import date
from src.utils.trace_logging import trace_execution, log_api_request

router = APIRouter(prefix="/api/ratings", tags=["ratings"])


class RatingHistoryResponse(BaseModel):
    """Rating history response schema"""
    id: str
    ngo_id: str
    overall: float
    compliance: float
    efficiency: float
    transparency: float
    legal_history: float
    calculated_at: date
    calculation_metadata: Dict[str, Any]
    
    class Config:
        from_attributes = True


class RatingMethodologyResponse(BaseModel):
    """Rating methodology response schema"""
    description: str
    components: Dict[str, Any]
    overall_calculation: str
    update_frequency: str


class CertificateVerificationRequest(BaseModel):
    """Certificate verification request schema"""
    type: str
    number: str
    issue_date: date
    expiry_date: Optional[date] = None
    document_url: str


class CertificateVerificationResponse(BaseModel):
    """Certificate verification response schema"""
    valid: bool
    reason: Optional[str] = None
    certificate_type: Optional[str] = None
    certificate_number: Optional[str] = None
    verified_at: Optional[str] = None
    expiry_date: Optional[str] = None


class RatingUpdateRequest(BaseModel):
    """Rating update request schema"""
    metrics: Optional[Dict[str, Any]] = None
    disclosures: Optional[List[Dict[str, Any]]] = None


class BulkRatingUpdateRequest(BaseModel):
    """Bulk rating update request schema"""
    ngo_ids: Optional[List[str]] = None
    days_since_last_update: int = 30


class BulkRatingUpdateResponse(BaseModel):
    """Bulk rating update response schema"""
    updated_count: int
    failed_count: int
    errors: List[Dict[str, Any]]


@router.get("/ngo/{ngo_id}", response_model=NGORatingSchema)
def get_ngo_rating(
    ngo_id: str,
    db: Session = Depends(get_db)
):
    """Get current rating for an NGO
    
    Requirements: 1.1, 1.2
    """
    ngo = ngo_service.get_ngo_by_id(db, ngo_id)
    
    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )
    
    return NGORatingSchema(
        overall=ngo.rating_overall or 0.0,
        compliance=ngo.rating_compliance or 0.0,
        efficiency=ngo.rating_efficiency or 0.0,
        transparency=ngo.rating_transparency or 0.0,
        legal_history=ngo.rating_legal_history or 0.0,
        last_updated=ngo.rating_last_updated
    )


@router.get("/ngo/{ngo_id}/history", response_model=List[RatingHistoryResponse])
def get_rating_history(
    ngo_id: str,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get rating history for an NGO
    
    Requirements: 1.4
    """
    ngo = ngo_service.get_ngo_by_id(db, ngo_id)
    
    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )
    
    history = rating_service.get_rating_history(db, ngo_id, limit)
    
    return history


@router.get("/methodology", response_model=RatingMethodologyResponse)
def get_rating_methodology():
    """Get rating methodology information
    
    Requirements: 1.4
    """
    return rating_service.get_rating_methodology()


@router.post("/ngo/{ngo_id}/calculate", response_model=NGORatingSchema)
def calculate_ngo_rating(
    ngo_id: str,
    request: RatingUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Calculate and update rating for an NGO
    
    Requirements: 1.1, 1.2, 1.3
    """
    # Only NGO itself or compliance officers can trigger rating calculation
    if current_user['role'] not in [UserRole.NGO.value, UserRole.COMPLIANCE_OFFICER.value]:
        if current_user['user_id'] != ngo_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this NGO's rating"
            )
    
    try:
        ngo = rating_service.update_ngo_rating(
            db,
            ngo_id,
            metrics=request.metrics,
            disclosures=request.disclosures,
            save_history=True
        )
        
        return NGORatingSchema(
            overall=ngo.rating_overall,
            compliance=ngo.rating_compliance,
            efficiency=ngo.rating_efficiency,
            transparency=ngo.rating_transparency,
            legal_history=ngo.rating_legal_history,
            last_updated=ngo.rating_last_updated
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/certificate/verify", response_model=CertificateVerificationResponse)
def verify_certificate(
    request: CertificateVerificationRequest,
    current_user: dict = Depends(get_current_user)
):
    """Verify a compliance certificate
    
    Requirements: 1.5
    """
    # Only compliance officers can verify certificates
    require_role(current_user, [UserRole.COMPLIANCE_OFFICER])
    
    certificate_data = {
        'type': request.type,
        'number': request.number,
        'issue_date': request.issue_date,
        'expiry_date': request.expiry_date,
        'document_url': request.document_url
    }
    
    result = rating_service.verify_certificate(certificate_data)
    
    return CertificateVerificationResponse(**result)


@router.post("/bulk-update", response_model=BulkRatingUpdateResponse)
def bulk_update_ratings(
    request: BulkRatingUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Bulk update ratings for multiple NGOs
    
    Requirements: 1.5
    """
    # Only compliance officers can trigger bulk updates
    require_role(current_user, [UserRole.COMPLIANCE_OFFICER])
    
    result = rating_service.bulk_update_ratings(
        db,
        ngo_ids=request.ngo_ids,
        days_since_last_update=request.days_since_last_update
    )
    
    return BulkRatingUpdateResponse(**result)


@router.get("/schedule", response_model=List[str])
def get_rating_update_schedule(
    days_since_last_update: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get list of NGO IDs that need rating updates
    
    Requirements: 1.5
    """
    # Only compliance officers can view update schedule
    require_role(current_user, [UserRole.COMPLIANCE_OFFICER])
    
    ngo_ids = rating_service.schedule_rating_updates(db, days_since_last_update)
    
    return ngo_ids
