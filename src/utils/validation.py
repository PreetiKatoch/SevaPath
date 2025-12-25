"""
Validation utilities for donation scheduling

Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 11.6
"""
import calendar
from datetime import date
from typing import Dict, List, Optional, Tuple
from src.services.calendar_converter import CalendarConverter


class ValidationError(Exception):
    """Custom validation error with user-friendly messages"""
    
    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class SchedulingValidator:
    """Validator for donation scheduling patterns"""
    
    @staticmethod
    def validate_day_of_month(day: int) -> Tuple[bool, Optional[str]]:
        """
        Validate a day of month value
        
        Requirements: 11.1
        
        Args:
            day: Day of month (should be 1-31)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(day, int):
            return False, "Day of month must be an integer"
        
        if day < 1 or day > 31:
            return False, "Day of month must be between 1 and 31"
        
        return True, None
    
    @staticmethod
    def validate_days_of_month(days: List[int]) -> Tuple[bool, Optional[str]]:
        """
        Validate a list of days of month
        
        Requirements: 11.1
        
        Args:
            days: List of days of month
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(days, list):
            return False, "Days of month must be a list"
        
        if not days:
            return False, "At least one day of month must be specified"
        
        for idx, day in enumerate(days):
            is_valid, error = SchedulingValidator.validate_day_of_month(day)
            if not is_valid:
                return False, f"Day {idx + 1}: {error}"
        
        return True, None
    
    @staticmethod
    def validate_day_of_week(day: int) -> Tuple[bool, Optional[str]]:
        """
        Validate a day of week value
        
        Requirements: 11.2
        
        Args:
            day: Day of week (should be 1-7, where 1=Monday, 7=Sunday)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(day, int):
            return False, "Day of week must be an integer"
        
        if day < 1 or day > 7:
            return False, "Day of week must be between 1 and 7 (1=Monday, 7=Sunday)"
        
        return True, None
    
    @staticmethod
    def validate_days_of_week(days: List[int]) -> Tuple[bool, Optional[str]]:
        """
        Validate a list of days of week
        
        Requirements: 11.2
        
        Args:
            days: List of days of week
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(days, list):
            return False, "Days of week must be a list"
        
        if not days:
            return False, "At least one day of week must be specified"
        
        for idx, day in enumerate(days):
            is_valid, error = SchedulingValidator.validate_day_of_week(day)
            if not is_valid:
                return False, f"Day {idx + 1}: {error}"
        
        return True, None
    
    @staticmethod
    def validate_specific_date(month: int, day: int) -> Tuple[bool, Optional[str]]:
        """
        Validate a specific date (month and day combination)
        
        Requirements: 11.3
        
        Args:
            month: Month (1-12)
            day: Day of month (1-31)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(month, int):
            return False, "Month must be an integer"
        
        if not isinstance(day, int):
            return False, "Day must be an integer"
        
        if month < 1 or month > 12:
            return False, "Month must be between 1 and 12"
        
        if day < 1 or day > 31:
            return False, "Day must be between 1 and 31"
        
        # Validate month/day combination
        # Allow Feb 29 (valid in leap years)
        # Reject impossible dates like Feb 30, Apr 31, etc.
        if month in [4, 6, 9, 11] and day > 30:
            month_name = calendar.month_name[month]
            return False, f"{month_name} only has 30 days"
        
        if month == 2 and day > 29:
            return False, "February only has 29 days (in leap years)"
        
        return True, None
    
    @staticmethod
    def validate_specific_dates(dates: List[Dict[str, int]]) -> Tuple[bool, Optional[str]]:
        """
        Validate a list of specific dates
        
        Requirements: 11.3
        
        Args:
            dates: List of date dictionaries with 'month' and 'day' keys
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(dates, list):
            return False, "Specific dates must be a list"
        
        if not dates:
            return False, "At least one specific date must be provided"
        
        for idx, date_obj in enumerate(dates):
            if not isinstance(date_obj, dict):
                return False, f"Date {idx + 1} must be a dictionary with 'month' and 'day' keys"
            
            if 'month' not in date_obj or 'day' not in date_obj:
                return False, f"Date {idx + 1} must contain 'month' and 'day' fields"
            
            month = date_obj['month']
            day = date_obj['day']
            
            is_valid, error = SchedulingValidator.validate_specific_date(month, day)
            if not is_valid:
                return False, f"Date {idx + 1}: {error}"
        
        return True, None
    
    @staticmethod
    def validate_future_date(scheduled_date: date) -> Tuple[bool, Optional[str]]:
        """
        Validate that a date is in the future
        
        Requirements: 11.4
        
        Args:
            scheduled_date: Date to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(scheduled_date, date):
            return False, "Scheduled date must be a date object"
        
        today = date.today()
        
        if scheduled_date <= today:
            return False, f"Scheduled date must be in the future (after {today.isoformat()})"
        
        return True, None
    
    @staticmethod
    def validate_hindu_date(year: int, month: int, day: int) -> Tuple[bool, Optional[str]]:
        """
        Validate a Hindu calendar date
        
        Requirements: 11.5
        
        Args:
            year: Hindu calendar year
            month: Hindu calendar month (1-12)
            day: Hindu calendar day
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(year, int):
            return False, "Hindu year must be an integer"
        
        if not isinstance(month, int):
            return False, "Hindu month must be an integer"
        
        if not isinstance(day, int):
            return False, "Hindu day must be an integer"
        
        if month < 1 or month > 12:
            return False, "Hindu month must be between 1 and 12"
        
        if day < 1 or day > 31:
            return False, "Hindu day must be between 1 and 31"
        
        # Validate the Hindu date is convertible to Gregorian
        try:
            CalendarConverter.hindu_to_gregorian(year, month, day)
            return True, None
        except ValueError as e:
            return False, f"Invalid Hindu calendar date: {str(e)}"
    
    @staticmethod
    def validate_hindu_dates(dates: List[Dict[str, int]]) -> Tuple[bool, Optional[str]]:
        """
        Validate a list of Hindu calendar dates
        
        Requirements: 11.5
        
        Args:
            dates: List of Hindu date dictionaries with 'year', 'month', and 'day' keys
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(dates, list):
            return False, "Hindu dates must be a list"
        
        if not dates:
            return False, "At least one Hindu date must be provided"
        
        for idx, date_obj in enumerate(dates):
            if not isinstance(date_obj, dict):
                return False, f"Hindu date {idx + 1} must be a dictionary"
            
            if 'year' not in date_obj or 'month' not in date_obj or 'day' not in date_obj:
                return False, f"Hindu date {idx + 1} must contain 'year', 'month', and 'day' fields"
            
            year = date_obj['year']
            month = date_obj['month']
            day = date_obj['day']
            
            is_valid, error = SchedulingValidator.validate_hindu_date(year, month, day)
            if not is_valid:
                return False, f"Hindu date {idx + 1}: {error}"
        
        return True, None


# Singleton instance
scheduling_validator = SchedulingValidator()
