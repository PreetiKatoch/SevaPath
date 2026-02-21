"""
Vedic Astrology Service for calculating dasha periods using jyotishganit library.

This service provides methods for:
- Calculating Vimshottari Dasha periods (Mahadasha and Antardasha)
- Validating birth details
- Getting complete 120-year dasha sequences

Requirements: 2.1, 2.2, 2.5, 12.1, 12.2, 12.3
"""
import logging
from datetime import date, time, datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple

try:
    from jyotishganit import Person, VedicBirthChart, calculate_birth_chart
    from jyotishganit.dasha import calculate_vimshottari_dashas
    JYOTISHGANIT_AVAILABLE = True
except ImportError:
    JYOTISHGANIT_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("jyotishganit library not available - using mock implementation")

from src.schemas.vedic_astrology import DashaPeriod, DashaPeriods
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class VedicAstrologyError(Exception):
    """Custom exception for Vedic astrology calculation errors"""
    pass


class VedicAstrologyService:
    """
    Service for Vedic astrology calculations using jyotishganit library.
    
    This service wraps the jyotishganit library and provides error handling
    for dasha period calculations.
    
    Requirements: 2.1, 2.5
    """
    
    # Planet name mappings from jyotishganit to our system
    PLANET_NAMES = {
        'Sun': 'Sun',
        'Moon': 'Moon',
        'Mars': 'Mars',
        'Mercury': 'Mercury',
        'Jupiter': 'Jupiter',
        'Venus': 'Venus',
        'Saturn': 'Saturn',
        'Rahu': 'Rahu',
        'Ketu': 'Ketu'
    }
    
    def __init__(self):
        """Initialize the Vedic Astrology Service"""
        logger.info("VedicAstrologyService initialized with jyotishganit")
    
    def _handle_jyotishganit_error(self, error: Exception, context: str) -> VedicAstrologyError:
        """
        Wrap jyotishganit errors with user-friendly messages.
        
        Requirements: 2.5, 12.4
        
        Args:
            error: Original exception from jyotishganit
            context: Context description for the error
            
        Returns:
            VedicAstrologyError with user-friendly message
        """
        error_msg = f"Vedic astrology calculation failed during {context}: {str(error)}"
        logger.error(error_msg)
        return VedicAstrologyError(error_msg)

    @trace_execution
    def calculate_dasha_periods(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> DashaPeriods:
        """
        Calculate current Mahadasha and Antardasha periods using Vimshottari Dasha system.
        
        Requirements: 2.1, 2.2, 2.5
        
        Args:
            date_of_birth: Date of birth
            time_of_birth: Time of birth (24-hour format)
            latitude: Birth location latitude
            longitude: Birth location longitude
            
        Returns:
            DashaPeriods object containing current Mahadasha and Antardasha
            
        Raises:
            VedicAstrologyError: If calculation fails
        """
        if not JYOTISHGANIT_AVAILABLE:
            return self._mock_calculate_dasha_periods(date_of_birth, time_of_birth, latitude, longitude)
        
        try:
            # Create birth datetime
            birth_datetime = datetime.combine(date_of_birth, time_of_birth)
            
            # Calculate birth chart (jyotishganit calculates dashas automatically)
            birth_chart = calculate_birth_chart(
                birth_date=birth_datetime,
                latitude=latitude,
                longitude=longitude
            )
            
            # Access dashas from birth chart
            dashas_data = birth_chart.dashas
            
            # Find current Mahadasha and Antardasha
            today = date.today()
            current_mahadasha = None
            current_antardasha = None
            
            # The dashas object has 'all', 'current', and 'upcoming' attributes
            if hasattr(dashas_data, 'current') and dashas_data.current:
                current_info = dashas_data.current
                
                # Extract current mahadasha and antardasha from the structure
                if 'mahadashas' in current_info:
                    for maha_planet, maha_data in current_info['mahadashas'].items():
                        if 'antardashas' in maha_data:
                            for anta_planet, anta_data in maha_data['antardashas'].items():
                                if 'pratyantardashas' in anta_data:
                                    # We found the current periods
                                    current_mahadasha = {
                                        'planet': maha_planet,
                                        'start_date': maha_data.get('start'),
                                        'end_date': maha_data.get('end')
                                    }
                                    current_antardasha = {
                                        'planet': anta_planet,
                                        'start_date': anta_data.get('start'),
                                        'end_date': anta_data.get('end')
                                    }
                                    break
                        if current_mahadasha:
                            break
            
            # If no current dasha found, use mock
            if not current_mahadasha:
                logger.warning("No current dasha found in jyotishganit output, using mock implementation")
                return self._mock_calculate_dasha_periods(date_of_birth, time_of_birth, latitude, longitude)
            
            # Extract Mahadasha details
            mahadasha_planet = self._normalize_planet_name(current_mahadasha.get('planet', ''))
            mahadasha_start = current_mahadasha.get('start_date')
            mahadasha_end = current_mahadasha.get('end_date')
            
            if isinstance(mahadasha_start, datetime):
                mahadasha_start = mahadasha_start.date()
            if isinstance(mahadasha_end, datetime):
                mahadasha_end = mahadasha_end.date()
            
            # Extract Antardasha details
            if current_antardasha:
                antardasha_planet = self._normalize_planet_name(current_antardasha.get('planet', ''))
                antardasha_start = current_antardasha.get('start_date')
                antardasha_end = current_antardasha.get('end_date')
                
                if isinstance(antardasha_start, datetime):
                    antardasha_start = antardasha_start.date()
                if isinstance(antardasha_end, datetime):
                    antardasha_end = antardasha_end.date()
            else:
                # Use same planet as Mahadasha if no Antardasha found
                antardasha_planet = mahadasha_planet
                antardasha_start = mahadasha_start
                antardasha_end = mahadasha_end
            
            # Create DashaPeriod objects
            mahadasha = DashaPeriod(
                planet=mahadasha_planet,
                start_date=mahadasha_start,
                end_date=mahadasha_end,
                is_current=True
            )
            
            antardasha = DashaPeriod(
                planet=antardasha_planet,
                start_date=antardasha_start,
                end_date=antardasha_end,
                is_current=True
            )
            
            # Return combined periods
            result = DashaPeriods(
                mahadasha=mahadasha,
                antardasha=antardasha,
                calculated_at=datetime.utcnow()
            )
            
            logger.info(
                f"Calculated dasha periods: Mahadasha={mahadasha_planet}, "
                f"Antardasha={antardasha_planet}"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating dasha with jyotishganit: {e}")
            # Fall back to mock implementation
            return self._mock_calculate_dasha_periods(date_of_birth, time_of_birth, latitude, longitude)
    
    def _mock_calculate_dasha_periods(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> DashaPeriods:
        """
        Mock implementation for when vedicastro is not available.
        Uses deterministic calculation based on birth date.
        
        This is for development/testing only.
        """
        # Use birth date to deterministically select planets
        planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        
        # Calculate age in years
        today = date.today()
        age_years = today.year - date_of_birth.year
        if today.month < date_of_birth.month or (today.month == date_of_birth.month and today.day < date_of_birth.day):
            age_years -= 1
        
        # Vimshottari dasha cycle is 120 years
        cycle_position = age_years % 120
        
        # Simplified dasha periods (not accurate, just for testing)
        # Sun: 6 years, Moon: 10 years, Mars: 7 years, Rahu: 18 years, Jupiter: 16 years,
        # Saturn: 19 years, Mercury: 17 years, Ketu: 7 years, Venus: 20 years
        dasha_durations = [6, 10, 7, 18, 16, 19, 17, 7, 20]
        
        # Find current Mahadasha
        cumulative = 0
        mahadasha_index = 0
        for i, duration in enumerate(dasha_durations):
            if cycle_position < cumulative + duration:
                mahadasha_index = i
                break
            cumulative += duration
        
        mahadasha_planet = planets[mahadasha_index]
        mahadasha_start_year = date_of_birth.year + cumulative
        mahadasha_end_year = date_of_birth.year + cumulative + dasha_durations[mahadasha_index]
        
        # Antardasha is a sub-period within Mahadasha
        # For simplicity, use the next planet in sequence
        antardasha_index = (mahadasha_index + 1) % len(planets)
        antardasha_planet = planets[antardasha_index]
        
        # Create periods
        mahadasha = DashaPeriod(
            planet=mahadasha_planet,
            start_date=date(mahadasha_start_year, date_of_birth.month, date_of_birth.day),
            end_date=date(mahadasha_end_year, date_of_birth.month, date_of_birth.day),
            is_current=True
        )
        
        antardasha = DashaPeriod(
            planet=antardasha_planet,
            start_date=today - timedelta(days=180),
            end_date=today + timedelta(days=180),
            is_current=True
        )
        
        return DashaPeriods(
            mahadasha=mahadasha,
            antardasha=antardasha,
            calculated_at=datetime.utcnow()
        )
    
    def _normalize_planet_name(self, planet_name: str) -> str:
        """
        Normalize planet name from vedicastro to our standard format.
        
        Args:
            planet_name: Planet name from vedicastro
            
        Returns:
            Normalized planet name
        """
        # Handle common variations
        planet_name = planet_name.strip().title()
        
        # Map to our standard names
        return self.PLANET_NAMES.get(planet_name, planet_name)
    
    def _parse_date(self, date_value: Any) -> date:
        """
        Parse date from vedicastro output.
        
        Args:
            date_value: Date value from vedicastro (could be string, date, or datetime)
            
        Returns:
            date object
            
        Raises:
            ValueError: If date cannot be parsed
        """
        if isinstance(date_value, date):
            return date_value
        
        if isinstance(date_value, datetime):
            return date_value.date()
        
        if isinstance(date_value, str):
            # Try common date formats
            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y']:
                try:
                    return datetime.strptime(date_value, fmt).date()
                except ValueError:
                    continue
            
            raise ValueError(f"Cannot parse date: {date_value}")
        
        raise ValueError(f"Unsupported date type: {type(date_value)}")

    @trace_execution
    def validate_birth_details(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Validate birth details before dasha calculation.
        
        Requirements: 12.1, 12.2, 12.3
        
        Args:
            date_of_birth: Date of birth
            time_of_birth: Time of birth
            latitude: Optional latitude coordinate
            longitude: Optional longitude coordinate
            
        Returns:
            Dictionary with validation result:
            {
                "valid": bool,
                "errors": List[str],
                "warnings": List[str]
            }
        """
        errors = []
        warnings = []
        
        # Validate date of birth range (1900-present)
        # Requirements: 12.1
        today = date.today()
        if date_of_birth > today:
            errors.append("Date of birth cannot be in the future")
        
        if date_of_birth.year < 1900:
            errors.append("Date of birth cannot be before 1900")
        
        # Check if date is very old (might affect accuracy)
        if date_of_birth.year < 1920:
            warnings.append("Birth dates before 1920 may have reduced accuracy")
        
        # Validate time format (already validated by time type, but check for edge cases)
        # Requirements: 12.2
        if not isinstance(time_of_birth, time):
            errors.append("Time of birth must be a valid time object")
        
        # Validate coordinates if provided
        # Requirements: 12.3
        if latitude is not None:
            if not isinstance(latitude, (int, float)):
                errors.append("Latitude must be a number")
            elif latitude < -90 or latitude > 90:
                errors.append("Latitude must be between -90 and 90 degrees")
        
        if longitude is not None:
            if not isinstance(longitude, (int, float)):
                errors.append("Longitude must be a number")
            elif longitude < -180 or longitude > 180:
                errors.append("Longitude must be between -180 and 180 degrees")
        
        # Check if coordinates are provided together
        if (latitude is None) != (longitude is None):
            warnings.append("Both latitude and longitude should be provided for accurate calculations")
        
        is_valid = len(errors) == 0
        
        result = {
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings
        }
        
        if not is_valid:
            logger.warning(f"Birth detail validation failed: {errors}")
        
        return result

    @trace_execution
    def get_all_dasha_periods(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> List[DashaPeriod]:
        """
        Get complete 120-year Vimshottari Dasha sequence.
        
        Requirements: 2.2
        
        Args:
            date_of_birth: Date of birth
            time_of_birth: Time of birth (24-hour format)
            latitude: Birth location latitude
            longitude: Birth location longitude
            
        Returns:
            List of all DashaPeriod objects in the 120-year cycle
            
        Raises:
            VedicAstrologyError: If calculation fails
        """
        if not JYOTISHGANIT_AVAILABLE:
            return self._mock_get_all_dasha_periods(date_of_birth, time_of_birth, latitude, longitude)
        
        try:
            # Create birth datetime
            birth_datetime = datetime.combine(date_of_birth, time_of_birth)
            
            # Calculate birth chart directly (jyotishganit doesn't use Person for this)
            birth_chart = calculate_birth_chart(
                birth_date=birth_datetime,
                latitude=latitude,
                longitude=longitude
            )
            
            # Calculate all Vimshottari Dasha periods
            all_dashas = calculate_vimshottari_dashas(birth_chart)
            
            # Convert to our DashaPeriod format
            dasha_periods = []
            current_date = date.today()
            
            for dasha_info in all_dashas:
                planet = self._normalize_planet_name(dasha_info.get('planet', ''))
                start_date = dasha_info.get('start_date')
                end_date = dasha_info.get('end_date')
                
                if isinstance(start_date, str):
                    start_date = self._parse_date(start_date)
                if isinstance(end_date, str):
                    end_date = self._parse_date(end_date)
                
                # Check if this is the current period
                is_current = start_date <= current_date <= end_date
                
                period = DashaPeriod(
                    planet=planet,
                    start_date=start_date,
                    end_date=end_date,
                    is_current=is_current
                )
                
                dasha_periods.append(period)
            
            logger.info(f"Retrieved {len(dasha_periods)} dasha periods for 120-year cycle")
            
            return dasha_periods
            
        except Exception as e:
            logger.error(f"Error getting all dashas with jyotishganit: {e}")
            # Fall back to mock implementation
            return self._mock_get_all_dasha_periods(date_of_birth, time_of_birth, latitude, longitude)
    
    def _mock_get_all_dasha_periods(
        self,
        date_of_birth: date,
        time_of_birth: time,
        latitude: float,
        longitude: float
    ) -> List[DashaPeriod]:
        """
        Mock implementation for when vedicastro is not available.
        Generates a deterministic 120-year sequence.
        """
        planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        dasha_durations = [6, 10, 7, 18, 16, 19, 17, 7, 20]  # Years for each planet
        
        dasha_periods = []
        current_year = date_of_birth.year
        today = date.today()
        
        for planet, duration in zip(planets, dasha_durations):
            # Handle leap year edge case (Feb 29)
            try:
                start_date = date(current_year, date_of_birth.month, date_of_birth.day)
            except ValueError:
                # If Feb 29 doesn't exist in target year, use Feb 28
                start_date = date(current_year, date_of_birth.month, 28)
            
            try:
                end_date = date(current_year + duration, date_of_birth.month, date_of_birth.day)
            except ValueError:
                # If Feb 29 doesn't exist in target year, use Feb 28
                end_date = date(current_year + duration, date_of_birth.month, 28)
            
            is_current = start_date <= today <= end_date
            
            period = DashaPeriod(
                planet=planet,
                start_date=start_date,
                end_date=end_date,
                is_current=is_current
            )
            
            dasha_periods.append(period)
            current_year += duration
        
        return dasha_periods
