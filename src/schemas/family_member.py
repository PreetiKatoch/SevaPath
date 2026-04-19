"""Family Member schemas for request/response validation"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime, date, time
from enum import Enum


class RelationshipType(str, Enum):
    """Supported relationship types"""
    CHILD = "Child"
    SPOUSE = "Spouse"
    PARENT = "Parent"
    SIBLING = "Sibling"
    GRANDPARENT = "Grandparent"
    GRANDCHILD = "Grandchild"
    OTHER = "Other"


class FamilyMemberCreate(BaseModel):
    """Request to create a family member"""
    name: str = Field(..., min_length=1, max_length=200)
    relationship_type: RelationshipType
    birth_date: date
    birth_time: time
    birth_place: str = Field(..., min_length=1, max_length=200)
    
    @field_validator('birth_date')
    @classmethod
    def validate_birth_date(cls, v: date) -> date:
        """Validate birth date is in the past"""
        if v > date.today():
            raise ValueError("Birth date cannot be in the future")
        if v.year < 1900:
            raise ValueError("Birth date cannot be before 1900")
        return v


class FamilyMemberUpdate(BaseModel):
    """Request to update a family member"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    relationship_type: Optional[RelationshipType] = None
    birth_date: Optional[date] = None
    birth_time: Optional[time] = None
    birth_place: Optional[str] = Field(None, min_length=1, max_length=200)
    
    @field_validator('birth_date')
    @classmethod
    def validate_birth_date(cls, v: Optional[date]) -> Optional[date]:
        """Validate birth date is in the past"""
        if v and v > date.today():
            raise ValueError("Birth date cannot be in the future")
        if v and v.year < 1900:
            raise ValueError("Birth date cannot be before 1900")
        return v


class FamilyMemberResponse(BaseModel):
    """Response containing family member data"""
    id: str
    name: str
    relationship_type: RelationshipType
    birth_date: date
    birth_time: time
    birth_place: str
    birth_latitude: Optional[float] = None
    birth_longitude: Optional[float] = None
    current_mahadasha: Optional[str] = None
    current_antardasha: Optional[str] = None
    dasha_last_calculated: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FamilyMemberListItem(BaseModel):
    """Simplified family member for list view"""
    id: str
    name: str
    relationship_type: RelationshipType
    has_complete_birth_details: bool
    current_mahadasha: Optional[str] = None
    
    class Config:
        from_attributes = True


class FamilyMemberList(BaseModel):
    """List of family members"""
    family_members: List[FamilyMemberListItem]
    total_count: int
