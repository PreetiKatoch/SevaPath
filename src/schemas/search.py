"""Search and discovery schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class SortCriteria(str, Enum):
    """Sort criteria for search results"""
    RELEVANCE = "relevance"
    RATING = "rating"
    NAME = "name"
    CREATED_DATE = "created_date"
    DASHA_MATCH = "dasha_match"


class SearchQuery(BaseModel):
    """Search query parameters
    
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 10.4, 11.3
    """
    text: Optional[str] = Field(None, description="Text search across name, description, and causes")
    causes: Optional[List[str]] = Field(None, description="Filter by cause categories")
    city: Optional[str] = Field(None, description="Filter by city")
    state: Optional[str] = Field(None, description="Filter by state")
    min_rating: Optional[float] = Field(None, ge=0.0, le=5.0, description="Minimum overall rating")
    dasha_planet: Optional[str] = Field(None, description="Filter by dasha planet tag")
    has_dasha_tags: Optional[bool] = Field(None, description="Filter NGOs with any dasha tags")
    sort_by: SortCriteria = Field(SortCriteria.RELEVANCE, description="Sort criteria")
    limit: int = Field(20, ge=1, le=100, description="Maximum number of results")
    offset: int = Field(0, ge=0, description="Offset for pagination")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "education",
                "causes": ["Education", "Child Welfare"],
                "city": "Mumbai",
                "state": "Maharashtra",
                "min_rating": 3.0,
                "dasha_planet": "Jupiter",
                "has_dasha_tags": True,
                "sort_by": "dasha_match",
                "limit": 20,
                "offset": 0
            }
        }


class NGOSearchResult(BaseModel):
    """NGO search result with summary information
    
    Requirements: 2.6
    """
    id: str
    name: str
    description: Optional[str]
    causes: List[str]
    city: str
    state: str
    rating_overall: float
    rating_compliance: float
    rating_efficiency: float
    rating_transparency: float
    rating_legal_history: float
    relevance_score: Optional[float] = Field(None, description="Relevance score for text search")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "ngo-123",
                "name": "Education for All Foundation",
                "description": "Providing quality education to underprivileged children",
                "causes": ["Education", "Child Welfare"],
                "city": "Mumbai",
                "state": "Maharashtra",
                "rating_overall": 4.5,
                "rating_compliance": 4.8,
                "rating_efficiency": 4.2,
                "rating_transparency": 4.6,
                "rating_legal_history": 4.4,
                "relevance_score": 0.95
            }
        }


class SearchResponse(BaseModel):
    """Search response with results and pagination
    
    Requirements: 2.7
    """
    results: List[NGOSearchResult]
    total: int
    limit: int
    offset: int
    has_more: bool
    
    class Config:
        json_schema_extra = {
            "example": {
                "results": [],
                "total": 150,
                "limit": 20,
                "offset": 0,
                "has_more": True
            }
        }


class AutocompleteResponse(BaseModel):
    """Autocomplete suggestions response"""
    suggestions: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "suggestions": [
                    "Education for All Foundation",
                    "Education Trust Mumbai",
                    "Educational Development Society"
                ]
            }
        }
