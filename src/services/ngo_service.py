"""NGO service for NGO management operations"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
from src.models.ngo import NGO, NGOStatus
from src.models.audit_log import AuditLog, ActionType
from src.models.role import UserRole
from src.schemas.ngo import NGOCreate, NGOUpdate, NGOResponse
from src.utils.auth import hash_password
from src.utils.trace_logging import trace_execution, log_db_operation
from datetime import datetime, date
import uuid
import logging
import json

logger = logging.getLogger(__name__)


class NGOService:
    """Service for NGO management operations"""
    
    @staticmethod
    @trace_execution
    def register_ngo(
        db: Session,
        ngo_data: NGOCreate,
        password: str,
        documents: Optional[List[Dict[str, Any]]] = None
    ) -> NGO:
        """Register a new NGO
        
        Args:
            db: Database session
            ngo_data: NGO registration data
            password: Plain text password for NGO authentication
            documents: Optional list of uploaded documents
            
        Returns:
            Created NGO instance
            
        Raises:
            HTTPException: If registration fails
            
        Requirements: 12.1, 12.2, 12.3
        """
        # Check if NGO already exists
        existing_ngo = db.query(NGO).filter(
            (NGO.registration_number == ngo_data.registration_number) |
            (NGO.pan == ngo_data.pan)
        ).first()
        
        if existing_ngo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NGO with this registration number or PAN already exists"
            )
        
        # Validate required fields (Requirement 12.2)
        if not ngo_data.registration_number or not ngo_data.pan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration number and PAN are required"
            )
        
        if not ngo_data.bank_account:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bank account details are required"
            )
        
        # Create NGO
        ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=ngo_data.registration_number,
            pan=ngo_data.pan,
            name=ngo_data.name,
            description=ngo_data.description,
            address=ngo_data.address,
            city=ngo_data.city,
            state=ngo_data.state,
            phone_number=ngo_data.phone_number,
            email=ngo_data.email,
            website=str(ngo_data.website) if ngo_data.website else None,
            causes=ngo_data.causes,
            bank_account=ngo_data.bank_account.model_dump(mode='json'),
            password_hash=hash_password(password),
            is_active=True,
            status=NGOStatus.PENDING,
            compliance_certificates=[cert.model_dump(mode='json') for cert in ngo_data.compliance_certificates],
            legal_disputes=[dispute.model_dump(mode='json') for dispute in ngo_data.legal_disputes],
            official_qr_codes=[],
            official_vpas=[]
        )
        
        db.add(ngo)
        log_db_operation('INSERT', 'ngos', ngo.id)
        
        # Log registration
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.NGO_REGISTERED,
            user_id=ngo.id,
            user_role=UserRole.NGO.value,
            resource_type="ngo",
            resource_id=ngo.id,
            details={
                "registration_number": ngo_data.registration_number,
                "name": ngo_data.name,
                "city": ngo_data.city,
                "state": ngo_data.state
            },
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(f"NGO registered: {ngo.id} - {ngo.name}")
        
        return ngo
    
    @staticmethod
    @trace_execution
    def get_ngo_by_id(db: Session, ngo_id: str) -> Optional[NGO]:
        """Get NGO by ID
        
        Args:
            db: Database session
            ngo_id: NGO ID
            
        Returns:
            NGO instance or None if not found
        """
        return db.query(NGO).filter(NGO.id == ngo_id).first()
    
    @staticmethod
    @trace_execution
    def update_ngo_profile(
        db: Session,
        ngo_id: str,
        update_data: NGOUpdate,
        user_id: str
    ) -> NGO:
        """Update NGO profile
        
        Args:
            db: Database session
            ngo_id: NGO ID
            update_data: Update data
            user_id: ID of user making the update
            
        Returns:
            Updated NGO instance
            
        Raises:
            HTTPException: If NGO not found or update fails
            
        Requirements: 12.1
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if field == "bank_account" and value:
                setattr(ngo, field, value.model_dump())
            elif value is not None:
                setattr(ngo, field, value)
        
        # Log update
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.NGO_UPDATED,
            user_id=user_id,
            user_role=UserRole.NGO.value,
            resource_type="ngo",
            resource_id=ngo_id,
            details={"updated_fields": list(update_dict.keys())},
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(f"NGO profile updated: {ngo_id}")
        
        return ngo
    
    @staticmethod
    @trace_execution
    def verify_ngo(
        db: Session,
        ngo_id: str,
        compliance_officer_id: str,
        approved: bool,
        notes: Optional[str] = None
    ) -> NGO:
        """Verify NGO registration
        
        Args:
            db: Database session
            ngo_id: NGO ID
            compliance_officer_id: ID of compliance officer
            approved: Whether to approve or reject
            notes: Optional verification notes
            
        Returns:
            Updated NGO instance
            
        Raises:
            HTTPException: If NGO not found
            
        Requirements: 12.4, 12.5
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if ngo.status != NGOStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"NGO is already {ngo.status.value}"
            )
        
        # Update status
        ngo.status = NGOStatus.APPROVED if approved else NGOStatus.REJECTED
        
        if approved:
            ngo.verified_at = date.today()
            ngo.verified_by = compliance_officer_id
        
        # Log verification
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.NGO_VERIFIED,
            user_id=compliance_officer_id,
            user_role=UserRole.COMPLIANCE_OFFICER.value,
            resource_type="ngo",
            resource_id=ngo_id,
            details={
                "approved": approved,
                "notes": notes,
                "status": ngo.status.value
            },
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(ngo)
        
        # TODO: Send notification to NGO (Requirement 12.5)
        logger.info(f"NGO verification completed: {ngo_id} - {ngo.status.value}")
        
        return ngo
    
    @staticmethod
    def get_pending_verifications(
        db: Session,
        limit: int = 50,
        offset: int = 0
    ) -> List[NGO]:
        """Get list of NGOs pending verification
        
        Args:
            db: Database session
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of pending NGOs
            
        Requirements: 12.4
        """
        return db.query(NGO).filter(
            NGO.status == NGOStatus.PENDING
        ).order_by(NGO.created_at).limit(limit).offset(offset).all()
    
    @staticmethod
    @trace_execution
    def suspend_ngo(
        db: Session,
        ngo_id: str,
        compliance_officer_id: str,
        reason: str
    ) -> NGO:
        """Suspend an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            compliance_officer_id: ID of compliance officer
            reason: Reason for suspension
            
        Returns:
            Updated NGO instance
            
        Raises:
            HTTPException: If NGO not found
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        ngo.status = NGOStatus.SUSPENDED
        log_db_operation('UPDATE', 'ngos', ngo.id, {'status': ngo.status.value})
        ngo.is_active = False
        
        # Log suspension
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.NGO_SUSPENDED,
            user_id=compliance_officer_id,
            user_role=UserRole.COMPLIANCE_OFFICER.value,
            resource_type="ngo",
            resource_id=ngo_id,
            details={"reason": reason},
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(f"NGO suspended: {ngo_id}")
        
        return ngo
    
    @staticmethod
    @trace_execution
    def register_payment_identifier(
        db: Session,
        ngo_id: str,
        identifier_type: str,
        identifier_value: str
    ) -> NGO:
        """Register official payment identifier for fraud detection
        
        Args:
            db: Database session
            ngo_id: NGO ID
            identifier_type: Type of identifier (qr_code or vpa)
            identifier_value: Identifier value
            
        Returns:
            Updated NGO instance
            
        Raises:
            HTTPException: If NGO not found
            
        Requirements: 15.4
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if identifier_type == "qr_code":
            if identifier_value not in ngo.official_qr_codes:
                ngo.official_qr_codes.append(identifier_value)
        elif identifier_type == "vpa":
            if identifier_value not in ngo.official_vpas:
                ngo.official_vpas.append(identifier_value)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid identifier type. Must be 'qr_code' or 'vpa'"
            )
        
        # Mark as modified for SQLAlchemy to detect JSON change
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(ngo, "official_qr_codes" if identifier_type == "qr_code" else "official_vpas")
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(f"Payment identifier registered for NGO {ngo_id}: {identifier_type}")
        
        return ngo


# Singleton instance
ngo_service = NGOService()
