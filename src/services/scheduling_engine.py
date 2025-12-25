"""Scheduling engine for calculating next donation dates"""
import logging
from datetime import date, timedelta
from typing import Optional, List
from calendar import monthrange

from src.models.donation import (
    RecurringDonation, SchedulingType, RecurringFrequency
)

logger = logging.getLogger(__name__)


class SchedulingEngine:
    """Service for calculating next payment dates based on scheduling patterns"""
    
    @staticmethod
    def calculate_next_date(
        recurring_donation: RecurringDonation,
        from_date: Optional[date] = None
    ) -> date:
        """
        Calculate next payment date based on scheduling pattern
        
        Requirements: 1.3, 2.3, 3.3
        
        Args:
            recurring_donation: RecurringDonation instance with scheduling configuration
            from_date: Optional date to calculate from (defaults to today)
            
        Returns:
            Next payment date
        """
        if from_date is None:
            from_date = date.today()
        
        scheduling_type = recurring_donation.scheduling_type
        
        if scheduling_type == SchedulingType.SIMPLE:
            return SchedulingEngine._calculate_simple_frequency(
                recurring_donation.frequency,
                from_date
            )
        elif scheduling_type == SchedulingType.DAY_OF_MONTH:
            return SchedulingEngine._calculate_day_of_month(
                recurring_donation.scheduling_config,
                recurring_donation.frequency,
                from_date
            )
        elif scheduling_type == SchedulingType.DAY_OF_WEEK:
            return SchedulingEngine._calculate_day_of_week(
                recurring_donation.scheduling_config,
                from_date
            )
        elif scheduling_type == SchedulingType.SPECIFIC_DATES:
            return SchedulingEngine._calculate_specific_dates(
                recurring_donation.scheduling_config,
                from_date
            )
        else:
            logger.error(f"Unknown scheduling type: {scheduling_type}")
            # Fallback to simple frequency
            return SchedulingEngine._calculate_simple_frequency(
                recurring_donation.frequency,
                from_date
            )
    
    @staticmethod
    def _calculate_simple_frequency(
        frequency: RecurringFrequency,
        from_date: date
    ) -> date:
        """
        Calculate next date using simple frequency-based scheduling
        
        Args:
            frequency: Recurring frequency (monthly, quarterly, yearly)
            from_date: Date to calculate from
            
        Returns:
            Next payment date
        """
        if frequency == RecurringFrequency.MONTHLY:
            # Add one month
            if from_date.month == 12:
                next_date = date(from_date.year + 1, 1, from_date.day)
            else:
                next_month = from_date.month + 1
                next_year = from_date.year
                # Handle month-end dates
                max_day = monthrange(next_year, next_month)[1]
                next_day = min(from_date.day, max_day)
                next_date = date(next_year, next_month, next_day)
            return next_date
        
        elif frequency == RecurringFrequency.QUARTERLY:
            # Add three months
            new_month = from_date.month + 3
            new_year = from_date.year
            
            while new_month > 12:
                new_month -= 12
                new_year += 1
            
            # Handle month-end dates
            max_day = monthrange(new_year, new_month)[1]
            next_day = min(from_date.day, max_day)
            return date(new_year, new_month, next_day)
        
        elif frequency == RecurringFrequency.YEARLY:
            # Add one year
            next_year = from_date.year + 1
            # Handle Feb 29 in non-leap years
            if from_date.month == 2 and from_date.day == 29:
                max_day = monthrange(next_year, 2)[1]
                next_day = min(29, max_day)
                return date(next_year, 2, next_day)
            return date(next_year, from_date.month, from_date.day)
        
        else:
            logger.error(f"Unknown frequency: {frequency}")
            # Default to monthly
            return from_date + timedelta(days=30)
    
    @staticmethod
    def _calculate_day_of_month(
        scheduling_config: dict,
        frequency: RecurringFrequency,
        from_date: date
    ) -> date:
        """
        Calculate next date for day-of-month scheduling pattern
        
        Requirements: 1.3
        
        Args:
            scheduling_config: Configuration with days_of_month list
            frequency: Recurring frequency
            from_date: Date to calculate from
            
        Returns:
            Next payment date
        """
        days_of_month = scheduling_config.get("days_of_month", [])
        
        if not days_of_month:
            # Fallback to simple frequency
            return SchedulingEngine._calculate_simple_frequency(frequency, from_date)
        
        # For single day, find next occurrence
        if len(days_of_month) == 1:
            target_day = days_of_month[0]
            return SchedulingEngine._find_next_day_of_month(
                target_day, frequency, from_date
            )
        
        # For multiple days, find the earliest next occurrence
        # This is handled by calculate_all_next_dates, but for single next date
        # we return the first upcoming date
        next_dates = SchedulingEngine.calculate_all_next_dates(
            scheduling_config,
            SchedulingType.DAY_OF_MONTH,
            frequency,
            from_date,
            from_date + timedelta(days=400)  # Look ahead ~13 months
        )
        
        if next_dates:
            return next_dates[0]
        
        # Fallback
        return SchedulingEngine._calculate_simple_frequency(frequency, from_date)
    
    @staticmethod
    def _find_next_day_of_month(
        target_day: int,
        frequency: RecurringFrequency,
        from_date: date
    ) -> date:
        """
        Find next occurrence of a specific day of month
        
        Requirements: 1.3, 1.4
        
        Args:
            target_day: Target day of month (1-31)
            frequency: Recurring frequency
            from_date: Date to calculate from
            
        Returns:
            Next occurrence of the target day
        """
        # Start with current month
        current_year = from_date.year
        current_month = from_date.month
        
        # Check if target day is still upcoming in current month
        max_day = monthrange(current_year, current_month)[1]
        actual_day = min(target_day, max_day)
        
        if actual_day > from_date.day:
            # Target day is later this month
            return date(current_year, current_month, actual_day)
        
        # Move to next period based on frequency
        if frequency == RecurringFrequency.MONTHLY:
            # Next month
            if current_month == 12:
                next_year = current_year + 1
                next_month = 1
            else:
                next_year = current_year
                next_month = current_month + 1
        
        elif frequency == RecurringFrequency.QUARTERLY:
            # Three months ahead
            next_month = current_month + 3
            next_year = current_year
            while next_month > 12:
                next_month -= 12
                next_year += 1
        
        elif frequency == RecurringFrequency.YEARLY:
            # Next year, same month
            next_year = current_year + 1
            next_month = current_month
        
        else:
            # Default to next month
            if current_month == 12:
                next_year = current_year + 1
                next_month = 1
            else:
                next_year = current_year
                next_month = current_month + 1
        
        # Handle invalid dates (e.g., Feb 31 -> Feb 28/29)
        max_day = monthrange(next_year, next_month)[1]
        actual_day = min(target_day, max_day)
        
        return date(next_year, next_month, actual_day)
    
    @staticmethod
    def _calculate_day_of_week(
        scheduling_config: dict,
        from_date: date
    ) -> date:
        """
        Calculate next date for day-of-week scheduling pattern
        
        Requirements: 2.3
        
        Args:
            scheduling_config: Configuration with days_of_week list
            from_date: Date to calculate from
            
        Returns:
            Next payment date
        """
        days_of_week = scheduling_config.get("days_of_week", [])
        
        if not days_of_week:
            # Fallback to weekly (7 days)
            return from_date + timedelta(days=7)
        
        # For single day, find next occurrence
        if len(days_of_week) == 1:
            target_weekday = days_of_week[0]  # 1=Monday, 7=Sunday
            return SchedulingEngine._find_next_weekday(target_weekday, from_date)
        
        # For multiple days, find the earliest next occurrence
        next_dates = []
        for target_weekday in days_of_week:
            next_date = SchedulingEngine._find_next_weekday(target_weekday, from_date)
            next_dates.append(next_date)
        
        # Return the earliest date
        return min(next_dates)
    
    @staticmethod
    def _find_next_weekday(target_weekday: int, from_date: date) -> date:
        """
        Find next occurrence of a specific weekday
        
        Requirements: 2.3
        
        Args:
            target_weekday: Target weekday (1=Monday, 7=Sunday)
            from_date: Date to calculate from
            
        Returns:
            Next occurrence of the target weekday
        """
        # Convert to Python's weekday (0=Monday, 6=Sunday)
        target_py_weekday = (target_weekday - 1) % 7
        current_weekday = from_date.weekday()
        
        # Calculate days until target weekday
        days_ahead = (target_py_weekday - current_weekday) % 7
        
        # If days_ahead is 0, it means today is the target day
        # Move to next week
        if days_ahead == 0:
            days_ahead = 7
        
        return from_date + timedelta(days=days_ahead)
    
    @staticmethod
    def _calculate_specific_dates(
        scheduling_config: dict,
        from_date: date
    ) -> date:
        """
        Calculate next date for specific dates scheduling pattern
        
        Requirements: 3.3, 10.2, 10.3
        
        Args:
            scheduling_config: Configuration with specific_dates or hindu_dates list
            from_date: Date to calculate from
            
        Returns:
            Next payment date
        """
        # Check for Hindu calendar dates first
        hindu_dates = scheduling_config.get("hindu_dates", [])
        if hindu_dates:
            return SchedulingEngine._calculate_hindu_specific_dates(
                hindu_dates, from_date
            )
        
        # Otherwise use Gregorian specific dates
        specific_dates = scheduling_config.get("specific_dates", [])
        
        if not specific_dates:
            # Fallback to yearly
            return from_date + timedelta(days=365)
        
        # For single date, find next occurrence
        if len(specific_dates) == 1:
            date_config = specific_dates[0]
            target_month = date_config.get("month")
            target_day = date_config.get("day")
            return SchedulingEngine._find_next_specific_date(
                target_month, target_day, from_date
            )
        
        # For multiple dates, find the earliest next occurrence
        next_dates = []
        for date_config in specific_dates:
            target_month = date_config.get("month")
            target_day = date_config.get("day")
            next_date = SchedulingEngine._find_next_specific_date(
                target_month, target_day, from_date
            )
            next_dates.append(next_date)
        
        # Return the earliest date
        return min(next_dates)
    
    @staticmethod
    def _find_next_specific_date(
        target_month: int,
        target_day: int,
        from_date: date
    ) -> date:
        """
        Find next occurrence of a specific date (month and day)
        
        Requirements: 3.3, 3.2
        
        Args:
            target_month: Target month (1-12)
            target_day: Target day (1-31)
            from_date: Date to calculate from
            
        Returns:
            Next occurrence of the target date
        """
        current_year = from_date.year
        
        # Handle invalid dates (e.g., Feb 31 -> Feb 28/29)
        max_day = monthrange(current_year, target_month)[1]
        actual_day = min(target_day, max_day)
        
        # Try current year first
        target_date = date(current_year, target_month, actual_day)
        
        if target_date > from_date:
            return target_date
        
        # Move to next year
        next_year = current_year + 1
        max_day = monthrange(next_year, target_month)[1]
        actual_day = min(target_day, max_day)
        
        return date(next_year, target_month, actual_day)
    
    @staticmethod
    def _calculate_hindu_specific_dates(
        hindu_dates: list,
        from_date: date
    ) -> date:
        """
        Calculate next date for Hindu calendar specific dates
        
        Requirements: 10.2, 10.3
        
        Args:
            hindu_dates: List of Hindu calendar dates with month and day
            from_date: Date to calculate from
            
        Returns:
            Next payment date in Gregorian calendar
        """
        from src.services.calendar_converter import CalendarConverter
        
        if not hindu_dates:
            # Fallback to yearly
            return from_date + timedelta(days=365)
        
        # For single date, find next occurrence
        if len(hindu_dates) == 1:
            date_config = hindu_dates[0]
            target_month = date_config.get("month")
            target_day = date_config.get("day")
            return SchedulingEngine._find_next_hindu_specific_date(
                target_month, target_day, from_date
            )
        
        # For multiple dates, find the earliest next occurrence
        next_dates = []
        for date_config in hindu_dates:
            target_month = date_config.get("month")
            target_day = date_config.get("day")
            try:
                next_date = SchedulingEngine._find_next_hindu_specific_date(
                    target_month, target_day, from_date
                )
                next_dates.append(next_date)
            except Exception as e:
                logger.warning(f"Failed to calculate Hindu date: {e}")
                continue
        
        if next_dates:
            return min(next_dates)
        
        # Fallback
        return from_date + timedelta(days=365)
    
    @staticmethod
    def _find_next_hindu_specific_date(
        target_month: int,
        target_day: int,
        from_date: date
    ) -> date:
        """
        Find next occurrence of a specific Hindu calendar date
        
        Requirements: 10.2, 10.3
        
        Args:
            target_month: Target Hindu month (1-12)
            target_day: Target Hindu day (tithi)
            from_date: Date to calculate from
            
        Returns:
            Next occurrence of the target Hindu date in Gregorian calendar
        """
        from src.services.calendar_converter import CalendarConverter
        
        # Convert from_date to Hindu calendar to get current Hindu year
        try:
            current_hindu = CalendarConverter.gregorian_to_hindu(from_date)
            current_hindu_year = current_hindu["year"]
        except Exception as e:
            logger.error(f"Failed to convert current date to Hindu calendar: {e}")
            # Fallback: approximate Hindu year (Saka era is ~78 years behind Gregorian)
            current_hindu_year = from_date.year - 78
        
        # Try current Hindu year first
        try:
            target_gregorian = CalendarConverter.hindu_to_gregorian(
                current_hindu_year, target_month, target_day
            )
            
            if target_gregorian > from_date:
                return target_gregorian
        except Exception as e:
            logger.warning(f"Failed to convert Hindu date in current year: {e}")
        
        # Try next Hindu year
        try:
            next_hindu_year = current_hindu_year + 1
            target_gregorian = CalendarConverter.hindu_to_gregorian(
                next_hindu_year, target_month, target_day
            )
            return target_gregorian
        except Exception as e:
            logger.error(f"Failed to convert Hindu date in next year: {e}")
            # Fallback to one year from now
            return from_date + timedelta(days=365)
    
    @staticmethod
    def calculate_all_next_dates(
        scheduling_config: dict,
        scheduling_type: SchedulingType,
        frequency: RecurringFrequency,
        from_date: date,
        until_date: date
    ) -> List[date]:
        """
        Calculate all payment dates in a period (for multiple dates pattern)
        
        Requirements: 8.2, 8.3, 9.2, 9.3
        
        Args:
            scheduling_config: Scheduling configuration
            scheduling_type: Type of scheduling pattern
            frequency: Recurring frequency
            from_date: Start date
            until_date: End date
            
        Returns:
            List of payment dates in chronological order
        """
        dates = []
        
        if scheduling_type == SchedulingType.DAY_OF_MONTH:
            days_of_month = scheduling_config.get("days_of_month", [])
            
            # Generate dates for each day of month in the period
            current_date = from_date
            
            while current_date <= until_date:
                for target_day in days_of_month:
                    # Get max day for current month
                    max_day = monthrange(current_date.year, current_date.month)[1]
                    actual_day = min(target_day, max_day)
                    
                    candidate_date = date(current_date.year, current_date.month, actual_day)
                    
                    # Only include if it's after from_date and before until_date
                    if from_date < candidate_date <= until_date:
                        dates.append(candidate_date)
                
                # Move to next period based on frequency
                if frequency == RecurringFrequency.MONTHLY:
                    # Next month
                    if current_date.month == 12:
                        current_date = date(current_date.year + 1, 1, 1)
                    else:
                        current_date = date(current_date.year, current_date.month + 1, 1)
                
                elif frequency == RecurringFrequency.QUARTERLY:
                    # Three months ahead
                    new_month = current_date.month + 3
                    new_year = current_date.year
                    while new_month > 12:
                        new_month -= 12
                        new_year += 1
                    current_date = date(new_year, new_month, 1)
                
                elif frequency == RecurringFrequency.YEARLY:
                    # Next year
                    current_date = date(current_date.year + 1, current_date.month, 1)
                
                else:
                    # Safety break
                    break
        
        elif scheduling_type == SchedulingType.SPECIFIC_DATES:
            # Check for Hindu calendar dates
            hindu_dates = scheduling_config.get("hindu_dates", [])
            if hindu_dates:
                # Generate dates for each Hindu specific date in the period
                from src.services.calendar_converter import CalendarConverter
                
                # Get Hindu year range
                try:
                    start_hindu = CalendarConverter.gregorian_to_hindu(from_date)
                    end_hindu = CalendarConverter.gregorian_to_hindu(until_date)
                    start_hindu_year = start_hindu["year"]
                    end_hindu_year = end_hindu["year"] + 1  # Check one year beyond
                except Exception as e:
                    logger.warning(f"Failed to convert dates to Hindu calendar: {e}")
                    # Fallback: approximate Hindu years
                    start_hindu_year = from_date.year - 78
                    end_hindu_year = until_date.year - 78 + 1
                
                for hindu_year in range(start_hindu_year, end_hindu_year + 1):
                    for date_config in hindu_dates:
                        target_month = date_config.get("month")
                        target_day = date_config.get("day")
                        
                        try:
                            candidate_date = CalendarConverter.hindu_to_gregorian(
                                hindu_year, target_month, target_day
                            )
                            
                            # Only include if it's in the range
                            if from_date < candidate_date <= until_date:
                                dates.append(candidate_date)
                        except Exception as e:
                            logger.warning(f"Failed to convert Hindu date: {e}")
                            continue
            else:
                # Use Gregorian specific dates
                specific_dates = scheduling_config.get("specific_dates", [])
                
                # Generate dates for each specific date in the period
                current_year = from_date.year
                end_year = until_date.year + 1  # Check one year beyond
                
                for year in range(current_year, end_year + 1):
                    for date_config in specific_dates:
                        target_month = date_config.get("month")
                        target_day = date_config.get("day")
                        
                        # Handle invalid dates (e.g., Feb 31 -> Feb 28/29)
                        max_day = monthrange(year, target_month)[1]
                        actual_day = min(target_day, max_day)
                        
                        candidate_date = date(year, target_month, actual_day)
                        
                        # Only include if it's in the range
                        if from_date < candidate_date <= until_date:
                            dates.append(candidate_date)
        
        # Sort dates chronologically
        dates.sort()
        
        return dates
    
    @staticmethod
    def handle_invalid_date(year: int, month: int, day: int) -> date:
        """
        Handle edge cases like Feb 31 -> Feb 28/29
        
        Requirements: 1.2, 1.4, 3.2, 6.4
        
        Args:
            year: Year
            month: Month (1-12)
            day: Day (1-31)
            
        Returns:
            Valid date, adjusted if necessary
        """
        # Get maximum day for the month
        max_day = monthrange(year, month)[1]
        
        # Use the minimum of requested day and max day
        actual_day = min(day, max_day)
        
        return date(year, month, actual_day)


# Singleton instance
scheduling_engine = SchedulingEngine()
