"""Cause Management Service for Admin Portal"""
import uuid
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.models.ngo_cause import NGOCause
from src.services.audit_service import AuditService

logger = logging.getLogger(__name__)


class CauseService:
    """
    Service for managing NGO cause CRUD operations
    Requirements: BR-1.3
    """
    
    def __init__(self, db: Session):
        """
        Initialize the cause service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.audit_service = AuditService(db)
    
    def create_cause(
        self,
        cause_code: str,
        display_name: str,
        created_by: str,
        description: Optional[str] = None,
        display_order: int = 1,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGOCause:
        """
        Create a new NGO cause
        
        Args:
            cause_code: Unique cause code (e.g., "Women_skill")
            display_name: Display name for the cause
            created_by: Admin user ID creating the cause
            description: Optional description
            display_order: Display order (default: 1)
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Returns:
            Created NGOCause instance
        
        Raises:
            ValueError: If validation fails
        
        Requirements: BR-1.3, BR-1.9
        """
        # Check for duplicate cause_code
        existing = self.db.query(NGOCause).filter(
            NGOCause.cause_code == cause_code
        ).first()
        
        if existing:
            raise ValueError(f"Cause code already exists: {cause_code}")
        
        # Create cause
        cause = NGOCause(
            id=str(uuid.uuid4()),
            cause_code=cause_code,
            display_name=display_name,
            description=description,
            display_order=display_order,
            is_active=True
        )
        
        self.db.add(cause)
        self.db.commit()
        self.db.refresh(cause)
        
        # Log action
        self.audit_service.log_action(
            admin_id=created_by,
            action='create',
            entity_type='cause',
            entity_id=cause.id,
            new_value=cause.to_dict(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Cause created: {cause.id} - {cause_code}")
        
        return cause
    
    def get_causes(
        self,
        is_active: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[NGOCause]:
        """
        Get causes with optional filters
        
        Args:
            is_active: Filter by active status
            limit: Maximum number of results (default: 100)
            offset: Number of results to skip (default: 0)
        
        Returns:
            List of NGOCause instances
        
        Requirements: BR-1.3
        """
        query = self.db.query(NGOCause)
        
        # Apply filters
        if is_active is not None:
            query = query.filter(NGOCause.is_active == is_active)
        
        # Order by display_order, then display_name
        query = query.order_by(NGOCause.display_order, NGOCause.display_name)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        results = query.all()
        
        logger.info(f"Causes queried: is_active={is_active}, results={len(results)}")
        
        return results
    
    def get_active_causes(self) -> List[NGOCause]:
        """
        Get all active causes for NGO registration dropdown
        
        Returns:
            List of active NGOCause instances ordered by display_order
        
        Requirements: BR-6.1
        """
        return self.get_causes(is_active=True)
    
    def get_cause_by_id(self, cause_id: str) -> Optional[NGOCause]:
        """
        Get a cause by ID
        
        Args:
            cause_id: Cause ID
        
        Returns:
            NGOCause instance or None if not found
        """
        return self.db.query(NGOCause).filter(NGOCause.id == cause_id).first()
    
    def get_cause_by_code(self, cause_code: str) -> Optional[NGOCause]:
        """
        Get a cause by code
        
        Args:
            cause_code: Cause code
        
        Returns:
            NGOCause instance or None if not found
        """
        return self.db.query(NGOCause).filter(NGOCause.cause_code == cause_code).first()
    
    def update_cause(
        self,
        cause_id: str,
        updates: Dict[str, Any],
        updated_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGOCause:
        """
        Update a cause
        
        Args:
            cause_id: Cause ID
            updates: Dictionary of fields to update
            updated_by: Admin user ID performing the update
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Returns:
            Updated NGOCause instance
        
        Raises:
            ValueError: If cause not found or validation fails
        
        Requirements: BR-1.3, BR-1.9
        """
        cause = self.get_cause_by_id(cause_id)
        
        if not cause:
            raise ValueError(f"Cause not found: {cause_id}")
        
        # Store old values for audit
        old_value = cause.to_dict()
        
        # Check for duplicate cause_code if updating
        if 'cause_code' in updates and updates['cause_code'] != cause.cause_code:
            existing = self.db.query(NGOCause).filter(
                and_(
                    NGOCause.cause_code == updates['cause_code'],
                    NGOCause.id != cause_id
                )
            ).first()
            
            if existing:
                raise ValueError(f"Cause code already exists: {updates['cause_code']}")
        
        # Apply updates
        for key, value in updates.items():
            if hasattr(cause, key):
                setattr(cause, key, value)
        
        self.db.commit()
        self.db.refresh(cause)
        
        # Log action
        self.audit_service.log_action(
            admin_id=updated_by,
            action='update',
            entity_type='cause',
            entity_id=cause.id,
            old_value=old_value,
            new_value=cause.to_dict(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Cause updated: {cause.id}")
        
        return cause
    
    def delete_cause(
        self,
        cause_id: str,
        deleted_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """
        Soft delete a cause (set is_active = False)
        
        Args:
            cause_id: Cause ID
            deleted_by: Admin user ID performing the deletion
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Raises:
            ValueError: If cause not found
        
        Requirements: BR-1.3, BR-1.9
        """
        cause = self.get_cause_by_id(cause_id)
        
        if not cause:
            raise ValueError(f"Cause not found: {cause_id}")
        
        # Store old values for audit
        old_value = cause.to_dict()
        
        # Soft delete
        cause.is_active = False
        
        self.db.commit()
        
        # Log action
        self.audit_service.log_action(
            admin_id=deleted_by,
            action='delete',
            entity_type='cause',
            entity_id=cause.id,
            old_value=old_value,
            new_value={'is_active': False},
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Cause deleted (soft): {cause.id}")
    
    def count_causes(
        self,
        is_active: Optional[bool] = None
    ) -> int:
        """
        Count causes matching the given filters
        
        Args:
            is_active: Filter by active status
        
        Returns:
            Count of matching causes
        """
        query = self.db.query(NGOCause)
        
        if is_active is not None:
            query = query.filter(NGOCause.is_active == is_active)
        
        count = query.count()
        
        logger.info(f"Causes counted: is_active={is_active}, count={count}")
        
        return count
