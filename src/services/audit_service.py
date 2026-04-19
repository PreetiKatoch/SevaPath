"""Audit Logging Service for Admin Portal"""
import uuid
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from src.models.admin_audit_log import AdminAuditLog

logger = logging.getLogger(__name__)


class AuditService:
    """
    Service for logging and querying admin actions
    Requirements: BR-1.9
    """
    
    def __init__(self, db: Session):
        """
        Initialize the audit service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def log_action(
        self,
        admin_id: str,
        action: str,
        entity_type: str,
        entity_id: str,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        reason: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> AdminAuditLog:
        """
        Log an admin action to the audit log
        
        Args:
            admin_id: ID of the admin user performing the action
            action: Action type (create, update, delete, approve, reject, map, unmap)
            entity_type: Type of entity (remedy, ngo, cause, mapping, donor)
            entity_id: ID of the entity being acted upon
            old_value: Previous state of the entity (for updates/deletes)
            new_value: New state of the entity (for creates/updates)
            reason: Optional reason for the action
            ip_address: IP address of the admin user
            user_agent: User agent string of the admin user
        
        Returns:
            Created AdminAuditLog instance
        
        Requirements: BR-1.9
        """
        audit_log = AdminAuditLog(
            id=str(uuid.uuid4()),
            admin_id=admin_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            reason=reason,
            ip_address=ip_address,
            user_agent=user_agent,
            created_at=datetime.utcnow()
        )
        
        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)
        
        logger.info(
            f"Audit log created: admin={admin_id}, action={action}, "
            f"entity_type={entity_type}, entity_id={entity_id}"
        )
        
        return audit_log
    
    def get_audit_logs(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        admin_id: Optional[str] = None,
        action: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AdminAuditLog]:
        """
        Query audit logs with filters
        
        Args:
            entity_type: Filter by entity type (remedy, ngo, cause, mapping, donor)
            entity_id: Filter by specific entity ID
            admin_id: Filter by admin user ID
            action: Filter by action type (create, update, delete, approve, reject, map, unmap)
            start_date: Filter logs created after this date (inclusive)
            end_date: Filter logs created before this date (inclusive)
            limit: Maximum number of results to return (default: 100)
            offset: Number of results to skip (default: 0)
        
        Returns:
            List of AdminAuditLog instances matching the filters
        
        Requirements: BR-1.9
        """
        query = self.db.query(AdminAuditLog)
        
        # Apply filters
        filters = []
        
        if entity_type:
            filters.append(AdminAuditLog.entity_type == entity_type)
        
        if entity_id:
            filters.append(AdminAuditLog.entity_id == entity_id)
        
        if admin_id:
            filters.append(AdminAuditLog.admin_id == admin_id)
        
        if action:
            filters.append(AdminAuditLog.action == action)
        
        if start_date:
            filters.append(AdminAuditLog.created_at >= start_date)
        
        if end_date:
            filters.append(AdminAuditLog.created_at <= end_date)
        
        if filters:
            query = query.filter(and_(*filters))
        
        # Order by created_at descending (most recent first)
        query = query.order_by(AdminAuditLog.created_at.desc())
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        results = query.all()
        
        logger.info(
            f"Audit logs queried: filters={len(filters)}, results={len(results)}, "
            f"limit={limit}, offset={offset}"
        )
        
        return results
    
    def get_entity_history(
        self,
        entity_type: str,
        entity_id: str,
        limit: int = 50
    ) -> List[AdminAuditLog]:
        """
        Get complete history of actions for a specific entity
        
        Args:
            entity_type: Type of entity (remedy, ngo, cause, mapping, donor)
            entity_id: ID of the entity
            limit: Maximum number of results to return (default: 50)
        
        Returns:
            List of AdminAuditLog instances for the entity, ordered by date descending
        
        Requirements: BR-1.9
        """
        return self.get_audit_logs(
            entity_type=entity_type,
            entity_id=entity_id,
            limit=limit
        )
    
    def get_admin_activity(
        self,
        admin_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AdminAuditLog]:
        """
        Get all actions performed by a specific admin user
        
        Args:
            admin_id: ID of the admin user
            start_date: Filter logs created after this date (inclusive)
            end_date: Filter logs created before this date (inclusive)
            limit: Maximum number of results to return (default: 100)
        
        Returns:
            List of AdminAuditLog instances for the admin, ordered by date descending
        
        Requirements: BR-1.9
        """
        return self.get_audit_logs(
            admin_id=admin_id,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
    
    def count_audit_logs(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        admin_id: Optional[str] = None,
        action: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> int:
        """
        Count audit logs matching the given filters
        
        Args:
            entity_type: Filter by entity type
            entity_id: Filter by specific entity ID
            admin_id: Filter by admin user ID
            action: Filter by action type
            start_date: Filter logs created after this date (inclusive)
            end_date: Filter logs created before this date (inclusive)
        
        Returns:
            Count of matching audit logs
        """
        query = self.db.query(AdminAuditLog)
        
        # Apply filters
        filters = []
        
        if entity_type:
            filters.append(AdminAuditLog.entity_type == entity_type)
        
        if entity_id:
            filters.append(AdminAuditLog.entity_id == entity_id)
        
        if admin_id:
            filters.append(AdminAuditLog.admin_id == admin_id)
        
        if action:
            filters.append(AdminAuditLog.action == action)
        
        if start_date:
            filters.append(AdminAuditLog.created_at >= start_date)
        
        if end_date:
            filters.append(AdminAuditLog.created_at <= end_date)
        
        if filters:
            query = query.filter(and_(*filters))
        
        count = query.count()
        
        logger.info(f"Audit logs counted: filters={len(filters)}, count={count}")
        
        return count
