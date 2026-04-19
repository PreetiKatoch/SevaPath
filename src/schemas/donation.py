"""Donation schemas for request/response validation"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime, date
import calendar

from src.models.donation import (
    PaymentMethod, DonationStatus,
    RecurringFrequency, RecurringStatus,
    SchedulingType, CalendarSystem, ScheduledDonationStatus
)
from src.services.calendar_converter import CalendarConverter


class OneTimeDonationRequest(BaseModel):
    """Request to create a one-time donation"""
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    amount: float = Field(..., gt=0, description="Donation amount")
    currency: str = Field(default="INR", description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    campaign_id: Optional[str] = Field(None, description="Campaign ID if donating to a campaign")
    is_anonymous: bool = Field(default=False, description="Whether donation is anonymous")
    recurring_donation_id: Optional[str] = Field(None, description="Recurring donation ID if this is part of a recurring series")
    
    # Family member beneficiary (Requirements: 7.1, 7.2, 18.1, 18.4)
    family_member_id: Optional[str] = Field(None, description="Family member ID if donating on behalf of a family member")
    
    # Vedic Astrology fields (Requirements: 5.1, 11.5)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for (if dasha remedy)")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    remedy_item_name: Optional[str] = Field(None, max_length=200, description="Name of remedy item if applicable")


class ScheduledDonationRequest(BaseModel):
    """Request to create a scheduled one-time donation"""
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    amount: float = Field(..., gt=0, description="Donation amount")
    currency: str = Field(default="INR", description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    scheduled_date: date = Field(..., description="Future date when donation should be processed")
    calendar_system: CalendarSystem = Field(default=CalendarSystem.GREGORIAN, description="Calendar system used for date selection")
    campaign_id: Optional[str] = Field(None, description="Campaign ID if donating to a campaign")
    
    # Vedic Astrology fields (Requirements: 5.1)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for (if dasha remedy)")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    is_auspicious_date: bool = Field(default=False, description="Whether scheduled date is auspicious for dasha")
    
    @field_validator('scheduled_date')
    @classmethod
    def validate_future_date(cls, v: date) -> date:
        """Validate that scheduled date is in the future"""
        if v < date.today():
            raise ValueError("Scheduled date must be in the future")
        return v


class ScheduledDonationResponse(BaseModel):
    """Response containing scheduled donation details"""
    id: str = Field(..., description="Scheduled donation ID")
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    campaign_id: Optional[str] = Field(None, description="Campaign ID")
    amount: float = Field(..., description="Donation amount")
    currency: str = Field(..., description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    scheduled_date: date = Field(..., description="Date when donation will be processed")
    calendar_system: CalendarSystem = Field(..., description="Calendar system used")
    status: ScheduledDonationStatus = Field(..., description="Scheduled donation status")
    donation_id: Optional[str] = Field(None, description="Created donation ID after processing")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    # Vedic Astrology fields (Requirements: 5.1)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    is_auspicious_date: bool = Field(default=False, description="Whether scheduled date is auspicious")
    
    class Config:
        from_attributes = True


class RecurringDonationRequest(BaseModel):
    """Request to set up a recurring donation"""
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    amount: float = Field(..., gt=0, description="Donation amount")
    currency: str = Field(default="INR", description="Currency code")
    frequency: RecurringFrequency = Field(..., description="Recurring frequency")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    campaign_id: Optional[str] = Field(None, description="Campaign ID if donating to a campaign")
    start_date: Optional[date] = Field(None, description="Start date for recurring donations")
    
    # Advanced scheduling fields
    scheduling_type: SchedulingType = Field(default=SchedulingType.SIMPLE, description="Type of scheduling pattern")
    calendar_system: CalendarSystem = Field(default=CalendarSystem.GREGORIAN, description="Calendar system for date selection")
    scheduling_config: Optional[dict] = Field(None, description="Configuration for advanced scheduling patterns")
    
    # Vedic Astrology fields (Requirements: 5.1)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for (if dasha remedy)")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    
    @field_validator('scheduling_config')
    @classmethod
    def validate_scheduling_config(cls, v: Optional[dict], info) -> Optional[dict]:
        """
        Validate scheduling configuration based on scheduling type
        
        Requirements: 11.1, 11.2, 11.3, 11.5
        """
        if v is None:
            return v
        
        # Get scheduling_type and calendar_system from the data being validated
        scheduling_type = info.data.get('scheduling_type', SchedulingType.SIMPLE)
        calendar_system = info.data.get('calendar_system', CalendarSystem.GREGORIAN)
        
        if scheduling_type == SchedulingType.DAY_OF_MONTH:
            # For Gregorian calendar, validate days_of_month
            if calendar_system == CalendarSystem.GREGORIAN:
                days = v.get('days_of_month', [])
                if not days:
                    raise ValueError("days_of_month is required for DAY_OF_MONTH scheduling with Gregorian calendar")
                if not isinstance(days, list):
                    raise ValueError("days_of_month must be a list")
                if not all(isinstance(d, int) and 1 <= d <= 31 for d in days):
                    raise ValueError("Each day in days_of_month must be an integer between 1 and 31")
            # For Hindu calendar, validate hindu_dates
            elif calendar_system == CalendarSystem.HINDU:
                hindu_dates = v.get('hindu_dates', [])
                if not hindu_dates:
                    raise ValueError("hindu_dates is required for DAY_OF_MONTH scheduling with Hindu calendar")
                if not isinstance(hindu_dates, list):
                    raise ValueError("hindu_dates must be a list")
                
                for idx, hindu_date in enumerate(hindu_dates):
                    if not isinstance(hindu_date, dict):
                        raise ValueError(f"hindu_dates[{idx}] must be a dictionary")
                    
                    # For day_of_month scheduling, only day is required (recurs every month)
                    if 'day' not in hindu_date:
                        raise ValueError(f"hindu_dates[{idx}] must contain 'day' field")
                    
                    day = hindu_date['day']
                    
                    if not isinstance(day, int):
                        raise ValueError(f"hindu_dates[{idx}].day must be an integer")
                    if not (1 <= day <= 31):
                        raise ValueError(f"hindu_dates[{idx}].day must be between 1 and 31")
        
        elif scheduling_type == SchedulingType.DAY_OF_WEEK:
            days = v.get('days_of_week', [])
            if not days:
                raise ValueError("days_of_week is required for DAY_OF_WEEK scheduling")
            if not isinstance(days, list):
                raise ValueError("days_of_week must be a list")
            if not all(isinstance(d, int) and 1 <= d <= 7 for d in days):
                raise ValueError("Each day in days_of_week must be an integer between 1 and 7 (1=Monday, 7=Sunday)")
        
        elif scheduling_type == SchedulingType.SPECIFIC_DATES:
            # For Gregorian calendar, validate specific_dates
            if calendar_system == CalendarSystem.GREGORIAN:
                dates = v.get('specific_dates', [])
                if not dates:
                    raise ValueError("specific_dates is required for SPECIFIC_DATES scheduling with Gregorian calendar")
                if not isinstance(dates, list):
                    raise ValueError("specific_dates must be a list")
                
                for idx, date_obj in enumerate(dates):
                    if not isinstance(date_obj, dict) or 'month' not in date_obj or 'day' not in date_obj:
                        raise ValueError(f"specific_dates[{idx}] must contain 'month' and 'day' fields")
                    
                    month = date_obj['month']
                    day = date_obj['day']
                    
                    if not isinstance(month, int):
                        raise ValueError(f"specific_dates[{idx}].month must be an integer")
                    if not isinstance(day, int):
                        raise ValueError(f"specific_dates[{idx}].day must be an integer")
                    
                    if not (1 <= month <= 12):
                        raise ValueError(f"specific_dates[{idx}].month must be between 1 and 12")
                    if not (1 <= day <= 31):
                        raise ValueError(f"specific_dates[{idx}].day must be between 1 and 31")
                    
                    # Validate month/day combination is valid for at least some years
                    # Allow Feb 29 (valid in leap years) and other edge cases
                    # But reject impossible dates like Feb 30, Apr 31, etc.
                    if month in [4, 6, 9, 11] and day > 30:
                        raise ValueError(f"specific_dates[{idx}]: {calendar.month_name[month]} only has 30 days")
                    if month == 2 and day > 29:
                        raise ValueError(f"specific_dates[{idx}]: February only has 29 days (in leap years)")
            # For Hindu calendar, validate hindu_dates
            elif calendar_system == CalendarSystem.HINDU:
                hindu_dates = v.get('hindu_dates', [])
                if not hindu_dates:
                    raise ValueError("hindu_dates is required for SPECIFIC_DATES scheduling with Hindu calendar")
                if not isinstance(hindu_dates, list):
                    raise ValueError("hindu_dates must be a list")
                
                for idx, hindu_date in enumerate(hindu_dates):
                    if not isinstance(hindu_date, dict):
                        raise ValueError(f"hindu_dates[{idx}] must be a dictionary")
                    
                    # For specific_dates, both month and day are required
                    if 'month' not in hindu_date or 'day' not in hindu_date:
                        raise ValueError(f"hindu_dates[{idx}] must contain 'month' and 'day' fields")
                    
                    month = hindu_date['month']
                    day = hindu_date['day']
                    
                    # Month can be either string (month name) or integer (1-12)
                    if isinstance(month, str):
                        valid_months = ['Chaitra', 'Vaishakha', 'Jyeshtha', 'Ashadha', 'Shravana', 
                                      'Bhadrapada', 'Ashwin', 'Kartik', 'Margashirsha', 'Pausha', 
                                      'Magha', 'Phalguna']
                        if month not in valid_months:
                            raise ValueError(f"hindu_dates[{idx}].month must be one of {valid_months}")
                    elif isinstance(month, int):
                        if not (1 <= month <= 12):
                            raise ValueError(f"hindu_dates[{idx}].month must be between 1 and 12")
                    else:
                        raise ValueError(f"hindu_dates[{idx}].month must be a string (month name) or integer (1-12)")
                    
                    if not isinstance(day, int):
                        raise ValueError(f"hindu_dates[{idx}].day must be an integer")
                    if not (1 <= day <= 31):
                        raise ValueError(f"hindu_dates[{idx}].day must be between 1 and 31")
        
        return v


class RecurringDonationUpdateRequest(BaseModel):
    """Request to update a recurring donation"""
    amount: Optional[float] = Field(None, gt=0, description="New donation amount")
    frequency: Optional[RecurringFrequency] = Field(None, description="New frequency")
    status: Optional[RecurringStatus] = Field(None, description="New status")
    
    # Advanced scheduling fields
    scheduling_type: Optional[SchedulingType] = Field(None, description="New scheduling pattern type")
    calendar_system: Optional[CalendarSystem] = Field(None, description="New calendar system")
    scheduling_config: Optional[dict] = Field(None, description="New scheduling configuration")
    
    @field_validator('scheduling_config')
    @classmethod
    def validate_scheduling_config(cls, v: Optional[dict], info) -> Optional[dict]:
        """
        Validate scheduling configuration based on scheduling type
        
        Requirements: 11.1, 11.2, 11.3, 11.5
        """
        if v is None:
            return v
        
        # Get scheduling_type and calendar_system from the data being validated
        scheduling_type = info.data.get('scheduling_type')
        calendar_system = info.data.get('calendar_system', CalendarSystem.GREGORIAN)
        
        if scheduling_type is None:
            # If scheduling_type is not being updated, we can't validate the config
            return v
        
        if scheduling_type == SchedulingType.DAY_OF_MONTH:
            # For Gregorian calendar, validate days_of_month
            if calendar_system == CalendarSystem.GREGORIAN:
                days = v.get('days_of_month', [])
                if not days:
                    raise ValueError("days_of_month is required for DAY_OF_MONTH scheduling with Gregorian calendar")
                if not isinstance(days, list):
                    raise ValueError("days_of_month must be a list")
                if not all(isinstance(d, int) and 1 <= d <= 31 for d in days):
                    raise ValueError("Each day in days_of_month must be an integer between 1 and 31")
            # For Hindu calendar, validate hindu_dates
            elif calendar_system == CalendarSystem.HINDU:
                hindu_dates = v.get('hindu_dates', [])
                if not hindu_dates:
                    raise ValueError("hindu_dates is required for DAY_OF_MONTH scheduling with Hindu calendar")
                if not isinstance(hindu_dates, list):
                    raise ValueError("hindu_dates must be a list")
                
                for idx, hindu_date in enumerate(hindu_dates):
                    if not isinstance(hindu_date, dict):
                        raise ValueError(f"hindu_dates[{idx}] must be a dictionary")
                    
                    # For day_of_month scheduling, only day is required (recurs every month)
                    if 'day' not in hindu_date:
                        raise ValueError(f"hindu_dates[{idx}] must contain 'day' field")
                    
                    day = hindu_date['day']
                    
                    if not isinstance(day, int):
                        raise ValueError(f"hindu_dates[{idx}].day must be an integer")
                    if not (1 <= day <= 31):
                        raise ValueError(f"hindu_dates[{idx}].day must be between 1 and 31")
        
        elif scheduling_type == SchedulingType.DAY_OF_WEEK:
            days = v.get('days_of_week', [])
            if not days:
                raise ValueError("days_of_week is required for DAY_OF_WEEK scheduling")
            if not isinstance(days, list):
                raise ValueError("days_of_week must be a list")
            if not all(isinstance(d, int) and 1 <= d <= 7 for d in days):
                raise ValueError("Each day in days_of_week must be an integer between 1 and 7 (1=Monday, 7=Sunday)")
        
        elif scheduling_type == SchedulingType.SPECIFIC_DATES:
            # For Gregorian calendar, validate specific_dates
            if calendar_system == CalendarSystem.GREGORIAN:
                dates = v.get('specific_dates', [])
                if not dates:
                    raise ValueError("specific_dates is required for SPECIFIC_DATES scheduling with Gregorian calendar")
                if not isinstance(dates, list):
                    raise ValueError("specific_dates must be a list")
                
                for idx, date_obj in enumerate(dates):
                    if not isinstance(date_obj, dict) or 'month' not in date_obj or 'day' not in date_obj:
                        raise ValueError(f"specific_dates[{idx}] must contain 'month' and 'day' fields")
                    
                    month = date_obj['month']
                    day = date_obj['day']
                    
                    if not isinstance(month, int):
                        raise ValueError(f"specific_dates[{idx}].month must be an integer")
                    if not isinstance(day, int):
                        raise ValueError(f"specific_dates[{idx}].day must be an integer")
                    
                    if not (1 <= month <= 12):
                        raise ValueError(f"specific_dates[{idx}].month must be between 1 and 12")
                    if not (1 <= day <= 31):
                        raise ValueError(f"specific_dates[{idx}].day must be between 1 and 31")
                    
                    # Validate month/day combination is valid for at least some years
                    # Allow Feb 29 (valid in leap years) and other edge cases
                    # But reject impossible dates like Feb 30, Apr 31, etc.
                    if month in [4, 6, 9, 11] and day > 30:
                        raise ValueError(f"specific_dates[{idx}]: {calendar.month_name[month]} only has 30 days")
                    if month == 2 and day > 29:
                        raise ValueError(f"specific_dates[{idx}]: February only has 29 days (in leap years)")
            # For Hindu calendar, validate hindu_dates
            elif calendar_system == CalendarSystem.HINDU:
                hindu_dates = v.get('hindu_dates', [])
                if not hindu_dates:
                    raise ValueError("hindu_dates is required for SPECIFIC_DATES scheduling with Hindu calendar")
                if not isinstance(hindu_dates, list):
                    raise ValueError("hindu_dates must be a list")
                
                for idx, hindu_date in enumerate(hindu_dates):
                    if not isinstance(hindu_date, dict):
                        raise ValueError(f"hindu_dates[{idx}] must be a dictionary")
                    
                    # For specific_dates, both month and day are required
                    if 'month' not in hindu_date or 'day' not in hindu_date:
                        raise ValueError(f"hindu_dates[{idx}] must contain 'month' and 'day' fields")
                    
                    month = hindu_date['month']
                    day = hindu_date['day']
                    
                    # Month can be either string (month name) or integer (1-12)
                    if isinstance(month, str):
                        valid_months = ['Chaitra', 'Vaishakha', 'Jyeshtha', 'Ashadha', 'Shravana', 
                                      'Bhadrapada', 'Ashwin', 'Kartik', 'Margashirsha', 'Pausha', 
                                      'Magha', 'Phalguna']
                        if month not in valid_months:
                            raise ValueError(f"hindu_dates[{idx}].month must be one of {valid_months}")
                    elif isinstance(month, int):
                        if not (1 <= month <= 12):
                            raise ValueError(f"hindu_dates[{idx}].month must be between 1 and 12")
                    else:
                        raise ValueError(f"hindu_dates[{idx}].month must be a string (month name) or integer (1-12)")
                    
                    if not isinstance(day, int):
                        raise ValueError(f"hindu_dates[{idx}].day must be an integer")
                    if not (1 <= day <= 31):
                        raise ValueError(f"hindu_dates[{idx}].day must be between 1 and 31")
        
        return v


class NGOSummary(BaseModel):
    """Simplified NGO information for donation responses"""
    id: str = Field(..., description="NGO ID")
    name: str = Field(..., description="NGO name")
    causes: List[str] = Field(..., description="NGO causes")
    city: str = Field(..., description="NGO city")
    state: str = Field(..., description="NGO state")
    
    class Config:
        from_attributes = True


class DonationResponse(BaseModel):
    """Response containing donation details"""
    id: str = Field(..., description="Donation ID")
    transaction_id: str = Field(..., description="Transaction ID")
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    ngo: Optional[NGOSummary] = Field(None, description="NGO details")
    campaign_id: Optional[str] = Field(None, description="Campaign ID")
    amount: float = Field(..., description="Donation amount")
    currency: str = Field(..., description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    payment_gateway: str = Field(..., description="Payment gateway")
    status: DonationStatus = Field(..., description="Donation status")
    is_recurring: bool = Field(..., description="Whether this is a recurring donation")
    is_anonymous: bool = Field(..., description="Whether donation is anonymous")
    receipt_id: Optional[str] = Field(None, description="Receipt ID")
    completed_at: Optional[date] = Field(None, description="Completion date")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    # Family member beneficiary (Requirements: 8.2, 8.3)
    family_member_id: Optional[str] = Field(None, description="Family member ID if donation is for a family member")
    family_member_name: Optional[str] = Field(None, description="Family member name")
    family_member_relationship: Optional[str] = Field(None, description="Family member relationship")
    
    # Recurring donation fields
    recurring_donation_id: Optional[str] = Field(None, description="Recurring donation ID if this is a recurring donation")
    next_payment_date: Optional[date] = Field(None, description="Next payment date for recurring donations")
    
    # Vedic Astrology fields (Requirements: 5.1, 5.2)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    remedy_item_name: Optional[str] = Field(None, description="Name of remedy item if applicable")
    
    # Mahadasha and Antardasha fields for backward compatibility
    mahadasha_planet: Optional[str] = Field(None, description="Mahadasha planet (alias for dasha_planet)")
    antardasha_planet: Optional[str] = Field(None, description="Antardasha planet")
    
    class Config:
        from_attributes = True
        # Ensure None values are included in JSON output
        exclude_none = False


class RecurringDonationResponse(BaseModel):
    """Response containing recurring donation details"""
    id: str = Field(..., description="Recurring donation ID")
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    campaign_id: Optional[str] = Field(None, description="Campaign ID")
    amount: float = Field(..., description="Donation amount")
    currency: str = Field(..., description="Currency code")
    frequency: RecurringFrequency = Field(..., description="Recurring frequency")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    next_payment_date: date = Field(..., description="Next payment date")
    last_payment_date: Optional[date] = Field(None, description="Last payment date")
    status: RecurringStatus = Field(..., description="Recurring donation status")
    failure_count: float = Field(..., description="Number of consecutive failures")
    
    # Advanced scheduling fields
    scheduling_type: SchedulingType = Field(..., description="Type of scheduling pattern")
    calendar_system: CalendarSystem = Field(..., description="Calendar system used")
    scheduling_config: Optional[dict] = Field(None, description="Scheduling configuration")
    
    # Vedic Astrology fields (Requirements: 5.1)
    dasha_planet: Optional[str] = Field(None, description="Planet this donation is for")
    is_dasha_remedy: bool = Field(default=False, description="Whether this is a dasha remedy donation")
    
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class DonationHistoryFilters(BaseModel):
    """Filters for donation history query"""
    ngo_id: Optional[str] = Field(None, description="Filter by NGO ID")
    campaign_id: Optional[str] = Field(None, description="Filter by campaign ID")
    status: Optional[DonationStatus] = Field(None, description="Filter by status")
    start_date: Optional[date] = Field(None, description="Filter by start date")
    end_date: Optional[date] = Field(None, description="Filter by end date")
    min_amount: Optional[float] = Field(None, description="Filter by minimum amount")
    max_amount: Optional[float] = Field(None, description="Filter by maximum amount")
    is_dasha_remedy: Optional[bool] = Field(None, description="Filter by dasha remedy donations (Requirements: 5.2)")
    dasha_planet: Optional[str] = Field(None, description="Filter by specific dasha planet (Requirements: 5.2)")
    family_member_id: Optional[str] = Field(None, description="Filter by family member beneficiary (Requirements: 8.1, 8.3)")


class DonationHistoryResponse(BaseModel):
    """Response containing donation history"""
    donations: List[DonationResponse] = Field(..., description="List of donations")
    total_count: int = Field(..., description="Total number of donations matching filters")
    limit: int = Field(..., description="Maximum number of results per page")
    offset: int = Field(..., description="Offset for pagination")
