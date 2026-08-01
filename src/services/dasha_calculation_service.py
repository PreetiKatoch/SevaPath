"""
Dasha Calculation Service for managing donor birth details and dasha calculations.

This service orchestrates:
- Updating and encrypting donor birth details
- Geocoding place names to coordinates
- Calculating and storing dasha periods
- Managing dasha calculation lifecycle

Requirements: 2.1, 2.3, 2.4, 1.1, 1.2, 1.5, 4.1, 4.5, 6.1
"""
import logging
from datetime import datetime, timedelta, date, time
from typing import Optional
from sqlalchemy.orm import Session
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

from src.models.donor import Donor
from src.services.vedic_astrology_service import VedicAstrologyService, VedicAstrologyError
from src.schemas.vedic_astrology import BirthDetailsRequest, DashaPeriods
from src.config import settings
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class DashaCalculationError(Exception):
    """Custom exception for dasha calculation errors"""
    pass


class DashaCalculationService:
    """
    Service for managing donor birth details and dasha calculations.
    
    This service handles:
    - Birth detail encryption and storage
    - Geocoding of birth locations
    - Dasha period calculation and storage
    - Dasha recalculation triggers
    
    Requirements: 2.1
    """
    
    def __init__(self, db: Session, vedic_service: Optional[VedicAstrologyService] = None):
        """
        Initialize the Dasha Calculation Service.
        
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
        
        logger.info("DashaCalculationService initialized")

    
    def _geocode_place(self, place_name: str) -> tuple[Optional[float], Optional[float]]:
        """
        Convert place name to latitude and longitude coordinates.
        
        Requirements: 1.2, 12.3
        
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
    
    @trace_execution
    def update_donor_birth_details(
        self,
        donor_id: str,
        birth_details: BirthDetailsRequest
    ) -> Donor:
        """
        Update donor's birth details with encryption and geocoding.
        
        This method:
        1. Validates birth details
        2. Encrypts date_of_birth and time_of_birth
        3. Geocodes place_of_birth to coordinates
        4. Stores in donors table
        5. Triggers dasha calculation
        
        Requirements: 1.1, 1.2, 1.5, 6.1
        
        Args:
            donor_id: ID of the donor to update
            birth_details: Birth details from API request
            
        Returns:
            Updated Donor object
            
        Raises:
            DashaCalculationError: If donor not found or update fails
        """
        # Get donor
        donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise DashaCalculationError(f"Donor not found: {donor_id}")
        
        # Validate birth details using VedicAstrologyService
        validation_result = self.vedic_service.validate_birth_details(
            date_of_birth=birth_details.date_of_birth,
            time_of_birth=birth_details.time_of_birth
        )
        
        if not validation_result["valid"]:
            error_msg = "; ".join(validation_result["errors"])
            raise DashaCalculationError(f"Invalid birth details: {error_msg}")
        
        # Log warnings if any
        if validation_result["warnings"]:
            for warning in validation_result["warnings"]:
                logger.warning(f"Birth detail warning for donor {donor_id}: {warning}")
        
        # Geocode place of birth to coordinates
        latitude, longitude = self._geocode_place(birth_details.place_of_birth)
        if latitude is None or longitude is None:
            raise DashaCalculationError(
                f"Could not determine coordinates for '{birth_details.place_of_birth}'. "
                "Please try a more specific place name (e.g. 'Panaji, Goa, India')."
            )

        # Update donor with encrypted birth details
        # The Donor model properties handle encryption automatically
        donor.date_of_birth = birth_details.date_of_birth
        log_db_operation('UPDATE', 'donors', donor.id, {'birth_details_updated': True})
        donor.time_of_birth = birth_details.time_of_birth
        donor.place_of_birth = birth_details.place_of_birth
        donor.birth_latitude = latitude
        donor.birth_longitude = longitude
        
        # Invalidate previous dasha calculations (Requirements: 2.4)
        donor.dasha_last_calculated = None
        donor.current_mahadasha = None
        donor.current_antardasha = None
        donor.mahadasha_start_date = None
        donor.mahadasha_end_date = None
        donor.antardasha_start_date = None
        donor.antardasha_end_date = None
        
        # Commit changes
        try:
            self.db.commit()
            self.db.refresh(donor)
            logger.info(f"Updated birth details for donor {donor_id}")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update birth details: {str(e)}")
            raise DashaCalculationError(f"Failed to update birth details: {str(e)}")
        
        # Trigger dasha calculation now that coordinates are confirmed available
        try:
            self.calculate_and_store_dasha(donor_id)
        except Exception as e:
            # Log error but don't fail the birth details update
            logger.error(f"Failed to calculate dasha after birth details update: {str(e)}")
        
        return donor

    @trace_execution
    def calculate_and_store_dasha(self, donor_id: str) -> DashaPeriods:
        """
        Calculate and store dasha periods for a donor.
        
        This method:
        1. Gets donor's birth details
        2. Decrypts birth details
        3. Calls VedicAstrologyService to calculate dasha
        4. Stores Mahadasha and Antardasha in donors table
        5. Updates dasha_last_calculated timestamp
        
        Requirements: 2.1, 2.3, 2.4
        
        Args:
            donor_id: ID of the donor
            
        Returns:
            DashaPeriods object with calculated periods
            
        Raises:
            DashaCalculationError: If donor not found or calculation fails
        """
        # Get donor
        donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise DashaCalculationError(f"Donor not found: {donor_id}")
        
        # Check if donor has complete birth details
        if not donor.can_calculate_dasha():
            raise DashaCalculationError(
                f"Donor {donor_id} does not have complete birth details for dasha calculation"
            )
        
        # Decrypt birth details (Donor model properties handle decryption)
        date_of_birth = donor.date_of_birth
        time_of_birth = donor.time_of_birth
        latitude = donor.birth_latitude
        longitude = donor.birth_longitude
        
        # Calculate dasha periods using VedicAstrologyService
        try:
            dasha_periods = self.vedic_service.calculate_dasha_periods(
                date_of_birth=date_of_birth,
                time_of_birth=time_of_birth,
                latitude=latitude,
                longitude=longitude
            )
        except VedicAstrologyError as e:
            logger.error(f"Dasha calculation failed for donor {donor_id}: {str(e)}")
            raise DashaCalculationError(f"Dasha calculation failed: {str(e)}")
        
        # Store Mahadasha and Antardasha in donors table
        donor.current_mahadasha = dasha_periods.mahadasha.planet
        log_db_operation('UPDATE', 'donors', donor.id, {'dasha_calculated': True})
        donor.mahadasha_start_date = dasha_periods.mahadasha.start_date
        donor.mahadasha_end_date = dasha_periods.mahadasha.end_date
        
        donor.current_antardasha = dasha_periods.antardasha.planet
        donor.antardasha_start_date = dasha_periods.antardasha.start_date
        donor.antardasha_end_date = dasha_periods.antardasha.end_date
        
        # Update dasha_last_calculated timestamp
        donor.dasha_last_calculated = datetime.utcnow()
        
        # Commit changes
        try:
            self.db.commit()
            self.db.refresh(donor)
            logger.info(
                f"Stored dasha periods for donor {donor_id}: "
                f"Mahadasha={donor.current_mahadasha}, Antardasha={donor.current_antardasha}"
            )
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to store dasha periods: {str(e)}")
            raise DashaCalculationError(f"Failed to store dasha periods: {str(e)}")
        
        return dasha_periods

    
    def is_dasha_outdated(
        self,
        donor: Donor,
        cache_duration_days: Optional[int] = None
    ) -> bool:
        """
        Check if donor's dasha calculation is outdated and needs recalculation.
        
        A dasha is considered outdated if:
        1. It was never calculated (dasha_last_calculated is None)
        2. It was calculated more than cache_duration_days ago
        3. The current date is outside the stored dasha period dates
        
        Requirements: 7.2, 7.3
        
        Args:
            donor: Donor object to check
            cache_duration_days: Number of days before dasha is considered stale
                                (defaults to settings.dasha_cache_duration_days)
            
        Returns:
            True if dasha needs recalculation, False otherwise
        """
        if cache_duration_days is None:
            cache_duration_days = settings.dasha_cache_duration_days
        
        # Check if dasha was never calculated
        if donor.dasha_last_calculated is None:
            logger.debug(f"Dasha outdated for donor {donor.id}: never calculated")
            return True
        
        # Check if calculation is older than cache duration
        age = datetime.utcnow() - donor.dasha_last_calculated
        if age > timedelta(days=cache_duration_days):
            logger.debug(
                f"Dasha outdated for donor {donor.id}: "
                f"calculated {age.days} days ago (threshold: {cache_duration_days})"
            )
            return True
        
        # Check if dasha period has transitioned
        today = date.today()
        
        # Check if Mahadasha period has ended
        if donor.mahadasha_end_date and today > donor.mahadasha_end_date:
            logger.debug(
                f"Dasha outdated for donor {donor.id}: "
                f"Mahadasha ended on {donor.mahadasha_end_date}"
            )
            return True
        
        # Check if Antardasha period has ended
        if donor.antardasha_end_date and today > donor.antardasha_end_date:
            logger.debug(
                f"Dasha outdated for donor {donor.id}: "
                f"Antardasha ended on {donor.antardasha_end_date}"
            )
            return True
        
        # Check if current date is before the stored period (shouldn't happen, but check anyway)
        if donor.mahadasha_start_date and today < donor.mahadasha_start_date:
            logger.warning(
                f"Dasha outdated for donor {donor.id}: "
                f"current date is before Mahadasha start date"
            )
            return True
        
        # Dasha is current
        return False

    @trace_execution
    def get_donor_dasha(
        self,
        donor_id: str,
        force_recalculate: bool = False
    ) -> DashaPeriods:
        """
        Get donor's current dasha periods, recalculating if outdated.
        
        This method:
        1. Checks if dasha exists and is current
        2. Recalculates if outdated (>30 days) or if force_recalculate is True
        3. Returns DashaPeriods object
        
        Requirements: 4.1, 4.5
        
        Args:
            donor_id: ID of the donor
            force_recalculate: If True, force recalculation even if current
            
        Returns:
            DashaPeriods object with current periods
            
        Raises:
            DashaCalculationError: If donor not found or cannot calculate dasha
        """
        # Get donor
        donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise DashaCalculationError(f"Donor not found: {donor_id}")
        
        # Check if donor has complete birth details
        if not donor.can_calculate_dasha():
            raise DashaCalculationError(
                f"Donor {donor_id} does not have complete birth details. "
                f"Please provide date of birth, time of birth, and place of birth."
            )
        
        # Check if recalculation is needed
        needs_recalculation = force_recalculate or self.is_dasha_outdated(donor)
        
        if needs_recalculation:
            logger.info(f"Recalculating dasha for donor {donor_id}")
            return self.calculate_and_store_dasha(donor_id)
        
        # Return existing dasha from database
        from src.schemas.vedic_astrology import DashaPeriod
        
        mahadasha = DashaPeriod(
            planet=donor.current_mahadasha,
            start_date=donor.mahadasha_start_date,
            end_date=donor.mahadasha_end_date,
            is_current=True
        )
        
        antardasha = DashaPeriod(
            planet=donor.current_antardasha,
            start_date=donor.antardasha_start_date,
            end_date=donor.antardasha_end_date,
            is_current=True
        )
        
        dasha_periods = DashaPeriods(
            mahadasha=mahadasha,
            antardasha=antardasha,
            calculated_at=donor.dasha_last_calculated
        )
        
        logger.debug(f"Retrieved cached dasha for donor {donor_id}")
        return dasha_periods

    @trace_execution
    def calculate_dasha_for_family_member(self, family_member_id: str, donor_id: str) -> DashaPeriods:
        """
        Calculate and store dasha periods for a family member.
        
        This method reuses the existing dasha calculation logic for family members:
        1. Gets family member's birth details
        2. Verifies ownership (family member belongs to donor)
        3. Decrypts birth details
        4. Calls VedicAstrologyService to calculate dasha
        5. Stores Mahadasha and Antardasha in family_members table
        6. Updates dasha_last_calculated timestamp
        
        Requirements: 5.1, 5.2, 5.3, 5.4, 5.6
        
        Args:
            family_member_id: ID of the family member
            donor_id: ID of the donor (for ownership verification)
            
        Returns:
            DashaPeriods object with calculated periods
            
        Raises:
            DashaCalculationError: If family member not found, ownership check fails, or calculation fails
        """
        from src.models.family_member import FamilyMember
        
        # Get family member
        family_member = self.db.query(FamilyMember).filter(
            FamilyMember.id == family_member_id,
            FamilyMember.deleted_at.is_(None)
        ).first()
        
        if not family_member:
            raise DashaCalculationError(f"Family member not found: {family_member_id}")
        
        # Verify ownership
        if family_member.donor_id != donor_id:
            raise DashaCalculationError(
                f"Family member {family_member_id} does not belong to donor {donor_id}"
            )
        
        # Check if family member has complete birth details
        if not family_member.can_calculate_dasha():
            raise DashaCalculationError(
                f"Family member {family_member_id} does not have complete birth details for dasha calculation"
            )
        
        # Decrypt birth details (FamilyMember model properties handle decryption)
        date_of_birth = family_member.birth_date
        time_of_birth = family_member.birth_time
        latitude = family_member.birth_latitude
        longitude = family_member.birth_longitude
        
        # Calculate dasha periods using VedicAstrologyService
        try:
            dasha_periods = self.vedic_service.calculate_dasha_periods(
                date_of_birth=date_of_birth,
                time_of_birth=time_of_birth,
                latitude=latitude,
                longitude=longitude
            )
        except VedicAstrologyError as e:
            logger.error(f"Dasha calculation failed for family member {family_member_id}: {str(e)}")
            raise DashaCalculationError(f"Dasha calculation failed: {str(e)}")
        
        # Store Mahadasha and Antardasha in family_members table
        family_member.current_mahadasha = dasha_periods.mahadasha.planet
        log_db_operation('UPDATE', 'family_members', family_member.id, {'dasha_calculated': True})
        family_member.mahadasha_start_date = dasha_periods.mahadasha.start_date
        family_member.mahadasha_end_date = dasha_periods.mahadasha.end_date
        
        family_member.current_antardasha = dasha_periods.antardasha.planet
        family_member.antardasha_start_date = dasha_periods.antardasha.start_date
        family_member.antardasha_end_date = dasha_periods.antardasha.end_date
        
        # Update dasha_last_calculated timestamp
        family_member.dasha_last_calculated = datetime.utcnow()
        
        # Commit changes
        try:
            self.db.commit()
            self.db.refresh(family_member)
            logger.info(
                f"Stored dasha periods for family member {family_member_id}: "
                f"Mahadasha={family_member.current_mahadasha}, Antardasha={family_member.current_antardasha}"
            )
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to store dasha periods: {str(e)}")
            raise DashaCalculationError(f"Failed to store dasha periods: {str(e)}")
        
        return dasha_periods
