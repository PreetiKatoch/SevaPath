"""Admin Planets API - Read-only endpoint for planet statistics and planetary mappings"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, text
from typing import Annotated, List, Optional
from pydantic import BaseModel

from src.database import get_db
from src.models.admin_user import AdminUser
from src.models.remedy import Remedy
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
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


# ============================================================================
# Full Planetary Mapping Endpoint (Single Pane of Glass)
# ============================================================================

class MappedNGOInfo(BaseModel):
    """NGO info within a mapping"""
    ngo_id: str
    ngo_name: str
    ngo_status: str
    mapping_id: str
    mapping_reason: str
    mapping_status: str
    mapped_at: str


class RemedyMappingInfo(BaseModel):
    """Remedy with its mapped NGOs"""
    remedy_id: str
    item: str
    quantity: str
    unit: str
    recipient_type: Optional[str] = None
    base_price_inr: float
    priority: int
    is_active: bool
    mapped_ngos: List[MappedNGOInfo]


class PlanetaryMappingDetail(BaseModel):
    """Full mapping detail for a planet"""
    planet: str
    description: Optional[str] = None
    associated_causes: List[str]
    remedy_items_from_mapping: List[dict]  # From planetary_remedy_mappings table
    remedies: List[RemedyMappingInfo]  # From remedies table with NGO mappings
    remedy_count: int
    mapped_ngo_count: int


class PlanetaryMappingsResponse(BaseModel):
    """Response for full planetary mappings view"""
    planets: List[PlanetaryMappingDetail]
    total_planets: int
    total_remedies: int
    total_mappings: int


@router.get("/mappings", response_model=PlanetaryMappingsResponse)
async def get_planetary_mappings(
    planet: Optional[str] = None,
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)] = None,
    db: Session = Depends(get_db)
):
    """
    Get full planetary mapping data - Planet → Causes → Remedies → NGOs
    
    Single pane of glass view for all mappings.
    
    Query Parameters:
    - planet: Filter by specific planet name (optional)
    """
    try:
        planets_to_query = [planet] if planet and planet in VALID_PLANETS else VALID_PLANETS
        
        planets_data = []
        total_remedies = 0
        total_mappings = 0
        
        for planet_name in planets_to_query:
            # Get planetary_remedy_mapping data (causes + remedy items)
            prm = db.query(PlanetaryRemedyMapping).filter(
                PlanetaryRemedyMapping.planet == planet_name
            ).first()
            
            associated_causes = prm.associated_causes if prm else []
            remedy_items_from_mapping = prm.remedy_items if prm else []
            description = prm.description if prm else None
            
            # Get all active remedies for this planet
            remedies = db.query(Remedy).filter(
                and_(
                    Remedy.planet == planet_name,
                    Remedy.is_active == True
                )
            ).order_by(Remedy.priority).all()
            
            # For each remedy, get mapped NGOs
            remedy_infos = []
            planet_mapping_count = 0
            
            for remedy in remedies:
                # Get NGO mappings for this remedy
                ngo_mappings_query = text("""
                    SELECT 
                        nrm.id as mapping_id,
                        nrm.ngo_id,
                        nrm.mapping_reason,
                        nrm.status as mapping_status,
                        nrm.mapped_at,
                        n.name as ngo_name,
                        n.status as ngo_status
                    FROM ngo_remedy_mappings nrm
                    INNER JOIN ngos n ON nrm.ngo_id = n.id
                    WHERE nrm.remedy_id = :remedy_id
                    AND nrm.is_active = true
                    ORDER BY nrm.mapped_at DESC
                """)
                
                result = db.execute(ngo_mappings_query, {"remedy_id": remedy.id})
                mapped_ngos = []
                
                for row in result:
                    mapped_ngos.append(MappedNGOInfo(
                        ngo_id=row.ngo_id,
                        ngo_name=row.ngo_name,
                        ngo_status=row.ngo_status,
                        mapping_id=row.mapping_id,
                        mapping_reason=row.mapping_reason,
                        mapping_status=row.mapping_status,
                        mapped_at=row.mapped_at.isoformat() if row.mapped_at else ""
                    ))
                
                planet_mapping_count += len(mapped_ngos)
                
                remedy_infos.append(RemedyMappingInfo(
                    remedy_id=remedy.id,
                    item=remedy.item,
                    quantity=remedy.quantity,
                    unit=remedy.unit,
                    recipient_type=remedy.recipient_type,
                    base_price_inr=float(remedy.base_price_inr) if remedy.base_price_inr else 0,
                    priority=remedy.priority,
                    is_active=remedy.is_active,
                    mapped_ngos=mapped_ngos
                ))
            
            total_remedies += len(remedies)
            total_mappings += planet_mapping_count
            
            # Count distinct NGOs
            distinct_ngos = set()
            for ri in remedy_infos:
                for ngo in ri.mapped_ngos:
                    distinct_ngos.add(ngo.ngo_id)
            
            planets_data.append(PlanetaryMappingDetail(
                planet=planet_name,
                description=description,
                associated_causes=associated_causes,
                remedy_items_from_mapping=remedy_items_from_mapping,
                remedies=remedy_infos,
                remedy_count=len(remedies),
                mapped_ngo_count=len(distinct_ngos)
            ))
        
        logger.info(
            f"Admin {current_admin.username} retrieved planetary mappings: "
            f"{len(planets_data)} planets, {total_remedies} remedies, {total_mappings} mappings"
        )
        
        return PlanetaryMappingsResponse(
            planets=planets_data,
            total_planets=len(planets_data),
            total_remedies=total_remedies,
            total_mappings=total_mappings
        )
    
    except Exception as e:
        logger.error(f"Error retrieving planetary mappings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve planetary mappings: {str(e)}"
        )
