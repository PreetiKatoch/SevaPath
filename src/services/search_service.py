"""Search and discovery service for NGOs"""
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, case, String, exists
from src.models.ngo import NGO, NGOStatus
from src.models.ngo_dasha_tag import NGODashaTag
from src.schemas.search import SearchQuery, NGOSearchResult, SortCriteria
import logging
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class SearchService:
    """Service for NGO search and discovery
    
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7
    """
    
    @staticmethod
    @trace_execution
    def search_ngos(
        db: Session,
        query: SearchQuery
    ) -> Tuple[List[NGOSearchResult], int]:
        """Search NGOs with text query and filters
        
        Args:
            db: Database session
            query: Search query parameters
            
        Returns:
            Tuple of (search results, total count)
            
        Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 10.4, 11.3
        """
        # Start with base query - only approved NGOs
        base_query = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED)
        
        # Apply text search across name, description, and causes (Requirement 2.2)
        if query.text:
            search_term = f"%{query.text.lower()}%"
            text_filter = or_(
                func.lower(NGO.name).like(search_term),
                func.lower(NGO.description).like(search_term),
                func.cast(NGO.causes, String).like(search_term)
            )
            base_query = base_query.filter(text_filter)
        
        # Apply cause filter (Requirement 2.3)
        if query.causes:
            # Filter NGOs that have at least one of the specified causes
            cause_filters = []
            for cause in query.causes:
                cause_filters.append(
                    func.cast(NGO.causes, String).like(f'%"{cause}"%')
                )
            base_query = base_query.filter(or_(*cause_filters))
        
        # Apply city filter (Requirement 2.4)
        if query.city:
            base_query = base_query.filter(
                func.lower(NGO.city) == query.city.lower()
            )
        
        # Apply state filter (Requirement 2.4)
        if query.state:
            base_query = base_query.filter(
                func.lower(NGO.state) == query.state.lower()
            )
        
        # Apply minimum rating filter
        if query.min_rating is not None:
            base_query = base_query.filter(
                NGO.rating_overall >= query.min_rating
            )
        
        # Apply dasha planet filter (Requirement 10.4, 11.3)
        if query.dasha_planet:
            base_query = base_query.filter(
                exists().where(
                    and_(
                        NGODashaTag.ngo_id == NGO.id,
                        NGODashaTag.planet == query.dasha_planet
                    )
                )
            )
        
        # Apply has_dasha_tags filter (Requirement 10.4, 11.3)
        if query.has_dasha_tags is not None:
            if query.has_dasha_tags:
                # Only NGOs with at least one dasha tag
                base_query = base_query.filter(
                    exists().where(NGODashaTag.ngo_id == NGO.id)
                )
            else:
                # Only NGOs without any dasha tags
                base_query = base_query.filter(
                    ~exists().where(NGODashaTag.ngo_id == NGO.id)
                )
        
        # Get total count before pagination
        total = base_query.count()
        
        # Apply sorting (Requirement 2.7, 11.3)
        if query.sort_by == SortCriteria.RATING:
            base_query = base_query.order_by(NGO.rating_overall.desc())
        elif query.sort_by == SortCriteria.NAME:
            base_query = base_query.order_by(NGO.name.asc())
        elif query.sort_by == SortCriteria.CREATED_DATE:
            base_query = base_query.order_by(NGO.created_at.desc())
        elif query.sort_by == SortCriteria.DASHA_MATCH and query.dasha_planet:
            # Sort by dasha match: NGOs with matching planet tag first, then by rating
            # Use a subquery to check if NGO has the matching dasha tag
            has_matching_tag = exists().where(
                and_(
                    NGODashaTag.ngo_id == NGO.id,
                    NGODashaTag.planet == query.dasha_planet
                )
            )
            base_query = base_query.order_by(
                case((has_matching_tag, 1), else_=0).desc(),
                NGO.rating_overall.desc()
            )
        elif query.sort_by == SortCriteria.RELEVANCE and query.text:
            # For relevance, prioritize exact name matches, then rating
            search_term = query.text.lower()
            base_query = base_query.order_by(
                case(
                    (func.lower(NGO.name) == search_term, 3),
                    (func.lower(NGO.name).like(f"{search_term}%"), 2),
                    (func.lower(NGO.name).like(f"%{search_term}%"), 1),
                    else_=0
                ).desc(),
                NGO.rating_overall.desc()
            )
        else:
            # Default: sort by rating
            base_query = base_query.order_by(NGO.rating_overall.desc())
        
        # Apply pagination (Requirement 2.7)
        ngos = base_query.limit(query.limit).offset(query.offset).all()
        
        # Convert to search results (Requirement 2.6)
        results = [
            NGOSearchResult(
                id=ngo.id,
                name=ngo.name,
                description=ngo.description,
                causes=ngo.causes,
                city=ngo.city,
                state=ngo.state,
                rating_overall=ngo.rating_overall,
                rating_compliance=ngo.rating_compliance,
                rating_efficiency=ngo.rating_efficiency,
                rating_transparency=ngo.rating_transparency,
                rating_legal_history=ngo.rating_legal_history,
                relevance_score=SearchService._calculate_relevance(ngo, query.text) if query.text else None
            )
            for ngo in ngos
        ]
        
        logger.info(f"Search completed: {len(results)} results out of {total} total")
        
        return results, total

    
    @staticmethod
    @trace_execution
    def get_autocomplete_suggestions(
        db: Session,
        partial: str,
        limit: int = 10
    ) -> List[str]:
        """Get autocomplete suggestions for NGO names
        
        Args:
            db: Database session
            partial: Partial text to match
            limit: Maximum number of suggestions
            
        Returns:
            List of NGO name suggestions
            
        Requirements: 2.1
        """
        if not partial or len(partial) < 2:
            return []
        
        search_term = f"{partial.lower()}%"
        
        # Search for NGO names starting with the partial text
        ngos = db.query(NGO.name).filter(
            and_(
                NGO.status == NGOStatus.APPROVED,
                func.lower(NGO.name).like(search_term)
            )
        ).order_by(NGO.rating_overall.desc()).limit(limit).all()
        
        suggestions = [ngo.name for ngo in ngos]
        
        logger.info(f"Autocomplete: {len(suggestions)} suggestions for '{partial}'")
        
        return suggestions
    
    @staticmethod
    def _calculate_relevance(ngo: NGO, search_text: Optional[str]) -> float:
        """Calculate relevance score for search result
        
        Args:
            ngo: NGO instance
            search_text: Search text
            
        Returns:
            Relevance score between 0 and 1
        """
        if not search_text:
            return 0.0
        
        search_lower = search_text.lower()
        name_lower = ngo.name.lower()
        desc_lower = (ngo.description or "").lower()
        
        score = 0.0
        
        # Exact name match: highest score
        if name_lower == search_lower:
            score = 1.0
        # Name starts with search text
        elif name_lower.startswith(search_lower):
            score = 0.9
        # Name contains search text
        elif search_lower in name_lower:
            score = 0.7
        # Description contains search text
        elif search_lower in desc_lower:
            score = 0.5
        # Causes contain search text
        elif any(search_lower in cause.lower() for cause in ngo.causes):
            score = 0.6
        
        # Boost by rating (up to 0.2 additional points)
        rating_boost = (ngo.rating_overall / 5.0) * 0.2
        score = min(1.0, score + rating_boost)
        
        return round(score, 2)


# Singleton instance
search_service = SearchService()
