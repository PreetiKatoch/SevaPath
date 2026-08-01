"""Vedic Astrology schemas for request/response validation"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime, date, time
from decimal import Decimal


# ============================================================================
# Birth Details Schemas (Subtask 4.1)
# ============================================================================

class BirthDetailsRequest(BaseModel):
    """
    Request to update donor's birth details
    Requirements: 1.1, 12.1, 12.2
    """
    date_of_birth: date = Field(..., description="Date of birth")
    time_of_birth: time = Field(..., description="Time of birth (24-hour format)")
    place_of_birth: str = Field(..., min_length=1, max_length=200, description="Place of birth")
    
    @field_validator('date_of_birth')
    @classmethod
    def validate_date_of_birth(cls, v: date) -> date:
        """
        Validate date of birth is not in the future and not before 1900
        Requirements: 12.1
        """
        if v > date.today():
            raise ValueError("Date of birth cannot be in the future")
        if v.year < 1900:
            raise ValueError("Date of birth cannot be before 1900")
        return v
    
    @field_validator('time_of_birth')
    @classmethod
    def validate_time_of_birth(cls, v: time) -> time:
        """
        Validate time of birth format (24-hour)
        Requirements: 12.2
        """
        # Pydantic already validates time format, but we can add additional checks if needed
        return v


class GuestBirthDetailsRequest(BirthDetailsRequest):
    """
    Request for a stateless, no-account horoscope calculation.
    Nothing derived from this is persisted server-side.
    """
    name: str = Field(..., min_length=1, max_length=100, description="Name for display only")


class BirthDetailsResponse(BaseModel):
    """
    Response containing donor's birth details
    Requirements: 1.1
    """
    date_of_birth: date = Field(..., description="Date of birth")
    time_of_birth: time = Field(..., description="Time of birth")
    place_of_birth: str = Field(..., description="Place of birth")
    birth_latitude: Optional[float] = Field(None, description="Birth location latitude")
    birth_longitude: Optional[float] = Field(None, description="Birth location longitude")
    dasha_last_calculated: Optional[datetime] = Field(None, description="When dasha was last calculated")
    
    class Config:
        from_attributes = True


# ============================================================================
# Dasha Period Schemas (Subtask 4.2)
# ============================================================================

class DashaPeriod(BaseModel):
    """
    Represents a single dasha period (Mahadasha or Antardasha)
    Requirements: 2.1, 4.1
    """
    planet: str = Field(..., description="Planet name (e.g., 'Jupiter', 'Venus')")
    start_date: date = Field(..., description="Start date of the period")
    end_date: date = Field(..., description="End date of the period")
    is_current: bool = Field(default=False, description="Whether this is the current period")


class DashaPeriods(BaseModel):
    """
    Contains both Mahadasha and Antardasha periods
    Requirements: 2.1, 4.1
    """
    mahadasha: DashaPeriod = Field(..., description="Current Mahadasha period")
    antardasha: DashaPeriod = Field(..., description="Current Antardasha period")
    calculated_at: datetime = Field(..., description="When these periods were calculated")


class DashaInfo(BaseModel):
    """
    Dasha information for display with descriptions
    Requirements: 4.1
    """
    mahadasha: DashaPeriod = Field(..., description="Current Mahadasha period")
    antardasha: DashaPeriod = Field(..., description="Current Antardasha period")
    mahadasha_description: str = Field(..., description="Description of Mahadasha effects")
    antardasha_description: str = Field(..., description="Description of Antardasha effects")
    calculated_at: datetime = Field(..., description="When these periods were calculated")


# ============================================================================
# Remedy and Recommendation Schemas (Subtask 4.3)
# ============================================================================

class RemedyItem(BaseModel):
    """
    Traditional remedy item with quantity and equivalent amount
    Requirements: 3.3, 3.4
    """
    name: str = Field(..., description="Name of remedy item (e.g., 'Yellow Channa Daal')")
    quantity: float = Field(..., gt=0, description="Quantity of item")
    unit: str = Field(..., description="Unit of measurement (e.g., 'kg', 'meter')")
    base_price_inr: Decimal = Field(..., gt=0, description="Base price per unit in INR")
    equivalent_amount: Decimal = Field(..., gt=0, description="Total equivalent donation amount")
    
    @field_validator('equivalent_amount')
    @classmethod
    def validate_equivalent_amount(cls, v: Decimal) -> Decimal:
        """
        Ensure equivalent amount is positive
        Requirements: 3.3, 3.4
        """
        if v <= 0:
            raise ValueError("Equivalent amount must be positive")
        return v


class DashaRecommendation(BaseModel):
    """
    Personalized donation recommendation based on dasha
    Requirements: 3.3, 3.4, 3.6
    """
    id: str = Field(..., description="Recommendation ID")
    mahadasha_planet: str = Field(..., description="Mahadasha planet")
    antardasha_planet: Optional[str] = Field(None, description="Antardasha planet")
    remedy_item: RemedyItem = Field(..., description="Recommended remedy item")
    recommended_cause: str = Field(..., description="Recommended cause category")
    description: str = Field(..., description="Explanation of the recommendation")
    auspicious_dates: List[date] = Field(default_factory=list, description="Suggested auspicious dates")
    priority: int = Field(..., description="Priority ranking (lower is higher priority)")
    matching_ngos: List[str] = Field(default_factory=list, description="List of matching NGO IDs")
    is_active: bool = Field(default=True, description="Whether recommendation is still active")
    created_at: datetime = Field(..., description="When recommendation was created")
    expires_at: Optional[datetime] = Field(None, description="When recommendation expires")
    
    class Config:
        from_attributes = True


class GuestDashaResponse(BaseModel):
    """
    Result of a stateless guest horoscope calculation — no donor account involved.
    """
    name: str = Field(..., description="Name as submitted, echoed back for display")
    mahadasha: DashaPeriod = Field(..., description="Current Mahadasha period")
    antardasha: DashaPeriod = Field(..., description="Current Antardasha period")
    mahadasha_description: str = Field(..., description="Description of Mahadasha effects")
    antardasha_description: str = Field(..., description="Description of Antardasha effects")
    recommended_cause: Optional[str] = Field(None, description="Cause category associated with the Mahadasha planet")
    calculated_at: datetime = Field(..., description="When these periods were calculated")


class RecommendationList(BaseModel):
    """
    List of recommendations with metadata
    Requirements: 3.6
    """
    recommendations: List[DashaRecommendation] = Field(..., description="List of recommendations")
    total_count: int = Field(..., description="Total number of recommendations")
    active_count: int = Field(..., description="Number of active recommendations")


# ============================================================================
# Planet Schemas (Subtask 4.4)
# ============================================================================

class Planet(BaseModel):
    """
    Planet information with descriptions and associations
    Requirements: 8.1, 11.2
    """
    name: str = Field(..., description="English name (e.g., 'Jupiter')")
    sanskrit_name: str = Field(..., description="Sanskrit name (e.g., 'Brihaspati')")
    description: str = Field(..., description="General description of planet's effects")
    associated_causes: List[str] = Field(..., description="List of associated cause categories")
    remedy_items: List[RemedyItem] = Field(default_factory=list, description="Traditional remedy items")


class PlanetList(BaseModel):
    """
    List of all nine planets (Navagraha)
    Requirements: 11.2
    """
    planets: List[Planet] = Field(..., description="List of all nine planets")
    total_count: int = Field(default=9, description="Total number of planets")


# ============================================================================
# Dasha Override Schemas (BR-3)
# ============================================================================

class DashaOverrideRequest(BaseModel):
    """
    Request to manually override calculated dasha
    Requirements: BR-3
    """
    antardasha_planet: str = Field(..., description="Antardasha planet (required)")
    mahadasha_planet: Optional[str] = Field(None, description="Mahadasha planet (optional)")
    
    @field_validator('antardasha_planet', 'mahadasha_planet')
    @classmethod
    def validate_planet(cls, v: Optional[str]) -> Optional[str]:
        """Validate planet is one of the nine Navagraha"""
        if v is None:
            return v
        valid_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        if v not in valid_planets:
            raise ValueError(f"Planet must be one of: {', '.join(valid_planets)}")
        return v


class DashaOverrideResponse(BaseModel):
    """
    Response after dasha override
    Requirements: BR-3
    """
    current_mahadasha: Optional[str] = Field(None, description="Current Mahadasha planet")
    current_antardasha: str = Field(..., description="Current Antardasha planet")
    dasha_source: str = Field(..., description="Source of dasha (manual_override or calculated)")
    message: str = Field(..., description="Success message")

