"""Vedic Astrology API routes for birth details and dasha information"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from src.database import get_db
from src.schemas.vedic_astrology import (
    BirthDetailsRequest,
    BirthDetailsResponse,
    DashaPeriods,
    DashaInfo,
    RecommendationList,
    PlanetList,
    RemedyItem
)
from src.services.dasha_calculation_service import DashaCalculationService, DashaCalculationError
from src.services.vedic_astrology_service import VedicAstrologyService
from src.services.remedy_recommendation_service import RemedyRecommendationService, RemedyRecommendationError
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.middleware.auth import require_role, AuthenticatedUser
from src.models.role import UserRole
from src.models.donor import Donor
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/donors/me", tags=["Vedic Astrology"])
dasha_router = APIRouter(prefix="/api/dasha", tags=["Vedic Astrology - Recommendations"])


# Planet descriptions for display
PLANET_DESCRIPTIONS = {
    "Sun": "Represents authority, leadership, and vitality. Sun dasha brings opportunities for recognition and career advancement.",
    "Moon": "Governs emotions, mind, and nurturing. Moon dasha enhances intuition and emotional connections.",
    "Mars": "Symbolizes energy, courage, and action. Mars dasha brings dynamism and the ability to overcome obstacles.",
    "Mercury": "Rules communication, intellect, and commerce. Mercury dasha favors learning and business ventures.",
    "Jupiter": "Represents wisdom, expansion, and spirituality. Jupiter dasha brings growth, prosperity, and good fortune.",
    "Venus": "Governs love, beauty, and creativity. Venus dasha enhances relationships and artistic pursuits.",
    "Saturn": "Symbolizes discipline, responsibility, and karma. Saturn dasha teaches important life lessons through challenges.",
    "Rahu": "Represents worldly desires and material success. Rahu dasha brings unexpected changes and opportunities.",
    "Ketu": "Symbolizes spirituality and detachment. Ketu dasha encourages inner growth and spiritual pursuits."
}


def get_planet_description(planet: str) -> str:
    """Get description for a planet"""
    return PLANET_DESCRIPTIONS.get(planet, f"{planet} period influences various aspects of life.")


@router.put("/birth-details", response_model=BirthDetailsResponse, status_code=status.HTTP_200_OK)
async def update_birth_details(
    birth_details: BirthDetailsRequest,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Update donor's birth details for dasha calculations.
    
    This endpoint:
    - Accepts date of birth, time of birth, and place of birth
    - Encrypts sensitive birth information
    - Geocodes place of birth to coordinates
    - Triggers automatic dasha calculation
    
    Requirements: 1.1, 1.2, 1.4
    """
    try:
        # Initialize services
        vedic_service = VedicAstrologyService()
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        
        # Update birth details
        donor = dasha_service.update_donor_birth_details(
            donor_id=current_user.user_id,
            birth_details=birth_details
        )
        
        # Return birth details response
        return BirthDetailsResponse(
            date_of_birth=donor.date_of_birth,
            time_of_birth=donor.time_of_birth,
            place_of_birth=donor.place_of_birth,
            birth_latitude=donor.birth_latitude,
            birth_longitude=donor.birth_longitude,
            dasha_last_calculated=donor.dasha_last_calculated
        )
        
    except DashaCalculationError as e:
        logger.error(f"Failed to update birth details for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error updating birth details: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update birth details"
        )


@router.get("/birth-details", response_model=BirthDetailsResponse)
async def get_birth_details(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Get donor's birth details.
    
    This endpoint:
    - Retrieves donor's birth details
    - Decrypts sensitive fields (date and time of birth)
    - Returns birth details with geocoded coordinates
    
    Requirements: 1.1, 6.2
    """
    try:
        # Get donor
        donor = db.query(Donor).filter(Donor.id == current_user.user_id).first()
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Check if donor has birth details
        if not donor.date_of_birth:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Birth details not found. Please add your birth details first."
            )
        
        # Return decrypted birth details
        # The Donor model properties handle decryption automatically
        return BirthDetailsResponse(
            date_of_birth=donor.date_of_birth,
            time_of_birth=donor.time_of_birth,
            place_of_birth=donor.place_of_birth,
            birth_latitude=donor.birth_latitude,
            birth_longitude=donor.birth_longitude,
            dasha_last_calculated=donor.dasha_last_calculated
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get birth details for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve birth details"
        )


@router.get("/dasha", response_model=DashaInfo)
async def get_dasha(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Get donor's current dasha periods with descriptions.
    
    This endpoint:
    - Retrieves current Mahadasha and Antardasha
    - Recalculates if dasha is outdated (>30 days)
    - Returns periods with descriptive information
    - Handles case where birth details are incomplete
    
    Requirements: 4.1, 4.2, 4.4
    """
    try:
        # Initialize services
        vedic_service = VedicAstrologyService()
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        
        # Get donor's dasha (will recalculate if outdated)
        dasha_periods = dasha_service.get_donor_dasha(
            donor_id=current_user.user_id,
            force_recalculate=False
        )
        
        # Add descriptions for display
        dasha_info = DashaInfo(
            mahadasha=dasha_periods.mahadasha,
            antardasha=dasha_periods.antardasha,
            mahadasha_description=get_planet_description(dasha_periods.mahadasha.planet),
            antardasha_description=get_planet_description(dasha_periods.antardasha.planet),
            calculated_at=dasha_periods.calculated_at
        )
        
        return dasha_info
        
    except DashaCalculationError as e:
        # Handle specific error cases
        error_message = str(e)
        
        if "does not have complete birth details" in error_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Birth details incomplete. Please provide date of birth, time of birth, and place of birth to calculate dasha periods."
            )
        
        logger.error(f"Failed to get dasha for donor {current_user.user_id}: {error_message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )
        
    except Exception as e:
        logger.error(f"Unexpected error getting dasha: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dasha information"
        )



# ============================================================================
# Recommendation Endpoints
# ============================================================================

@dasha_router.get("/recommendations", response_model=RecommendationList)
async def get_recommendations(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Get donor's active dasha-based donation recommendations.
    
    This endpoint:
    - Retrieves active recommendations for the donor
    - Generates new recommendations if none exist
    - Returns sorted list by priority (lower number = higher priority)
    
    Requirements: 3.1, 3.5, 3.6
    """
    try:
        # Initialize services
        vedic_service = VedicAstrologyService()
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        planetary_service = PlanetaryMappingService(db=db)
        recommendation_service = RemedyRecommendationService(
            db=db,
            dasha_calculation_service=dasha_service,
            planetary_mapping_service=planetary_service
        )
        
        # Get or generate recommendations
        recommendations = recommendation_service.generate_recommendations(
            donor_id=current_user.user_id,
            force_regenerate=False
        )
        
        # Sort by priority (lower is higher priority)
        recommendations.sort(key=lambda r: r.priority)
        
        # Count active recommendations
        active_count = sum(1 for r in recommendations if r.is_active)
        
        return RecommendationList(
            recommendations=recommendations,
            total_count=len(recommendations),
            active_count=active_count
        )
        
    except RemedyRecommendationError as e:
        logger.error(f"Failed to get recommendations for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except DashaCalculationError as e:
        logger.error(f"Dasha calculation error for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot generate recommendations: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error getting recommendations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recommendations"
        )


@dasha_router.post("/recommendations/refresh", response_model=RecommendationList)
async def refresh_recommendations(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Force regenerate donation recommendations.
    
    This endpoint:
    - Expires all old recommendations for the donor
    - Generates fresh recommendations based on current dasha
    - Returns new sorted list by priority
    
    Requirements: 7.3
    """
    try:
        # Initialize services
        vedic_service = VedicAstrologyService()
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        planetary_service = PlanetaryMappingService(db=db)
        recommendation_service = RemedyRecommendationService(
            db=db,
            dasha_calculation_service=dasha_service,
            planetary_mapping_service=planetary_service
        )
        
        # Force regenerate recommendations
        recommendations = recommendation_service.generate_recommendations(
            donor_id=current_user.user_id,
            force_regenerate=True
        )
        
        # Sort by priority (lower is higher priority)
        recommendations.sort(key=lambda r: r.priority)
        
        # Count active recommendations
        active_count = sum(1 for r in recommendations if r.is_active)
        
        logger.info(f"Refreshed recommendations for donor {current_user.user_id}: {len(recommendations)} new recommendations")
        
        return RecommendationList(
            recommendations=recommendations,
            total_count=len(recommendations),
            active_count=active_count
        )
        
    except RemedyRecommendationError as e:
        logger.error(f"Failed to refresh recommendations for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except DashaCalculationError as e:
        logger.error(f"Dasha calculation error for donor {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot refresh recommendations: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error refreshing recommendations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh recommendations"
        )


@dasha_router.get("/planets", response_model=PlanetList)
async def get_all_planets(
    db: Session = Depends(get_db)
):
    """
    Get all nine planets (Navagraha) with descriptions and associations.
    
    This endpoint:
    - Returns all nine planets with Sanskrit names
    - Includes descriptions of each planet's effects
    - Lists associated causes for each planet
    - Shows remedy items for each planet
    
    This endpoint does not require authentication as it provides general information.
    
    Requirements: 11.2
    """
    try:
        # Initialize service
        planetary_service = PlanetaryMappingService(db=db)
        
        # Get all planets
        planets = planetary_service.get_all_planets()
        
        return PlanetList(
            planets=planets,
            total_count=len(planets)
        )
        
    except Exception as e:
        logger.error(f"Error getting planets: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve planet information"
        )


@dasha_router.get("/planets/{planet}/remedies", response_model=list[RemedyItem])
async def get_planet_remedies(
    planet: str,
    db: Session = Depends(get_db)
):
    """
    Get remedy items for a specific planet with current equivalent amounts.
    
    This endpoint:
    - Returns traditional remedy items for the specified planet
    - Includes quantities and units
    - Shows current equivalent donation amounts
    
    This endpoint does not require authentication as it provides general information.
    
    Requirements: 11.3, 11.4
    
    Args:
        planet: Planet name (e.g., 'Jupiter', 'Venus', 'Sun')
    """
    try:
        # Initialize service
        planetary_service = PlanetaryMappingService(db=db)
        
        # Get remedy items for planet
        remedy_items = planetary_service.get_remedy_items_for_planet(planet)
        
        if not remedy_items:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No remedy items found for planet: {planet}"
            )
        
        return remedy_items
        
    except ValueError as e:
        # Invalid planet name
        logger.warning(f"Invalid planet requested: {planet}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting remedies for planet {planet}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve remedy items"
        )
