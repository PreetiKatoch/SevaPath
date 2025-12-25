"""
User-friendly error messages for donation scheduling

Requirements: 11.6
"""
from typing import Dict, Any, Optional
from fastapi import HTTPException, status


class ErrorMessages:
    """Centralized error messages for user-friendly feedback"""
    
    # Validation errors
    INVALID_DAY_OF_MONTH = "Please enter a day between 1 and 31"
    INVALID_DAY_OF_WEEK = "Please select a valid day of the week (Monday through Sunday)"
    INVALID_MONTH = "Please enter a month between 1 (January) and 12 (December)"
    INVALID_DATE_COMBINATION = "The date {month}/{day} is not valid. {reason}"
    FUTURE_DATE_REQUIRED = "Please select a date in the future"
    PAST_DATE_NOT_ALLOWED = "Cannot schedule donations for past dates"
    
    # Scheduling configuration errors
    MISSING_DAYS_OF_MONTH = "Please select at least one day of the month for your recurring donation"
    MISSING_DAYS_OF_WEEK = "Please select at least one day of the week for your recurring donation"
    MISSING_SPECIFIC_DATES = "Please select at least one specific date for your recurring donation"
    INVALID_SCHEDULING_CONFIG = "The scheduling configuration is invalid. Please check your selections"
    
    # Hindu calendar errors
    INVALID_HINDU_DATE = "The Hindu calendar date is not valid: {reason}"
    HINDU_DATE_CONVERSION_FAILED = "Unable to convert Hindu calendar date to Gregorian calendar"
    INVALID_HINDU_MONTH = "Please select a valid Hindu calendar month"
    
    # Calendar conversion errors
    CALENDAR_CONVERSION_ERROR = "Unable to convert between calendar systems. Please try a different date"
    
    # Payment processing errors
    PAYMENT_FAILED = "Payment processing failed. Please try again or use a different payment method"
    PAYMENT_GATEWAY_ERROR = "Payment gateway is temporarily unavailable. Please try again later"
    INSUFFICIENT_FUNDS = "Payment failed due to insufficient funds"
    CARD_DECLINED = "Your card was declined. Please check your card details or use a different card"
    PAYMENT_TIMEOUT = "Payment request timed out. Please try again"
    
    # Donation errors
    DONATION_NOT_FOUND = "Donation not found"
    SCHEDULED_DONATION_NOT_FOUND = "Scheduled donation not found"
    RECURRING_DONATION_NOT_FOUND = "Recurring donation not found"
    CANNOT_CANCEL_PROCESSED = "Cannot cancel a donation that has already been processed"
    CANNOT_MODIFY_CANCELLED = "Cannot modify a cancelled donation"
    UNAUTHORIZED_ACCESS = "You don't have permission to access this donation"
    
    # NGO/Campaign errors
    NGO_NOT_FOUND = "NGO not found"
    NGO_NOT_APPROVED = "This NGO is not currently approved to receive donations"
    CAMPAIGN_NOT_FOUND = "Campaign not found"
    CAMPAIGN_NOT_ACTIVE = "This campaign is not currently active"
    CAMPAIGN_NGO_MISMATCH = "This campaign does not belong to the selected NGO"
    
    # Amount errors
    INVALID_AMOUNT = "Donation amount must be greater than zero"
    AMOUNT_TOO_LOW = "Minimum donation amount is {min_amount} {currency}"
    AMOUNT_TOO_HIGH = "Maximum donation amount is {max_amount} {currency}"
    
    # General errors
    INTERNAL_ERROR = "An unexpected error occurred. Please try again later"
    DATABASE_ERROR = "Database error occurred. Please try again"
    VALIDATION_ERROR = "Please check your input and try again"
    
    @staticmethod
    def format_message(template: str, **kwargs) -> str:
        """
        Format an error message with parameters
        
        Args:
            template: Message template with {placeholders}
            **kwargs: Values to substitute in placeholders
            
        Returns:
            Formatted message string
        """
        try:
            return template.format(**kwargs)
        except KeyError:
            return template
    
    @staticmethod
    def create_validation_error(
        message: str,
        field: Optional[str] = None,
        **format_args
    ) -> HTTPException:
        """
        Create a validation error HTTPException
        
        Requirements: 11.6
        
        Args:
            message: Error message template
            field: Optional field name that caused the error
            **format_args: Arguments for message formatting
            
        Returns:
            HTTPException with 400 status code
        """
        formatted_message = ErrorMessages.format_message(message, **format_args)
        
        detail: Dict[str, Any] = {
            "error": "VALIDATION_ERROR",
            "message": formatted_message
        }
        
        if field:
            detail["field"] = field
        
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )
    
    @staticmethod
    def create_not_found_error(message: str, **format_args) -> HTTPException:
        """
        Create a not found error HTTPException
        
        Args:
            message: Error message template
            **format_args: Arguments for message formatting
            
        Returns:
            HTTPException with 404 status code
        """
        formatted_message = ErrorMessages.format_message(message, **format_args)
        
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "NOT_FOUND",
                "message": formatted_message
            }
        )
    
    @staticmethod
    def create_payment_error(
        message: str,
        error_code: Optional[str] = None,
        **format_args
    ) -> HTTPException:
        """
        Create a payment error HTTPException
        
        Requirements: 11.6
        
        Args:
            message: Error message template
            error_code: Optional payment gateway error code
            **format_args: Arguments for message formatting
            
        Returns:
            HTTPException with 402 status code
        """
        formatted_message = ErrorMessages.format_message(message, **format_args)
        
        detail: Dict[str, Any] = {
            "error": "PAYMENT_ERROR",
            "message": formatted_message
        }
        
        if error_code:
            detail["error_code"] = error_code
        
        return HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=detail
        )
    
    @staticmethod
    def create_calendar_error(message: str, **format_args) -> HTTPException:
        """
        Create a calendar conversion error HTTPException
        
        Requirements: 11.6
        
        Args:
            message: Error message template
            **format_args: Arguments for message formatting
            
        Returns:
            HTTPException with 400 status code
        """
        formatted_message = ErrorMessages.format_message(message, **format_args)
        
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "CALENDAR_ERROR",
                "message": formatted_message
            }
        )
    
    @staticmethod
    def get_month_name(month: int) -> str:
        """
        Get month name from month number
        
        Args:
            month: Month number (1-12)
            
        Returns:
            Month name
        """
        import calendar
        try:
            return calendar.month_name[month]
        except (IndexError, KeyError):
            return f"Month {month}"
    
    @staticmethod
    def get_weekday_name(day: int) -> str:
        """
        Get weekday name from day number
        
        Args:
            day: Day number (1=Monday, 7=Sunday)
            
        Returns:
            Weekday name
        """
        weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        try:
            return weekdays[day - 1]
        except IndexError:
            return f"Day {day}"


# Singleton instance
error_messages = ErrorMessages()
