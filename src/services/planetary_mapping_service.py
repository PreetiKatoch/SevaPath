"""Planetary Mapping Service for Vedic Astrology feature"""
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from decimal import Decimal
import logging

from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from src.models.ngo import NGO
from src.schemas.vedic_astrology import (
    Planet, 
    RemedyItem
)

logger = logging.getLogger(__name__)


class PlanetaryMappingService:
    """
    Service for managing planetary remedy mappings and NGO dasha tags
    Requirements: 8.1, 8.2, 10.1-10.5, 11.2-11.3
    """
    
    # Sanskrit names for the nine planets (Navagraha)
    SANSKRIT_NAMES = {
        'Sun': 'Surya',
        'Moon': 'Chandra',
        'Mars': 'Mangala',
        'Mercury': 'Budha',
        'Jupiter': 'Brihaspati',
        'Venus': 'Shukra',
        'Saturn': 'Shani',
        'Rahu': 'Rahu',
        'Ketu': 'Ketu'
    }
    
    # Valid planet names
    VALID_PLANETS = list(SANSKRIT_NAMES.keys())
    
    def __init__(self, db: Session):
        """
        Initialize the service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self._mapping_cache: Optional[Dict[str, PlanetaryRemedyMapping]] = None
    
    def _load_mappings_cache(self) -> Dict[str, PlanetaryRemedyMapping]:
        """
        Load planetary mappings from database and cache them
        Requirements: 8.1, 8.2
        
        Returns:
            Dictionary mapping planet names to PlanetaryRemedyMapping objects
        """
        if self._mapping_cache is None:
            mappings = self.db.query(PlanetaryRemedyMapping).all()
            self._mapping_cache = {mapping.planet: mapping for mapping in mappings}
        
        return self._mapping_cache
    
    def _invalidate_cache(self):
        """Invalidate the mapping cache"""
        self._mapping_cache = None
    
    def get_causes_for_planet(self, planet: str) -> List[str]:
        """
        Get associated causes for a specific planet
        Requirements: 3.2, 8.2
        
        Args:
            planet: Planet name (e.g., 'Jupiter', 'Venus')
        
        Returns:
            List of associated cause categories
        
        Raises:
            ValueError: If planet is not valid
        """
        if planet not in self.VALID_PLANETS:
            raise ValueError(f"Invalid planet: {planet}. Must be one of {self.VALID_PLANETS}")
        
        mappings = self._load_mappings_cache()
        
        if planet not in mappings:
            return []
        
        return mappings[planet].associated_causes or []
    
    def get_remedy_items_for_planet(self, planet: str) -> List[RemedyItem]:
        """
        Get remedy items for a specific planet
        Requirements: 3.3, 3.4
        
        Args:
            planet: Planet name (e.g., 'Jupiter', 'Venus')
        
        Returns:
            List of RemedyItem objects with calculated equivalent amounts
        
        Raises:
            ValueError: If planet is not valid
        """
        if planet not in self.VALID_PLANETS:
            raise ValueError(f"Invalid planet: {planet}. Must be one of {self.VALID_PLANETS}")
        
        mappings = self._load_mappings_cache()
        
        if planet not in mappings:
            return []
        
        remedy_items_data = mappings[planet].remedy_items or []
        remedy_items = []
        
        for item_data in remedy_items_data:
            # Calculate equivalent amount
            quantity = Decimal(str(item_data.get('quantity', 0)))
            base_price = Decimal(str(item_data.get('base_price_inr', 0)))
            equivalent_amount = quantity * base_price
            
            remedy_item = RemedyItem(
                name=item_data.get('name', ''),
                quantity=float(quantity),
                unit=item_data.get('unit', ''),
                base_price_inr=base_price,
                equivalent_amount=equivalent_amount
            )
            remedy_items.append(remedy_item)
        
        return remedy_items
    
    def get_all_planets(self) -> List[Planet]:
        """
        Get all nine planets with descriptions and associated information
        Requirements: 11.2
        
        Returns:
            List of Planet objects with complete information
        """
        mappings = self._load_mappings_cache()
        planets = []
        
        for planet_name in self.VALID_PLANETS:
            sanskrit_name = self.SANSKRIT_NAMES.get(planet_name, planet_name)
            
            if planet_name in mappings:
                mapping = mappings[planet_name]
                description = mapping.description or f"{planet_name} ({sanskrit_name})"
                associated_causes = mapping.associated_causes or []
                remedy_items = self.get_remedy_items_for_planet(planet_name)
            else:
                description = f"{planet_name} ({sanskrit_name})"
                associated_causes = []
                remedy_items = []
            
            planet = Planet(
                name=planet_name,
                sanskrit_name=sanskrit_name,
                description=description,
                associated_causes=associated_causes,
                remedy_items=remedy_items
            )
            planets.append(planet)
        
        return planets


# Note: This service requires a database session, so we don't create a singleton instance here.
# Instead, instantiate it with a database session when needed:
# planetary_mapping_service = PlanetaryMappingService(db)
