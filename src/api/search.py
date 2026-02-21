"""Search and discovery API routes"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from src.database import get_db
from src.schemas.search import (
    SearchQuery,
    SearchResponse,
    NGOSearchResult,
    AutocompleteResponse,
    SortCriteria
)
from src.services.search_service import search_service
import logging
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/search", tags=["Search and Discovery"])


@router.get("/ngos", response_model=SearchResponse)
@trace_execution
async def search_ngos(
    text: Optional[str] = Query(None, description="Text search across name, description, and causes"),
    causes: Optional[List[str]] = Query(None, description="Filter by cause categories"),
    city: Optional[str] = Query(None, description="Filter by city"),
    state: Optional[str] = Query(None, description="Filter by state"),
    min_rating: Optional[float] = Query(None, ge=0.0, le=5.0, description="Minimum overall rating"),
    dasha_planet: Optional[str] = Query(None, description="Filter by dasha planet tag"),
    has_dasha_tags: Optional[bool] = Query(None, description="Filter NGOs with any dasha tags"),
    sort_by: SortCriteria = Query(SortCriteria.RELEVANCE, description="Sort criteria"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """Search NGOs with text query and filters
    
    Supports:
    - Text search across NGO name, description, and causes (Requirement 2.2)
    - Filtering by cause category (Requirement 2.3)
    - Filtering by city and state (Requirement 2.4)
    - Multi-criteria filter combination (Requirement 2.5)
    - Filtering by dasha planet tag (Requirement 10.4, 11.3)
    - Filtering by presence of dasha tags (Requirement 10.4, 11.3)
    - Search result ranking by relevance, rating, and dasha match (Requirement 2.7, 11.3)
    - Pagination (Requirement 2.7)
    
    Returns NGO list with name, cause, location, and rating summary (Requirement 2.6)
    
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 10.4, 11.3
    """
    try:
        # Create search query
        query = SearchQuery(
            text=text,
            causes=causes,
            city=city,
            state=state,
            min_rating=min_rating,
            dasha_planet=dasha_planet,
            has_dasha_tags=has_dasha_tags,
            sort_by=sort_by,
            limit=limit,
            offset=offset
        )
        
        # Execute search
        results, total = search_service.search_ngos(db, query)
        
        # Build response
        response = SearchResponse(
            results=results,
            total=total,
            limit=limit,
            offset=offset,
            has_more=(offset + limit) < total
        )
        
        logger.info(f"Search request completed: {len(results)} results")
        
        return response
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Search operation failed"
        )


@router.get("/autocomplete", response_model=AutocompleteResponse)
@trace_execution
async def autocomplete_ngos(
    q: str = Query(..., min_length=2, description="Partial text for autocomplete"),
    limit: int = Query(10, ge=1, le=20, description="Maximum number of suggestions"),
    db: Session = Depends(get_db)
):
    """Get autocomplete suggestions for NGO names
    
    Returns NGO name suggestions based on partial text input.
    
    Requirements: 2.1
    """
    try:
        suggestions = search_service.get_autocomplete_suggestions(
            db=db,
            partial=q,
            limit=limit
        )
        
        return AutocompleteResponse(suggestions=suggestions)
        
    except Exception as e:
        logger.error(f"Autocomplete failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Autocomplete operation failed"
        )
