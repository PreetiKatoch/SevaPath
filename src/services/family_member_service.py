"""
Family Member Service for managing family member CRUD operations.

This service orchestrates:
- Creating and encrypting family member PII data
- Geocoding birth places to coordinates
- Calculating and storing dasha periods for family members
- Managing family member lifecycle (CRUD with soft delete)
- Ownership verification for all operations
- Audit logging for compliance

Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.4, 3.1, 3.2, 3.5, 4.1, 4.3, 4.4, 4.5, 5.1, 5.2, 5.3, 5.4, 20.1, 20.2, 20.3, 20.5
"""
import logging
from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import uuid

from src.models.family_member import FamilyMember, RelationshipType
from src.models.audit_log import AuditLog, ActionType, UserRole
from src.schemas.family_member import FamilyMemberCreate, FamilyMemberUpdate
from src.services.vedic_astrology_service import VedicAstrologyService, VedicAstrologyError
from src.config import settings
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class FamilyMemberServiceError(Exception):
    """Custom exception for family member service errors"""
    pass


class FamilyMemberService:
    """
    Service for managing family member CRUD operations.
    
    This service handles:
    - Family member creation with PII encryption
    - Geocoding of birth locations
    - Dasha period calculation and storage
    - Ownership verification
    - Soft deletion
    
    Requirements: 1.1, 1.2, 2.1, 3.1, 4.1
    """
    
    def __init__(self, db: Session, vedic_service: Optional[VedicAstrologyService] = None):
        """
        Initialize the Family Member Service.
        
        Args:
            db: Database session
            vedic_service: Optional VedicAstrologyService instance (creates new if not provided)
        """
        self.db = db
        self.vedic_service = vedic_service or VedicAstrologyService()
        
        # Initialize geocoder
        self.geocoder = Nominatim(
            user_agent=settings.geocoding_user_agent,
            timeout=10
        )
        
        logger.info("FamilyMemberService initialized")
    
    def _geocode_place(self, place_name: str) -> Tuple[Optional[float], Optional[float]]:
        """
        Convert place name to latitude and longitude coordinates.
        
        Requirements: 5.1, 5.2
        
        Args:
            place_name: Name of the place to geocode
            
        Returns:
            Tuple of (latitude, longitude) or (None, None) if geocoding fails
        """
        try:
            location = self.geocoder.geocode(place_name)
            
            if location:
                logger.info(f"Geocoded '{place_name}' to ({location.latitude}, {location.longitude})")
                return location.latitude, location.longitude
            else:
                logger.warning(f"Could not geocode place: {place_name}")
                return None, None
                
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding service error for '{place_name}': {str(e)}")
            return None, None
        except Exception as e:
            logger.error(f"Unexpected error during geocoding: {str(e)}")
            return None, None
    
    def _should_recalculate_dasha(self, family_member: FamilyMember) -> bool:
        """
        Check if dasha should be recalculated based on 30-day TTL.
        
        Requirements: 19.4
        
        Args:
            family_member: FamilyMember object to check
            
        Returns:
            True if dasha should be recalculated, False otherwise
        """
        # If never calculated, should calculate
        if not family_member.dasha_last_calculated:
            return True
        
        # If calculated more than 30 days ago, should recalculate
        from datetime import timedelta
        ttl_days = 30
        age = datetime.utcnow() - family_member.dasha_last_calculated
        
        if age > timedelta(days=ttl_days):
            logger.info(
                f"Dasha for family member {family_member.id} is {age.days} days old "
                f"(TTL: {ttl_days} days), will recalculate"
            )
            return True
        
        return False
    
    def _calculate_dasha_for_family_member(self, family_member: FamilyMember, force: bool = False) -> None:
        """
        Calculate and store dasha periods for a family member.
        
        This method implements caching with a 30-day TTL. Dasha is only recalculated if:
        - Never calculated before
        - Older than 30 days (TTL expired)
        - force=True (e.g., after birth detail updates)
        
        Requirements: 5.1, 5.2, 5.3, 5.4, 19.4
        
        Args:
            family_member: FamilyMember object to calculate dasha for
            force: If True, bypass cache and recalculate regardless of TTL
            
        Raises:
            VedicAstrologyError: If dasha calculation fails
        """
        if not family_member.can_calculate_dasha():
            logger.warning(
                f"Cannot calculate dasha for family member {family_member.id}: "
                f"incomplete birth details"
            )
            return
        
        # Check if recalculation is needed (unless forced)
        if not force and not self._should_recalculate_dasha(family_member):
            logger.debug(
                f"Dasha for family member {family_member.id} is still valid "
                f"(cached {(datetime.utcnow() - family_member.dasha_last_calculated).days} days ago)"
            )
            return
        
        try:
            # Calculate dasha periods using VedicAstrologyService
            dasha_periods = self.vedic_service.calculate_dasha_periods(
                date_of_birth=family_member.birth_date,
                time_of_birth=family_member.birth_time,
                latitude=family_member.birth_latitude,
                longitude=family_member.birth_longitude
            )
            
            # Store Mahadasha and Antardasha in family_member record
            family_member.current_mahadasha = dasha_periods.mahadasha.planet
            family_member.mahadasha_start_date = dasha_periods.mahadasha.start_date
            family_member.mahadasha_end_date = dasha_periods.mahadasha.end_date
            
            family_member.current_antardasha = dasha_periods.antardasha.planet
            family_member.antardasha_start_date = dasha_periods.antardasha.start_date
            family_member.antardasha_end_date = dasha_periods.antardasha.end_date
            
            family_member.dasha_last_calculated = datetime.utcnow()
            family_member.dasha_source = 'calculated'
            
            log_db_operation('UPDATE', 'family_members', family_member.id, {'dasha_calculated': True})
            
            self.db.commit()
            
            logger.info(
                f"Calculated dasha for family member {family_member.id}: "
                f"Mahadasha={family_member.current_mahadasha}, "
                f"Antardasha={family_member.current_antardasha}"
            )
            
        except VedicAstrologyError as e:
            logger.error(f"Dasha calculation failed for family member {family_member.id}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during dasha calculation: {str(e)}")
            raise VedicAstrologyError(f"Dasha calculation failed: {str(e)}")
    
    @trace_execution
    def create_family_member(
        self,
        donor_id: str,
        family_member_data: FamilyMemberCreate
    ) -> FamilyMember:
        """
        Create a new family member with encrypted PII and dasha calculation.
        
        This method:
        1. Creates family member record with encrypted PII
        2. Geocodes birth place to coordinates
        3. Stores in database
        4. Calculates dasha if coordinates available
        
        Requirements: 1.1, 1.2, 1.3, 5.1, 5.2, 5.3, 5.4
        
        Args:
            donor_id: ID of the donor who owns this family member
            family_member_data: Family member data from API request
            
        Returns:
            Created FamilyMember object
            
        Raises:
            FamilyMemberServiceError: If creation fails
        """
        try:
            # Geocode birth place
            latitude, longitude = self._geocode_place(family_member_data.birth_place)
            
            # Create family member
            family_member = FamilyMember(
                id=str(uuid.uuid4()),
                donor_id=donor_id,
                relationship_type=family_member_data.relationship_type
            )
            
            # Set encrypted properties (encryption happens automatically via property setters)
            family_member.name = family_member_data.name
            family_member.birth_date = family_member_data.birth_date
            family_member.birth_time = family_member_data.birth_time
            family_member.birth_place = family_member_data.birth_place
            family_member.birth_latitude = latitude
            family_member.birth_longitude = longitude
            
            # Add to database
            self.db.add(family_member)
            log_db_operation('INSERT', 'family_members', family_member.id, {
                'donor_id': donor_id,
                'relationship': family_member_data.relationship_type.value
            })
            
            self.db.commit()
            self.db.refresh(family_member)
            
            logger.info(f"Created family member {family_member.id} for donor {donor_id}")
            
            # Audit log creation (Requirement 20.1)
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.FAMILY_MEMBER_CREATED,
                user_id=donor_id,
                user_role=UserRole.DONOR,
                resource_type="family_member",
                resource_id=family_member.id,
                details={
                    "relationship_type": family_member_data.relationship_type.value,
                    "has_coordinates": latitude is not None and longitude is not None
                },
                timestamp=datetime.utcnow()
            )
            self.db.add(audit_log)
            self.db.commit()
            
            # Calculate dasha if coordinates available
            if latitude and longitude:
                try:
                    self._calculate_dasha_for_family_member(family_member, force=True)
                    self.db.refresh(family_member)
                except Exception as e:
                    # Log error but don't fail the creation
                    logger.error(f"Failed to calculate dasha after creation: {str(e)}")
            else:
                logger.warning(
                    f"Cannot calculate dasha for family member {family_member.id}: "
                    f"geocoding failed for '{family_member_data.birth_place}'"
                )
            
            return family_member
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create family member: {str(e)}")
            raise FamilyMemberServiceError(f"Failed to create family member: {str(e)}")
    
    @trace_execution
    def get_family_members(
        self,
        donor_id: str,
        include_deleted: bool = False,
        limit: int = 50,
        offset: int = 0
    ) -> List[FamilyMember]:
        """
        Get all family members for a donor with soft-delete filtering.
        
        Requirements: 2.1, 2.2, 4.5
        
        Args:
            donor_id: ID of the donor
            include_deleted: If True, include soft-deleted family members
            limit: Maximum number of results to return
            offset: Number of results to skip
            
        Returns:
            List of FamilyMember objects
        """
        query = self.db.query(FamilyMember).filter(FamilyMember.donor_id == donor_id)
        
        # Filter out soft-deleted records unless explicitly requested
        if not include_deleted:
            query = query.filter(FamilyMember.deleted_at.is_(None))
        
        # Order by relationship type then name
        query = query.order_by(
            FamilyMember.relationship_type,
            FamilyMember.encrypted_name
        )
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        family_members = query.all()
        
        logger.debug(
            f"Retrieved {len(family_members)} family members for donor {donor_id} "
            f"(include_deleted={include_deleted})"
        )
        
        return family_members
    
    @trace_execution
    def get_family_member_by_id(
        self,
        family_member_id: str,
        donor_id: str,
        refresh_stale_dasha: bool = True
    ) -> Optional[FamilyMember]:
        """
        Get a specific family member with ownership verification.
        
        This method optionally refreshes stale dasha calculations (older than 30 days)
        when retrieving the family member.
        
        Requirements: 2.4, 2.5, 19.4
        
        Args:
            family_member_id: ID of the family member
            donor_id: ID of the donor (for ownership verification)
            refresh_stale_dasha: If True, recalculate dasha if older than 30 days
            
        Returns:
            FamilyMember object if found and owned by donor, None otherwise
            
        Raises:
            PermissionError: If family member exists but doesn't belong to donor
        """
        family_member = self.db.query(FamilyMember).filter(
            FamilyMember.id == family_member_id,
            FamilyMember.deleted_at.is_(None)
        ).first()
        
        if not family_member:
            logger.debug(f"Family member {family_member_id} not found")
            return None
        
        # Verify ownership
        if family_member.donor_id != donor_id:
            logger.warning(
                f"Ownership verification failed: family member {family_member_id} "
                f"belongs to donor {family_member.donor_id}, not {donor_id}"
            )
            raise PermissionError("Family member does not belong to this donor")
        
        # Refresh stale dasha if requested and needed
        if refresh_stale_dasha and self._should_recalculate_dasha(family_member):
            try:
                logger.info(f"Refreshing stale dasha for family member {family_member_id}")
                self._calculate_dasha_for_family_member(family_member, force=True)
                self.db.refresh(family_member)
            except Exception as e:
                # Log error but don't fail the retrieval
                logger.error(f"Failed to refresh stale dasha: {str(e)}")
        
        logger.debug(f"Retrieved family member {family_member_id} for donor {donor_id}")
        return family_member
    
    @trace_execution
    def update_family_member(
        self,
        family_member_id: str,
        donor_id: str,
        update_data: FamilyMemberUpdate
    ) -> FamilyMember:
        """
        Update a family member with ownership check and dasha invalidation.
        
        This method:
        1. Verifies ownership
        2. Updates fields (with encryption for PII)
        3. Invalidates dasha if birth details changed
        4. Recalculates dasha if needed
        
        Requirements: 3.1, 3.2, 3.5
        
        Args:
            family_member_id: ID of the family member to update
            donor_id: ID of the donor (for ownership verification)
            update_data: Update data from API request
            
        Returns:
            Updated FamilyMember object
            
        Raises:
            FamilyMemberServiceError: If family member not found
            PermissionError: If ownership verification fails
        """
        # Get family member with ownership check
        family_member = self.get_family_member_by_id(family_member_id, donor_id)
        
        if not family_member:
            raise FamilyMemberServiceError(f"Family member {family_member_id} not found")
        
        # Track if birth details changed (for dasha invalidation)
        birth_details_changed = False
        
        try:
            # Update fields
            if update_data.name is not None:
                family_member.name = update_data.name
            
            if update_data.relationship_type is not None:
                family_member.relationship_type = update_data.relationship_type
            
            if update_data.birth_date is not None:
                family_member.birth_date = update_data.birth_date
                birth_details_changed = True
            
            if update_data.birth_time is not None:
                family_member.birth_time = update_data.birth_time
                birth_details_changed = True
            
            if update_data.birth_place is not None:
                family_member.birth_place = update_data.birth_place
                # Re-geocode the new place
                latitude, longitude = self._geocode_place(update_data.birth_place)
                family_member.birth_latitude = latitude
                family_member.birth_longitude = longitude
                birth_details_changed = True
            
            # Invalidate dasha if birth details changed
            if birth_details_changed:
                family_member.dasha_last_calculated = None
                family_member.current_mahadasha = None
                family_member.current_antardasha = None
                family_member.mahadasha_start_date = None
                family_member.mahadasha_end_date = None
                family_member.antardasha_start_date = None
                family_member.antardasha_end_date = None
                
                logger.info(f"Invalidated dasha for family member {family_member_id} due to birth detail changes")
            
            log_db_operation('UPDATE', 'family_members', family_member_id, {
                'birth_details_changed': birth_details_changed
            })
            
            self.db.commit()
            self.db.refresh(family_member)
            
            logger.info(f"Updated family member {family_member_id}")
            
            # Audit log update (Requirement 20.2)
            changed_fields = []
            if update_data.name is not None:
                changed_fields.append("name")
            if update_data.relationship_type is not None:
                changed_fields.append("relationship_type")
            if update_data.birth_date is not None:
                changed_fields.append("birth_date")
            if update_data.birth_time is not None:
                changed_fields.append("birth_time")
            if update_data.birth_place is not None:
                changed_fields.append("birth_place")
            
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.FAMILY_MEMBER_UPDATED,
                user_id=donor_id,
                user_role=UserRole.DONOR,
                resource_type="family_member",
                resource_id=family_member_id,
                details={
                    "changed_fields": changed_fields,
                    "birth_details_changed": birth_details_changed
                },
                timestamp=datetime.utcnow()
            )
            self.db.add(audit_log)
            self.db.commit()
            
            # Recalculate dasha if birth details changed and coordinates available
            if birth_details_changed and family_member.can_calculate_dasha():
                try:
                    self._calculate_dasha_for_family_member(family_member, force=True)
                    self.db.refresh(family_member)
                except Exception as e:
                    # Log error but don't fail the update
                    logger.error(f"Failed to recalculate dasha after update: {str(e)}")
            
            return family_member
            
        except PermissionError:
            # Re-raise permission errors
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update family member: {str(e)}")
            raise FamilyMemberServiceError(f"Failed to update family member: {str(e)}")
    
    @trace_execution
    def delete_family_member(
        self,
        family_member_id: str,
        donor_id: str
    ) -> None:
        """
        Soft delete a family member.
        
        This preserves the record for donation history and audit purposes.
        
        Requirements: 4.1, 4.3, 4.4, 4.5
        
        Args:
            family_member_id: ID of the family member to delete
            donor_id: ID of the donor (for ownership verification)
            
        Raises:
            FamilyMemberServiceError: If family member not found
            PermissionError: If ownership verification fails
        """
        # Get family member with ownership check
        family_member = self.get_family_member_by_id(family_member_id, donor_id)
        
        if not family_member:
            raise FamilyMemberServiceError(f"Family member {family_member_id} not found")
        
        try:
            # Soft delete by setting deleted_at timestamp
            family_member.deleted_at = datetime.utcnow()
            
            log_db_operation('SOFT_DELETE', 'family_members', family_member_id, {
                'donor_id': donor_id
            })
            
            self.db.commit()
            
            logger.info(f"Soft deleted family member {family_member_id}")
            
            # Audit log deletion (Requirement 20.3)
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.FAMILY_MEMBER_DELETED,
                user_id=donor_id,
                user_role=UserRole.DONOR,
                resource_type="family_member",
                resource_id=family_member_id,
                details={
                    "relationship_type": family_member.relationship_type.value
                },
                timestamp=datetime.utcnow()
            )
            self.db.add(audit_log)
            self.db.commit()
            
        except PermissionError:
            # Re-raise permission errors
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete family member: {str(e)}")
            raise FamilyMemberServiceError(f"Failed to delete family member: {str(e)}")
