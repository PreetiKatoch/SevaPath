"""Admin NGO Management Service"""
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, String

from src.models.ngo import NGO
from src.services.audit_service import AuditService

logger = logging.getLogger(__name__)


class AdminNGOService:
    """
    Service for admin NGO management operations
    Requirements: BR-1.4
    """
    
    def __init__(self, db: Session):
        """
        Initialize the admin NGO service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.audit_service = AuditService(db)
    
    def search_ngos(
        self,
        query: Optional[str] = None,
        status: Optional[str] = None,
        cause: Optional[str] = None,
        kyc_status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[NGO], int]:
        """
        Search and filter NGOs with pagination
        
        Args:
            query: Search by name or registration_number (partial match, case-insensitive)
            status: Filter by NGO status (pending, approved, rejected)
            cause: Filter by cause (NGOs with this cause in their causes array)
            kyc_status: Filter by KYC status (pending, verified, expired, rejected)
            page: Page number (default 1)
            page_size: Items per page (default 20, max 100)
        
        Returns:
            Tuple of (list of NGO instances, total count)
        
        Requirements: BR-1.4
        """
        # Validate page_size
        if page_size > 100:
            page_size = 100
        if page_size < 1:
            page_size = 20
        
        # Validate page
        if page < 1:
            page = 1
        
        # Build query
        db_query = self.db.query(NGO)
        
        # Apply search filter (name or registration_number)
        if query:
            search_pattern = f"%{query}%"
            db_query = db_query.filter(
                or_(
                    func.lower(NGO.name).like(func.lower(search_pattern)),
                    func.lower(NGO.registration_number).like(func.lower(search_pattern))
                )
            )
        
        # Apply status filter
        if status:
            db_query = db_query.filter(NGO.status == status)
        
        # Apply cause filter (JSON array contains - using text cast for JSON type)
        if cause:
            # Cast JSON to text and check if it contains the cause string
            db_query = db_query.filter(
                func.cast(NGO.causes, String).like(f'%"{cause}"%')
            )
        
        # Apply KYC status filter
        if kyc_status:
            db_query = db_query.filter(NGO.kyc_status == kyc_status)
        
        # Get total count before pagination
        total = db_query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        ngos = db_query.order_by(NGO.created_at.desc()).limit(page_size).offset(offset).all()
        
        logger.info(
            f"NGOs searched: query={query}, status={status}, cause={cause}, "
            f"kyc_status={kyc_status}, page={page}, page_size={page_size}, "
            f"results={len(ngos)}, total={total}"
        )
        
        return ngos, total
    
    def get_ngo_by_id(self, ngo_id: str) -> Optional[NGO]:
        """
        Get NGO by ID
        
        Args:
            ngo_id: NGO ID
        
        Returns:
            NGO instance or None if not found
        
        Requirements: BR-1
        """
        ngo = self.db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if ngo:
            logger.info(f"NGO retrieved: {ngo_id}")
        else:
            logger.warning(f"NGO not found: {ngo_id}")
        
        return ngo
    
    def update_ngo(
        self,
        ngo_id: str,
        updates: Dict[str, Any],
        updated_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGO:
        """
        Update NGO details
        
        Args:
            ngo_id: NGO ID
            updates: Dictionary of fields to update
            updated_by: Admin user ID performing the update
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Updated NGO instance
        
        Raises:
            ValueError: If NGO not found or validation fails
        
        Requirements: BR-1
        """
        ngo = self.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        # Store old values for audit
        old_value = {
            "name": ngo.name,
            "description": ngo.description,
            "address": ngo.address,
            "city": ngo.city,
            "state": ngo.state,
            "phone_number": ngo.phone_number,
            "email": ngo.email,
            "website": ngo.website,
            "causes": ngo.causes
        }
        
        # Apply updates
        for key, value in updates.items():
            if hasattr(ngo, key):
                setattr(ngo, key, value)
        
        self.db.commit()
        self.db.refresh(ngo)
        
        # Store new values for audit
        new_value = {
            "name": ngo.name,
            "description": ngo.description,
            "address": ngo.address,
            "city": ngo.city,
            "state": ngo.state,
            "phone_number": ngo.phone_number,
            "email": ngo.email,
            "website": ngo.website,
            "causes": ngo.causes
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=updated_by,
            action="update",
            entity_type="ngo",
            entity_id=ngo_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"NGO updated: {ngo_id}")
        
        return ngo
    
    def delete_ngo(
        self,
        ngo_id: str,
        deleted_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """
        Soft delete NGO (set is_active = False)
        
        Args:
            ngo_id: NGO ID
            deleted_by: Admin user ID performing the deletion
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Raises:
            ValueError: If NGO not found
        
        Requirements: BR-1
        """
        ngo = self.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        # Store old value for audit
        old_value = {
            "id": ngo.id,
            "name": ngo.name,
            "is_active": ngo.is_active
        }
        
        # Soft delete
        ngo.is_active = False
        self.db.commit()
        
        # Store new value for audit
        new_value = {
            "id": ngo.id,
            "name": ngo.name,
            "is_active": False
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=deleted_by,
            action="delete",
            entity_type="ngo",
            entity_id=ngo_id,
            old_value=old_value,
            new_value=new_value,
            reason="Soft delete - set is_active to False",
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"NGO soft deleted: {ngo_id}")
    
    def approve_ngo(
        self,
        ngo_id: str,
        approved_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGO:
        """
        Approve an NGO (change status from pending to approved)
        
        Args:
            ngo_id: NGO ID
            approved_by: Admin user ID performing the approval
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Approved NGO instance
        
        Raises:
            ValueError: If NGO not found or not in pending status
        
        Requirements: BR-1.5
        """
        ngo = self.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        if ngo.status != "pending":
            raise ValueError(f"NGO is not in pending status. Current status: {ngo.status}")
        
        # Store old value for audit
        old_value = {
            "id": ngo.id,
            "name": ngo.name,
            "status": ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status)
        }
        
        # Approve NGO
        from src.models.ngo import NGOStatus
        ngo.status = NGOStatus.APPROVED
        self.db.commit()
        self.db.refresh(ngo)
        
        # Store new value for audit
        new_value = {
            "id": ngo.id,
            "name": ngo.name,
            "status": ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status)
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=approved_by,
            action="approve",
            entity_type="ngo",
            entity_id=ngo_id,
            old_value=old_value,
            new_value=new_value,
            reason="NGO approved by admin",
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"NGO approved: {ngo_id} by admin {approved_by}")
        
        return ngo
    
    def reject_ngo(
        self,
        ngo_id: str,
        rejected_by: str,
        reason: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGO:
        """
        Reject an NGO (change status from pending to rejected)
        
        Args:
            ngo_id: NGO ID
            rejected_by: Admin user ID performing the rejection
            reason: Rejection reason (min 10 characters)
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Rejected NGO instance
        
        Raises:
            ValueError: If NGO not found, not in pending status, or reason too short
        
        Requirements: BR-1.5
        """
        ngo = self.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        if ngo.status != "pending":
            raise ValueError(f"NGO is not in pending status. Current status: {ngo.status}")
        
        if not reason or len(reason.strip()) < 10:
            raise ValueError("Rejection reason must be at least 10 characters")
        
        # Store old value for audit
        old_value = {
            "id": ngo.id,
            "name": ngo.name,
            "status": ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status)
        }
        
        # Reject NGO
        from src.models.ngo import NGOStatus
        ngo.status = NGOStatus.REJECTED
        self.db.commit()
        self.db.refresh(ngo)
        
        # Store new value for audit
        new_value = {
            "id": ngo.id,
            "name": ngo.name,
            "status": ngo.status.value if hasattr(ngo.status, 'value') else str(ngo.status)
        }
        
        # Log audit with rejection reason
        self.audit_service.log_action(
            admin_id=rejected_by,
            action="reject",
            entity_type="ngo",
            entity_id=ngo_id,
            old_value=old_value,
            new_value=new_value,
            reason=reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"NGO rejected: {ngo_id} by admin {rejected_by}, reason: {reason}")
        
        return ngo
    
    def update_kyc_status(
        self,
        ngo_id: str,
        kyc_status: str,
        updated_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGO:
        """
        Update NGO KYC status
        
        When status set to 'verified':
        - Set last_kyc_updated = current date
        - Calculate kyc_expiry_date = last_kyc_updated + 1 year
        
        Args:
            ngo_id: NGO ID
            updated_by: Admin user ID performing the update
            kyc_status: New KYC status (verified, rejected, pending)
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Updated NGO instance
        
        Raises:
            ValueError: If NGO not found or invalid KYC status
        
        Requirements: BR-1.7, BR-7
        """
        from datetime import date, timedelta
        
        ngo = self.get_ngo_by_id(ngo_id)
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        # Validate KYC status
        valid_statuses = ['pending', 'verified', 'rejected', 'expired']
        if kyc_status not in valid_statuses:
            raise ValueError(f"Invalid KYC status. Must be one of: {', '.join(valid_statuses)}")
        
        # Store old value for audit
        old_value = {
            "id": ngo.id,
            "name": ngo.name,
            "kyc_status": ngo.kyc_status,
            "last_kyc_updated": ngo.last_kyc_updated.isoformat() if ngo.last_kyc_updated else None,
            "kyc_expiry_date": ngo.kyc_expiry_date.isoformat() if ngo.kyc_expiry_date else None
        }
        
        # Update KYC status
        ngo.kyc_status = kyc_status
        
        # If status is 'verified', set last_kyc_updated and calculate expiry
        if kyc_status == 'verified':
            ngo.last_kyc_updated = date.today()
            ngo.kyc_expiry_date = ngo.last_kyc_updated + timedelta(days=365)
        
        self.db.commit()
        self.db.refresh(ngo)
        
        # Store new value for audit
        new_value = {
            "id": ngo.id,
            "name": ngo.name,
            "kyc_status": ngo.kyc_status,
            "last_kyc_updated": ngo.last_kyc_updated.isoformat() if ngo.last_kyc_updated else None,
            "kyc_expiry_date": ngo.kyc_expiry_date.isoformat() if ngo.kyc_expiry_date else None
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=updated_by,
            action="update_kyc",
            entity_type="ngo",
            entity_id=ngo_id,
            old_value=old_value,
            new_value=new_value,
            reason=f"KYC status updated to {kyc_status}",
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"NGO KYC updated: {ngo_id} by admin {updated_by}, status: {kyc_status}")
        
        return ngo
