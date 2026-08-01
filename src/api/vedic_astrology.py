"""Vedic Astrology API routes for birth details and dasha information"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from src.database import get_db
from src.schemas.vedic_astrology import (
    BirthDetailsRequest,
    BirthDetailsResponse,
    GuestBirthDetailsRequest,
    GuestDashaResponse,
    DashaPeriods,
    DashaInfo,
    RecommendationList,
    PlanetList,
    RemedyItem,
    DashaOverrideRequest,
    DashaOverrideResponse
)
from src.schemas.ngo import NGOResponse
from pydantic import BaseModel
from typing import List
from src.services.dasha_calculation_service import DashaCalculationService, DashaCalculationError
from src.services.vedic_astrology_service import VedicAstrologyService, VedicAstrologyError
from src.services.remedy_recommendation_service import RemedyRecommendationService, RemedyRecommendationError
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.middleware.auth import require_role, AuthenticatedUser
from src.models.role import UserRole
from src.models.donor import Donor
import logging
from src.utils.trace_logging import trace_execution, log_api_request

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
@trace_execution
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
        if (donor and (donor.dasha_last_calculated is None)):
            print("Donor last calculated dasha is none")
        else:
            print("Donor is null or dasha last calculated is none")

        if (donor):
            try:
    
                planetary_service = PlanetaryMappingService(db=db)
                recommendation_service = RemedyRecommendationService(
                    db=db,
                    dasha_calculation_service=dasha_service,
                    planetary_mapping_service=planetary_service
                )
                
                logger.info(f"Regenerating recommendations for donor {current_user.user_id}")
                recommendations = recommendation_service.generate_recommendations(
                    donor_id=current_user.user_id,
                    force_regenerate=True
                )
                logger.info(f"Generated {len(recommendations)} new recommendations")
                
            except Exception as rec_error:
                logger.error(f"Failed to regenerate recommendations: {str(rec_error)}", exc_info=True)
                # Don't fail the birth details update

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
@trace_execution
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
@trace_execution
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



@dasha_router.post("/guest-calculate", response_model=GuestDashaResponse, status_code=status.HTTP_200_OK)
@trace_execution
async def calculate_guest_dasha(
    payload: GuestBirthDetailsRequest,
    db: Session = Depends(get_db)
):
    """
    Stateless horoscope calculation for guests — no account or sign-in required.

    Computes Mahadasha/Antardasha directly from the submitted birth details and
    returns a cause recommendation. Nothing is written to the database; the
    result exists only for this request/response.
    """
    vedic_service = VedicAstrologyService()
    dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)

    validation_result = vedic_service.validate_birth_details(
        date_of_birth=payload.date_of_birth,
        time_of_birth=payload.time_of_birth
    )
    if not validation_result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="; ".join(validation_result["errors"])
        )

    latitude, longitude = dasha_service._geocode_place(payload.place_of_birth)
    if latitude is None or longitude is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not determine coordinates for '{payload.place_of_birth}'. "
                   "Please try a more specific place name (e.g. 'Panaji, Goa, India')."
        )

    try:
        dasha_periods = vedic_service.calculate_dasha_periods(
            date_of_birth=payload.date_of_birth,
            time_of_birth=payload.time_of_birth,
            latitude=latitude,
            longitude=longitude
        )
    except VedicAstrologyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    planetary_service = PlanetaryMappingService(db=db)
    causes = planetary_service.get_causes_for_planet(dasha_periods.mahadasha.planet)

    return GuestDashaResponse(
        name=payload.name,
        mahadasha=dasha_periods.mahadasha,
        antardasha=dasha_periods.antardasha,
        mahadasha_description=get_planet_description(dasha_periods.mahadasha.planet),
        antardasha_description=get_planet_description(dasha_periods.antardasha.planet),
        recommended_cause=causes[0] if causes else None,
        calculated_at=dasha_periods.calculated_at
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


class RemedyToTagsRequest(BaseModel):
    """Request to convert remedy item to NGO tags (deprecated)"""
    remedy_item: str


class RemedyToTagsResponse(BaseModel):
    """Response with NGO tags for remedy item (deprecated)"""
    remedy_item: str
    ngo_tags: List[str]


class RemedyToCausesRequest(BaseModel):
    """Request to convert remedy item to NGO causes"""
    remedy_item: str


class RemedyToCausesResponse(BaseModel):
    """Response with NGO causes for remedy item"""
    remedy_item: str
    ngo_causes: List[str]


@dasha_router.post("/remedy-to-causes", response_model=RemedyToCausesResponse)
async def convert_remedy_to_causes(
    request: RemedyToCausesRequest,
    db: Session = Depends(get_db)
):
    """
    Convert remedy item to NGO causes for searching.
    
    This endpoint:
    - Takes a remedy item name (e.g., 'books', 'channa dal', 'wheelchair')
    - Returns matching NGO causes (e.g., ['Children_education'])
    - Used to find NGOs that can fulfill the remedy
    
    Flow:
    1. User has Mercury dasha → System recommends remedies (books, stationery)
    2. User selects remedy → Call this endpoint to get NGO causes
    3. Use causes to search NGOs → GET /search/ngos?causes=Children_education
    
    This endpoint does not require authentication.
    
    Args:
        remedy_item: Remedy item name
    
    Returns:
        NGO causes that match the remedy item
    """
    try:
        # Initialize service
        planetary_service = PlanetaryMappingService(db=db)
        
        # Convert remedy to causes
        ngo_causes = planetary_service.get_ngo_causes_for_remedy(request.remedy_item)
        
        if not ngo_causes:
            logger.warning(f"No NGO causes found for remedy: {request.remedy_item}")
            # Return empty list instead of error to allow graceful handling
            return RemedyToCausesResponse(
                remedy_item=request.remedy_item,
                ngo_causes=[]
            )
        
        logger.info(f"Converted remedy '{request.remedy_item}' to causes: {ngo_causes}")
        
        return RemedyToCausesResponse(
            remedy_item=request.remedy_item,
            ngo_causes=ngo_causes
        )
        
    except Exception as e:
        logger.error(f"Error converting remedy to causes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to convert remedy to causes"
        )


@dasha_router.post("/remedy-to-tags", response_model=RemedyToTagsResponse, deprecated=True)
async def convert_remedy_to_tags(
    request: RemedyToTagsRequest,
    db: Session = Depends(get_db)
):
    """
    Deprecated: Use /remedy-to-causes instead.
    
    This endpoint is maintained for backward compatibility but will be removed in a future version.
    The "tags" are actually "causes" - use the new endpoint for clearer terminology.
    
    This endpoint:
    - Takes a remedy item name (e.g., 'books', 'channa dal', 'wheelchair')
    - Returns matching NGO tags (actually causes)
    - Used to find NGOs that can fulfill the remedy
    
    Flow:
    1. User has Jupiter dasha → System recommends remedies (channa dal, books)
    2. User selects remedy → Call this endpoint to get NGO tags
    3. Use tags to search NGOs → GET /search/ngos?causes=Children_education
    
    This endpoint does not require authentication.
    
    Args:
        remedy_item: Remedy item name
    
    Returns:
        NGO tags (actually causes) that match the remedy item
    """
    try:
        # Call the new endpoint internally
        result = await convert_remedy_to_causes(
            RemedyToCausesRequest(remedy_item=request.remedy_item),
            db
        )
        
        # Convert response format
        return RemedyToTagsResponse(
            remedy_item=result.remedy_item,
            ngo_tags=result.ngo_causes
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error converting remedy to tags: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to convert remedy to tags"
        )


# ============================================================================
# Dasha Override Endpoints (BR-3)
# ============================================================================

@router.post("/dasha/override", response_model=DashaOverrideResponse, status_code=status.HTTP_200_OK)
@trace_execution
async def override_dasha(
    override_request: DashaOverrideRequest,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Manually override calculated dasha periods.
    
    This endpoint:
    - Allows donor to manually set Antardasha (required) and Mahadasha (optional)
    - Sets dasha_source = 'manual_override'
    - Clears calculated dates (mahadasha_start, antardasha_start)
    - Updates recommendations based on overridden dasha
    
    Requirements: BR-3.2, BR-3.3, BR-3.4
    
    Args:
        antardasha_planet: Required planet for Antardasha
        mahadasha_planet: Optional planet for Mahadasha
    
    Returns:
        Updated dasha information with override confirmation
    """
    try:
        # Get donor
        donor = db.query(Donor).filter(Donor.id == current_user.user_id).first()
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Update dasha with manual override
        donor.current_antardasha = override_request.antardasha_planet
        donor.current_mahadasha = override_request.mahadasha_planet
        donor.dasha_source = 'manual_override'
        
        # Clear calculated dates as per BR-3.3
        donor.mahadasha_start_date = None
        donor.antardasha_start_date = None
        donor.mahadasha_end_date = None
        donor.antardasha_end_date = None
        donor.dasha_last_calculated = None
        
        # Commit changes
        try:
            db.commit()
            db.refresh(donor)
            logger.info(f"Dasha overridden for donor {current_user.user_id}: Mahadasha={donor.current_mahadasha}, Antardasha={donor.current_antardasha}")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to override dasha: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to override dasha"
            )
        
        # Regenerate recommendations based on overridden dasha
        try:
            vedic_service = VedicAstrologyService()
            dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
            planetary_service = PlanetaryMappingService(db=db)
            recommendation_service = RemedyRecommendationService(
                db=db,
                dasha_calculation_service=dasha_service,
                planetary_mapping_service=planetary_service
            )
            
            logger.info(f"Regenerating recommendations after dasha override for donor {current_user.user_id}")
            recommendations = recommendation_service.generate_recommendations(
                donor_id=current_user.user_id,
                force_regenerate=True
            )
            logger.info(f"Generated {len(recommendations)} new recommendations after override")
            
        except Exception as rec_error:
            logger.error(f"Failed to regenerate recommendations after override: {str(rec_error)}", exc_info=True)
            # Don't fail the override operation
        
        return DashaOverrideResponse(
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            message="Dasha successfully overridden. Recommendations have been updated."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error overriding dasha: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to override dasha"
        )


@router.delete("/dasha/override", response_model=DashaOverrideResponse, status_code=status.HTTP_200_OK)
@trace_execution
async def clear_dasha_override(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Clear manual dasha override and recalculate from birth details.
    
    This endpoint:
    - Clears manual override
    - Recalculates dasha from birth details
    - Sets dasha_source = 'calculated'
    - Updates recommendations based on recalculated dasha
    
    Requirements: BR-3.5
    
    Returns:
        Recalculated dasha information
    """
    try:
        # Get donor
        donor = db.query(Donor).filter(Donor.id == current_user.user_id).first()
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Check if donor has birth details for recalculation
        if not donor.can_calculate_dasha():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot recalculate dasha: birth details incomplete. Please provide date of birth, time of birth, and place of birth."
            )
        
        # Recalculate dasha
        vedic_service = VedicAstrologyService()
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        
        try:
            dasha_periods = dasha_service.calculate_and_store_dasha(current_user.user_id)
            
            # Update dasha_source to 'calculated'
            donor.dasha_source = 'calculated'
            db.commit()
            db.refresh(donor)
            
            logger.info(f"Dasha override cleared for donor {current_user.user_id}, recalculated: Mahadasha={donor.current_mahadasha}, Antardasha={donor.current_antardasha}")
            
        except DashaCalculationError as e:
            logger.error(f"Failed to recalculate dasha: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to recalculate dasha: {str(e)}"
            )
        
        # Regenerate recommendations based on recalculated dasha
        try:
            planetary_service = PlanetaryMappingService(db=db)
            recommendation_service = RemedyRecommendationService(
                db=db,
                dasha_calculation_service=dasha_service,
                planetary_mapping_service=planetary_service
            )
            
            logger.info(f"Regenerating recommendations after clearing override for donor {current_user.user_id}")
            recommendations = recommendation_service.generate_recommendations(
                donor_id=current_user.user_id,
                force_regenerate=True
            )
            logger.info(f"Generated {len(recommendations)} new recommendations after recalculation")
            
        except Exception as rec_error:
            logger.error(f"Failed to regenerate recommendations after clearing override: {str(rec_error)}", exc_info=True)
            # Don't fail the clear operation
        
        return DashaOverrideResponse(
            current_mahadasha=donor.current_mahadasha,
            current_antardasha=donor.current_antardasha,
            dasha_source=donor.dasha_source,
            message="Dasha override cleared. Dasha has been recalculated from birth details and recommendations updated."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error clearing dasha override: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear dasha override"
        )



