"""Admin Donor Management Service"""
import logging
from typing import Optional, List, Tuple, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from src.models.donor import Donor
from src.services.audit_service import AuditService

logger = logging.getLogger(__name__)


class AdminDonorService:
    """
    Service for admin donor management operations
    Requirements: BR-1
    """
    
    def __init__(self, db: Session):
        """
        Initialize the admin donor service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.audit_service = AuditService(db)
    
    def search_donors(
        self,
        query: Optional[str] = None,
        dasha_source: Optional[str] = None,
        kyc_status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Donor], int]:
        """
        Search and filter donors with pagination
        
        Args:
            query: Search by name or email (partial match, case-insensitive)
            dasha_source: Filter by dasha source (calculated, manual_override)
            kyc_status: Filter by KYC status (pending, verified, expired, rejected)
            page: Page number (default 1)
            page_size: Items per page (default 20, max 100)
        
        Returns:
            Tuple of (list of Donor instances, total count)
        
        Requirements: BR-1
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
        db_query = self.db.query(Donor)
        
        # Apply search filter (name or email)
        # Note: email is encrypted, so we need to decrypt all and filter in Python
        # For now, we'll only search by name for performance
        if query:
            search_pattern = f"%{query}%"
            db_query = db_query.filter(
                func.lower(Donor.name).like(func.lower(search_pattern))
            )
        
        # Apply dasha_source filter
        if dasha_source:
            db_query = db_query.filter(Donor.dasha_source == dasha_source)
        
        # Apply KYC status filter
        if kyc_status:
            db_query = db_query.filter(Donor.kyc_status == kyc_status)
        
        # Get total count before pagination
        total = db_query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        donors = db_query.order_by(Donor.created_at.desc()).limit(page_size).offset(offset).all()
        
        # If query provided and we're searching email, filter in Python
        if query:
            filtered_donors = []
            for donor in donors:
                try:
                    # Check if query matches name (already filtered) or email
                    if query.lower() in donor.name.lower():
                        filtered_donors.append(donor)
                    else:
                        # Try to match email (decrypt and check)
                        email = donor.email
                        if email and query.lower() in email.lower():
                            filtered_donors.append(donor)
                except Exception as e:
                    logger.warning(f"Error decrypting donor email: {str(e)}")
                    # Include donor if name matched
                    if query.lower() in donor.name.lower():
                        filtered_donors.append(donor)
            
            donors = filtered_donors
        
        logger.info(
            f"Donors searched: query={query}, dasha_source={dasha_source}, "
            f"kyc_status={kyc_status}, page={page}, page_size={page_size}, "
            f"results={len(donors)}, total={total}"
        )
        
        return donors, total
    
    def get_donor_by_id(self, donor_id: str) -> Optional[Donor]:
        """
        Get donor by ID
        
        Args:
            donor_id: Donor ID
        
        Returns:
            Donor instance or None if not found
        
        Requirements: BR-1
        """
        donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
        
        if donor:
            logger.info(f"Donor retrieved: {donor_id}")
        else:
            logger.warning(f"Donor not found: {donor_id}")
        
        return donor
    
    def update_donor(
        self,
        donor_id: str,
        updates: dict,
        admin_id: str
    ) -> Donor:
        """
        Update donor details
        
        Args:
            donor_id: Donor ID
            updates: Dictionary of fields to update
            admin_id: Admin user ID performing the update
        
        Returns:
            Updated Donor instance
        
        Requirements: BR-1
        """
        donor = self.get_donor_by_id(donor_id)
        if not donor:
            raise ValueError(f"Donor with ID {donor_id} not found")
        
        # Store old values for audit log
        old_values = {
            "name": donor.name,
            "address": donor.address,
            "place_of_birth": donor.place_of_birth,
            "is_active": donor.is_active
        }
        
        # Update fields
        for field, value in updates.items():
            if hasattr(donor, field):
                setattr(donor, field, value)
        
        # Commit changes
        self.db.commit()
        self.db.refresh(donor)
        
        # Log audit entry
        new_values = {
            "name": donor.name,
            "address": donor.address,
            "place_of_birth": donor.place_of_birth,
            "is_active": donor.is_active
        }
        
        self.audit_service.log_action(
            admin_id=admin_id,
            action="update",
            entity_type="donor",
            entity_id=donor_id,
            old_value=old_values,
            new_value=new_values
        )
        
        logger.info(f"Donor updated: {donor_id} by admin {admin_id}")
        
        return donor
    
    def get_donor_by_id(self, donor_id: str) -> Optional[Donor]:
        """
        Get donor by ID
        
        Args:
            donor_id: Donor ID
        
        Returns:
            Donor instance or None if not found
        
        Requirements: BR-1
        """
        donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
        
        if donor:
            logger.info(f"Donor retrieved: {donor_id}")
        else:
            logger.warning(f"Donor not found: {donor_id}")
        
        return donor
    
    def update_donor(
        self,
        donor_id: str,
        updates: dict,
        updated_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Donor:
        """
        Update donor details
        
        Args:
            donor_id: Donor ID
            updates: Dictionary of fields to update
            updated_by: Admin user ID performing the update
            ip_address: IP address of the admin user
            user_agent: User agent string
        
        Returns:
            Updated Donor instance
        
        Raises:
            ValueError: If donor not found or validation fails
        
        Requirements: BR-1
        """
        donor = self.get_donor_by_id(donor_id)
        
        if not donor:
            raise ValueError(f"Donor not found: {donor_id}")
        
        # Store old values for audit (decrypt encrypted fields)
        old_value = {
            "name": donor.name,
            "email": donor.email,
            "phone_number": donor.phone_number,
            "address": donor.address,
            "place_of_birth": donor.place_of_birth,
            "current_mahadasha": donor.current_mahadasha,
            "current_antardasha": donor.current_antardasha,
            "is_active": donor.is_active
        }
        
        # Apply updates
        for key, value in updates.items():
            if hasattr(donor, key):
                setattr(donor, key, value)
        
        self.db.commit()
        self.db.refresh(donor)
        
        # Store new values for audit (decrypt encrypted fields)
        new_value = {
            "name": donor.name,
            "email": donor.email,
            "phone_number": donor.phone_number,
            "address": donor.address,
            "place_of_birth": donor.place_of_birth,
            "current_mahadasha": donor.current_mahadasha,
            "current_antardasha": donor.current_antardasha,
            "is_active": donor.is_active
        }
        
        # Log audit
        self.audit_service.log_action(
            admin_id=updated_by,
            action="update",
            entity_type="donor",
            entity_id=donor_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Donor updated: {donor_id}")
        
        return donor

    
    def update_donor_kyc(
        self,
        donor_id: str,
        kyc_status: str,
        kyc_document_url: Optional[str],
        admin_id: str
    ) -> Donor:
        """
        Update donor KYC status
        
        Args:
            donor_id: Donor ID
            kyc_status: New KYC status (pending, verified, expired, rejected)
            kyc_document_url: Optional URL to KYC document
            admin_id: Admin user ID performing the update
        
        Returns:
            Updated Donor instance
        
        Requirements: BR-1
        """
        donor = self.get_donor_by_id(donor_id)
        if not donor:
            raise ValueError(f"Donor with ID {donor_id} not found")
        
        # Store old values for audit log
        old_values = {
            "kyc_status": donor.kyc_status,
            "kyc_document_url": donor.kyc_document_url
        }
        
        # Update KYC fields
        donor.kyc_status = kyc_status
        if kyc_document_url is not None:
            donor.kyc_document_url = kyc_document_url
        
        # Commit changes
        self.db.commit()
        self.db.refresh(donor)
        
        # Log audit entry
        new_values = {
            "kyc_status": donor.kyc_status,
            "kyc_document_url": donor.kyc_document_url
        }
        
        self.audit_service.log_action(
            admin_id=admin_id,
            action="update_kyc",
            entity_type="donor",
            entity_id=donor_id,
            old_value=old_values,
            new_value=new_values
        )
        
        logger.info(f"Donor KYC updated: {donor_id} to {kyc_status} by admin {admin_id}")
        
        return donor
