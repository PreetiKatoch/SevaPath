"""Admin Planets API - Read-only endpoint for planet statistics"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, text
from typing import Annotated, List
from pydantic import BaseModel

from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.remedy import Remedy
from src.middleware.admin_auth import get_current_admin_user
from src.services.remedy_service import VALID_PLANETS
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/planets", tags=["Admin Planets"])


class PlanetStatistics(BaseModel):
    """Statistics for a single planet"""
    planet: str
    remedy_count: int
    ngo_count: int


class PlanetsListResponse(BaseModel):
    """Response schema for planets list"""
    planets: List[PlanetStatistics]
    total: int


@router.get("", response_model=PlanetsListResponse)
async def list_planets(
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get statistics for all 9 Navagraha planets
    
    Returns for each planet:
    - planet: Planet name
    - remedy_count: Count of active remedies for this planet
    - ngo_count: Count of NGOs mapped to remedies for this planet
    
    Requirements: BR-1
    """
    try:
        planets_data = []
        
        for planet in VALID_PLANETS:
            # Count active remedies for this planet
            remedy_count = db.query(func.count(Remedy.id)).filter(
                and_(
                    Remedy.planet == planet,
                    Remedy.is_active == True
                )
            ).scalar() or 0
            
            # Count distinct NGOs mapped to active remedies for this planet
            # Query: SELECT COUNT(DISTINCT ngo_id) FROM ngo_remedy_mappings
            #        WHERE remedy_id IN (SELECT id FROM remedies WHERE planet = ? AND is_active = true)
            #        AND is_active = true AND status = 'approved'
            ngo_count_query = text("""
                SELECT COUNT(DISTINCT nrm.ngo_id)
                FROM ngo_remedy_mappings nrm
                INNER JOIN remedies r ON nrm.remedy_id = r.id
                WHERE r.planet = :planet
                AND r.is_active = true
                AND nrm.is_active = true
                AND nrm.status = 'approved'
            """)
            
            result = db.execute(ngo_count_query, {"planet": planet})
            ngo_count = result.scalar() or 0
            
            planets_data.append(
                PlanetStatistics(
                    planet=planet,
                    remedy_count=remedy_count,
                    ngo_count=ngo_count
                )
            )
        
        logger.info(
            f"Admin {current_admin.username} retrieved planet statistics: "
            f"{len(planets_data)} planets"
        )
        
        return PlanetsListResponse(
            planets=planets_data,
            total=len(planets_data)
        )
    
    except Exception as e:
        logger.error(f"Error retrieving planet statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve planet statistics: {str(e)}"
        )
