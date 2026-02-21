"""Fraud detection API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from src.database import get_db
from src.services.fraud_detection_service import fraud_detection_service
from src.schemas.fraud import (
    VerificationRequest,
    VerificationResponse,
    RegisterIdentifierRequest,
    FraudAlertResponse,
    ResolveFraudAlertRequest,
    FraudAlertListResponse
)
from src.models.fraud_alert import FraudAlertStatus, FraudAlertType
from src.middleware.auth import get_current_user
from src.models.role import UserRole
import logging
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/fraud", tags=["fraud-detection"])


@router.post("/verify/qr-code", response_model=VerificationResponse)
def verify_qr_code(
    qr_data: str = Query(..., description="QR code data to verify"),
    db: Session = Depends(get_db),
    current_user: Optional[dict] = Depends(get_current_user)
):
    """
    Verify a QR code against registered NGO identifiers
    
    Requirements: 3.1, 3.3, 3.4, 3.5
    """
    user_id = current_user.get("user_id") if current_user else None
    
    result = fraud_detection_service.verify_qr_code(
        db=db,
        qr_data=qr_data,
        user_id=user_id
    )
    
    return VerificationResponse(**result.to_dict())


@router.post("/verify/vpa", response_model=VerificationResponse)
def verify_vpa(
    vpa: str = Query(..., description="VPA to verify"),
    db: Session = Depends(get_db),
    current_user: Optional[dict] = Depends(get_current_user)
):
    """
    Verify a VPA against registered NGO identifiers
    
    Requirements: 3.2, 3.3, 3.4, 3.5
    """
    user_id = current_user.get("user_id") if current_user else None
    
    result = fraud_detection_service.verify_vpa(
        db=db,
        vpa=vpa,
        user_id=user_id
    )
    
    return VerificationResponse(**result.to_dict())


@router.post("/verify", response_model=VerificationResponse)
def verify_identifier(
    request: VerificationRequest,
    db: Session = Depends(get_db),
    current_user: Optional[dict] = Depends(get_current_user)
):
    """
    Verify a payment identifier (QR code or VPA)
    
    Requirements: 3.1, 3.2, 3.3, 3.4, 3.5
    """
    user_id = current_user.get("user_id") if current_user else None
    
    if request.identifier_type == "qr_code":
        result = fraud_detection_service.verify_qr_code(
            db=db,
            qr_data=request.identifier,
            user_id=user_id
        )
    elif request.identifier_type == "vpa":
        result = fraud_detection_service.verify_vpa(
            db=db,
            vpa=request.identifier,
            user_id=user_id
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid identifier_type. Must be 'qr_code' or 'vpa'"
        )
    
    return VerificationResponse(**result.to_dict())


@router.post("/ngo/{ngo_id}/register-identifier")
def register_payment_identifier(
    ngo_id: str,
    request: RegisterIdentifierRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Register an official payment identifier for an NGO
    
    Requirements: 15.4
    """
    # Check role authorization
    if current_user.get("role") not in [UserRole.NGO.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only NGOs and admins can register payment identifiers"
        )
    
    # Verify user has access to this NGO
    if current_user.get("role") == UserRole.NGO.value:
        if current_user.get("user_id") != ngo_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only register identifiers for your own NGO"
            )
    
    ngo = fraud_detection_service.register_official_identifier(
        db=db,
        ngo_id=ngo_id,
        identifier_type=request.identifier_type,
        identifier_value=request.identifier_value,
        user_id=current_user.get("user_id")
    )
    
    return {
        "message": "Payment identifier registered successfully",
        "ngo_id": ngo.id,
        "identifier_type": request.identifier_type
    }


@router.get("/ngo/{ngo_id}/alerts", response_model=FraudAlertListResponse)
def get_ngo_fraud_alerts(
    ngo_id: str,
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get fraud alerts for a specific NGO
    
    Requirements: 15.2, 15.3
    """
    # Check role authorization
    if current_user.get("role") not in [UserRole.NGO.value, UserRole.COMPLIANCE_OFFICER.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only NGOs, compliance officers, and admins can view fraud alerts"
        )
    
    # Verify user has access to this NGO
    if current_user.get("role") == UserRole.NGO.value:
        if current_user.get("user_id") != ngo_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view alerts for your own NGO"
            )
    
    # Parse status filter
    status_enum = None
    if status_filter:
        try:
            status_enum = FraudAlertStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}"
            )
    
    alerts = fraud_detection_service.get_fraud_alerts_for_ngo(
        db=db,
        ngo_id=ngo_id,
        status_filter=status_enum,
        limit=limit,
        offset=offset
    )
    
    return FraudAlertListResponse(
        alerts=[FraudAlertResponse.model_validate(alert) for alert in alerts],
        total=len(alerts),
        limit=limit,
        offset=offset
    )


@router.get("/alerts", response_model=FraudAlertListResponse)
def get_all_fraud_alerts(
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    alert_type_filter: Optional[str] = Query(None, description="Filter by alert type"),
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all fraud alerts (for compliance officers)
    
    Requirements: 15.3
    """
    # Check role authorization
    if current_user.get("role") not in [UserRole.COMPLIANCE_OFFICER.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only compliance officers and admins can view all fraud alerts"
        )
    # Parse filters
    status_enum = None
    if status_filter:
        try:
            status_enum = FraudAlertStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}"
            )
    
    alert_type_enum = None
    if alert_type_filter:
        try:
            alert_type_enum = FraudAlertType(alert_type_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid alert type: {alert_type_filter}"
            )
    
    alerts = fraud_detection_service.get_all_fraud_alerts(
        db=db,
        status_filter=status_enum,
        alert_type_filter=alert_type_enum,
        limit=limit,
        offset=offset
    )
    
    return FraudAlertListResponse(
        alerts=[FraudAlertResponse.model_validate(alert) for alert in alerts],
        total=len(alerts),
        limit=limit,
        offset=offset
    )


@router.post("/alerts/{alert_id}/resolve")
def resolve_fraud_alert(
    alert_id: str,
    request: ResolveFraudAlertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Resolve a fraud alert
    
    Requirements: 15.3
    """
    # Check role authorization
    if current_user.get("role") not in [UserRole.COMPLIANCE_OFFICER.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only compliance officers and admins can resolve fraud alerts"
        )
    alert = fraud_detection_service.resolve_fraud_alert(
        db=db,
        alert_id=alert_id,
        resolved_by=current_user.get("user_id"),
        resolution_notes=request.resolution_notes,
        is_false_positive=request.is_false_positive
    )
    
    return {
        "message": "Fraud alert resolved successfully",
        "alert_id": alert.id,
        "status": alert.status.value
    }
