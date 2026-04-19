"""NGO Remedy Mapping Service for admin-controlled NGO-to-remedy mappings"""
import uuid
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.models.ngo_remedy_mapping import NGORemedyMapping
from src.models.ngo import NGO, NGOStatus
from src.models.remedy import Remedy
from src.services.audit_service import AuditService

logger = logging.getLogger(__name__)


class NGORemedyMappingService:
    """
    Service for admin-controlled NGO-to-remedy mapping operations
    Requirements: BR-1.6
    """
    
    def __init__(self, db: Session):
        """
        Initialize the NGO remedy mapping service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.audit_service = AuditService(db)
    
    def map_ngo_to_remedy(
        self,
        ngo_id: str,
        remedy_id: str,
        mapped_by: str,
        mapping_reason: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> NGORemedyMapping:
        """
        Map an NGO to a remedy (admin-controlled)
        
        Args:
            ngo_id: NGO ID
            remedy_id: Remedy ID
            mapped_by: Admin user ID performing the mapping
            mapping_reason: Reason for mapping (min 10 characters)
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Created NGORemedyMapping instance
        
        Raises:
            ValueError: If validation fails (NGO not approved, remedy not active, 
                       reason too short, duplicate mapping)
        
        Requirements: BR-1.6
        """
        # Validate mapping reason
        if not mapping_reason or len(mapping_reason.strip()) < 10:
            raise ValueError("Mapping reason must be at least 10 characters")
        
        # Validate NGO exists and is approved
        ngo = self.db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        if ngo.status != NGOStatus.APPROVED:
            raise ValueError(f"NGO must be approved before mapping. Current status: {ngo.status}")
        
        # Validate remedy exists and is active
        remedy = self.db.query(Remedy).filter(Remedy.id == remedy_id).first()
        if not remedy:
            raise ValueError(f"Remedy not found: {remedy_id}")
        
        if not remedy.is_active:
            raise ValueError(f"Remedy must be active for mapping. Remedy {remedy_id} is inactive")
        
        # Check for duplicate mapping
        existing_mapping = self.db.query(NGORemedyMapping).filter(
            and_(
                NGORemedyMapping.ngo_id == ngo_id,
                NGORemedyMapping.remedy_id == remedy_id
            )
        ).first()
        
        if existing_mapping:
            raise ValueError(
                f"Mapping already exists between NGO {ngo_id} and remedy {remedy_id}. "
                f"Mapping ID: {existing_mapping.id}"
            )
        
        # Create mapping
        mapping = NGORemedyMapping(
            id=str(uuid.uuid4()),
            ngo_id=ngo_id,
            remedy_id=remedy_id,
            status='approved',
            mapped_by=mapped_by,
            mapping_reason=mapping_reason.strip(),
            is_active=True
        )
        
        self.db.add(mapping)
        self.db.commit()
        self.db.refresh(mapping)
        
        # Log audit
        self.audit_service.log_action(
            admin_id=mapped_by,
            action="map",
            entity_type="ngo_remedy_mapping",
            entity_id=mapping.id,
            new_value={
                "ngo_id": ngo_id,
                "remedy_id": remedy_id,
                "status": "approved",
                "mapping_reason": mapping_reason.strip()
            },
            reason=mapping_reason.strip(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"NGO {ngo_id} mapped to remedy {remedy_id} by admin {mapped_by}. "
            f"Mapping ID: {mapping.id}"
        )
        
        return mapping
    
    def unmap_ngo_from_remedy(
        self,
        mapping_id: str,
        unmapped_by: str,
        reason: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """
        Unmap an NGO from a remedy (soft delete)
        
        Args:
            mapping_id: Mapping ID
            unmapped_by: Admin user ID performing the unmapping
            reason: Reason for unmapping (min 10 characters)
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Raises:
            ValueError: If mapping not found or reason too short
        
        Requirements: BR-1.6
        """
        # Validate reason
        if not reason or len(reason.strip()) < 10:
            raise ValueError("Unmapping reason must be at least 10 characters")
        
        # Get mapping
        mapping = self.db.query(NGORemedyMapping).filter(
            NGORemedyMapping.id == mapping_id
        ).first()
        
        if not mapping:
            raise ValueError(f"Mapping not found: {mapping_id}")
        
        # Store old value for audit
        old_value = {
            "id": mapping.id,
            "ngo_id": mapping.ngo_id,
            "remedy_id": mapping.remedy_id,
            "status": mapping.status,
            "is_active": mapping.is_active
        }
        
        # Soft delete
        mapping.is_active = False
        self.db.commit()
        
        # Store new value for audit
        new_value = {
            "id": mapping.id,
            "ngo_id": mapping.ngo_id,
            "remedy_id": mapping.remedy_id,
            "status": mapping.status,
            "is_active": False
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=unmapped_by,
            action="unmap",
            entity_type="ngo_remedy_mapping",
            entity_id=mapping_id,
            old_value=old_value,
            new_value=new_value,
            reason=reason.strip(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(
            f"Mapping {mapping_id} unmapped by admin {unmapped_by}. "
            f"NGO: {mapping.ngo_id}, Remedy: {mapping.remedy_id}"
        )
    
    def get_mappings_for_ngo(
        self,
        ngo_id: str,
        include_inactive: bool = False
    ) -> List[NGORemedyMapping]:
        """
        Get all remedy mappings for an NGO
        
        Args:
            ngo_id: NGO ID
            include_inactive: Whether to include inactive mappings
        
        Returns:
            List of NGORemedyMapping instances
        
        Requirements: BR-1.6
        """
        query = self.db.query(NGORemedyMapping).filter(
            NGORemedyMapping.ngo_id == ngo_id
        )
        
        if not include_inactive:
            query = query.filter(NGORemedyMapping.is_active == True)
        
        mappings = query.order_by(NGORemedyMapping.mapped_at.desc()).all()
        
        logger.info(
            f"Retrieved {len(mappings)} mappings for NGO {ngo_id} "
            f"(include_inactive={include_inactive})"
        )
        
        return mappings
    
    def get_ngos_for_remedy(
        self,
        remedy_id: str,
        status: str = 'approved'
    ) -> List[NGO]:
        """
        Get all NGOs mapped to a remedy
        
        Args:
            remedy_id: Remedy ID
            status: Mapping status filter (default: 'approved')
        
        Returns:
            List of NGO instances
        
        Requirements: BR-1.6
        """
        ngos = self.db.query(NGO).join(
            NGORemedyMapping,
            NGO.id == NGORemedyMapping.ngo_id
        ).filter(
            NGORemedyMapping.remedy_id == remedy_id,
            NGORemedyMapping.status == status,
            NGORemedyMapping.is_active == True,
            NGO.status == NGOStatus.APPROVED,
            NGO.is_active == True
        ).order_by(NGO.rating_overall.desc()).all()
        
        logger.info(
            f"Retrieved {len(ngos)} NGOs for remedy {remedy_id} "
            f"(status={status})"
        )
        
        return ngos
    
    def get_remedies_for_ngo(
        self,
        ngo_id: str,
        status: str = 'approved'
    ) -> List[Remedy]:
        """
        Get all remedies mapped to an NGO
        
        Args:
            ngo_id: NGO ID
            status: Mapping status filter (default: 'approved')
        
        Returns:
            List of Remedy instances
        
        Requirements: BR-1.6
        """
        remedies = self.db.query(Remedy).join(
            NGORemedyMapping,
            Remedy.id == NGORemedyMapping.remedy_id
        ).filter(
            NGORemedyMapping.ngo_id == ngo_id,
            NGORemedyMapping.status == status,
            NGORemedyMapping.is_active == True,
            Remedy.is_active == True
        ).order_by(Remedy.priority).all()
        
        logger.info(
            f"Retrieved {len(remedies)} remedies for NGO {ngo_id} "
            f"(status={status})"
        )
        
        return remedies
