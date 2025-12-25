"""
Calendar conversion service for Hindu-Gregorian calendar conversions.
Uses the Indian Civil (Saka) calendar which is the official civil calendar of India
and closely aligned with traditional Hindu calendar systems.
"""
from datetime import date
from typing import Dict, List, Optional, Tuple
from convertdate import indian_civil
import calendar


class CalendarConverter:
    """Service for converting between Gregorian and Hindu calendar systems."""
    
    # Hindu calendar months in order
    HINDU_MONTHS = [
        "Chaitra",
        "Vaishakha", 
        "Jyeshtha",
        "Ashadha",
        "Shravana",
        "Bhadrapada",
        "Ashwin",
        "Kartik",
        "Margashirsha",
        "Pausha",
        "Magha",
        "Phalguna"
    ]
    
    @staticmethod
    def get_hindu_months() -> List[str]:
        """
        Return list of Hindu calendar months.
        
        Returns:
            List of Hindu month names in order
        """
        return CalendarConverter.HINDU_MONTHS.copy()
    
    @staticmethod
    def hindu_to_gregorian(
        year: int,
        month: int,
        day: int
    ) -> date:
        """
        Convert Hindu (Indian Civil/Saka) calendar date to Gregorian calendar date.
        
        Requirements: 10.2, 10.3
        
        Args:
            year: Hindu calendar year (Saka era)
            month: Hindu calendar month (1-12)
            day: Hindu calendar day
            
        Returns:
            Gregorian date object
            
        Raises:
            ValueError: If the Hindu date is invalid with user-friendly message
        """
        # Validate inputs
        if not isinstance(year, int) or not isinstance(month, int) or not isinstance(day, int):
            raise ValueError("Hindu calendar year, month, and day must be integers")
        
        if month < 1 or month > 12:
            raise ValueError(f"Hindu calendar month must be between 1 and 12, got {month}")
        
        if day < 1 or day > 31:
            raise ValueError(f"Hindu calendar day must be between 1 and 31, got {day}")
        
        try:
            # convertdate.indian_civil uses 1-based month indexing
            gregorian_tuple = indian_civil.to_gregorian(year, month, day)
            return date(gregorian_tuple[0], gregorian_tuple[1], gregorian_tuple[2])
        except (ValueError, OverflowError) as e:
            month_name = CalendarConverter.HINDU_MONTHS[month - 1] if 1 <= month <= 12 else f"month {month}"
            raise ValueError(
                f"Invalid Hindu calendar date: {month_name} {day}, {year}. "
                f"This date does not exist in the Hindu calendar."
            ) from e
    
    @staticmethod
    def gregorian_to_hindu(gregorian_date: date) -> Dict[str, int]:
        """
        Convert Gregorian date to Hindu (Indian Civil/Saka) calendar date.
        
        Requirements: 10.3
        
        Args:
            gregorian_date: Gregorian date object
            
        Returns:
            Dictionary with keys: year, month, day, month_name
            
        Raises:
            ValueError: If conversion fails with user-friendly message
        """
        if not isinstance(gregorian_date, date):
            raise ValueError("Input must be a date object")
        
        try:
            hindu_tuple = indian_civil.from_gregorian(
                gregorian_date.year,
                gregorian_date.month,
                gregorian_date.day
            )
            
            year, month, day = hindu_tuple
            
            # Get month name (month is 1-indexed)
            month_name = CalendarConverter.HINDU_MONTHS[month - 1] if 1 <= month <= 12 else "Unknown"
            
            return {
                "year": year,
                "month": month,
                "day": day,
                "month_name": month_name
            }
        except (ValueError, OverflowError, IndexError) as e:
            raise ValueError(
                f"Cannot convert Gregorian date {gregorian_date.isoformat()} to Hindu calendar. "
                f"This date may be outside the supported range."
            ) from e
    
    @staticmethod
    def hindu_month_name_to_number(month_name: str) -> int:
        """
        Convert Hindu month name to month number (1-12).
        
        Args:
            month_name: Name of Hindu month
            
        Returns:
            Month number (1-12)
            
        Raises:
            ValueError: If month name is not recognized
        """
        try:
            return CalendarConverter.HINDU_MONTHS.index(month_name) + 1
        except ValueError:
            raise ValueError(f"Invalid Hindu month name: {month_name}")
    
    @staticmethod
    def validate_hindu_date(year: int, month: int, day: int) -> bool:
        """
        Validate if a Hindu calendar date is valid.
        
        Args:
            year: Hindu calendar year
            month: Hindu calendar month (1-12)
            day: Hindu calendar day (tithi)
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Attempt conversion to Gregorian
            CalendarConverter.hindu_to_gregorian(year, month, day)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def get_closest_valid_gregorian_date(
        year: int,
        month: int,
        day: int
    ) -> date:
        """
        Get the closest valid Gregorian date for potentially invalid date components.
        Handles edge cases like Feb 31 -> Feb 28/29.
        
        Args:
            year: Year
            month: Month (1-12)
            day: Day of month
            
        Returns:
            Valid Gregorian date object
        """
        # Clamp month to valid range
        month = max(1, min(12, month))
        
        # Get the last valid day of the month
        last_day = calendar.monthrange(year, month)[1]
        
        # Clamp day to valid range for this month
        day = max(1, min(last_day, day))
        
        return date(year, month, day)
