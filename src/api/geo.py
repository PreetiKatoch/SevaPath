"""Place-search API for birth-place autocomplete.

Proxies Nominatim (the same geocoder DashaCalculationService uses to resolve a
single place to coordinates) so the client never has to call it directly --
that would violate Nominatim's usage policy (requires a real, identifying
User-Agent, which browsers block JS from setting) and would leak the geocoding
provider choice into the client.
"""
import logging
from typing import List

from fastapi import APIRouter, Query
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim
from pydantic import BaseModel, Field

from src.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/geo", tags=["Geocoding"])

_geocoder = Nominatim(user_agent=settings.geocoding_user_agent, timeout=5)


class PlaceSuggestion(BaseModel):
    display_name: str = Field(..., description="Full human-readable place name")
    latitude: float
    longitude: float


@router.get("/search-places", response_model=List[PlaceSuggestion])
async def search_places(q: str = Query(..., min_length=3, max_length=200)):
    """
    Returns up to 5 place matches for the given query, for autocomplete on
    birth-place fields. Nothing is persisted -- purely a search passthrough.
    """
    try:
        results = _geocoder.geocode(q, exactly_one=False, limit=5, addressdetails=False)
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        logger.warning(f"Place search failed for '{q}': {e}")
        return []

    if not results:
        return []

    return [
        PlaceSuggestion(display_name=r.address, latitude=r.latitude, longitude=r.longitude)
        for r in results
    ]
