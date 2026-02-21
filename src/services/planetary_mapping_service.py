"""Planetary Mapping Service for Vedic Astrology feature"""
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import and_
from decimal import Decimal
import uuid
import logging

from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from src.models.ngo_dasha_tag import NGODashaTag
from src.models.ngo import NGO
from src.schemas.vedic_astrology import (
    Planet, 
    RemedyItem, 
    NGODashaTagRequest,
    NGODashaTagResponse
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
    
    # Remedy item to NGO causes mapping
    # This maps remedy items to NGO causes for searching NGOs
    REMEDY_TO_CAUSES_MAPPING = {
        # Jupiter remedies
        'yellow chana dal': ['Children_education', 'Children_nutrition'],
        'chana dal': ['Children_education', 'Children_nutrition'],
        'channa dal': ['Children_education', 'Children_nutrition'],
        'turmeric': ['Children_education', 'Children_nutrition'],
        'bananas': ['Children_nutrition'],
        'books': ['Children_education'],
        
        # Sun remedies
        'wheat': ['Orphanage'],
        'jaggery': ['Orphanage'],
        'copper vessel': ['Temple_trust'],
        'red cloth': ['Temple_trust'],
        
        # Moon remedies
        'rice': ['Old_age_home'],
        'milk': [ 'Animal_care'],
        'white sweets': ['Old_age_home'],
        'water pot': ['Old_age_home'],
        'cow': ['Cow_care', 'Animal_care'],
        'dog': ['Stray_dogs', 'Animal_care'],
        
        # Mars remedies
        'red lentils': ['Orphanage'],
        'masoor': ['Orphanage'],
        'tools': ['Skill_development'],
        'hammer': ['Skill_development'],
        'brown dog': ['Animal_care'],
        
        # Mercury remedies
        'stationery': ['Children_education'],
        'birds': ['Bird_care'],
        'moong dal': ['Temple_trust', 'Bird_care'],
        'grains': ['Temple_trust', 'Bird_care'],
        
        # Venus remedies
        'white clothes': ['Women_skill'],
        'stitching': ['Women_skill'],
        'perfume': ['Women_skill'],
        'peda': ['Cow_care'],
        'roti': ['Cow_care', 'Stray_dogs'],
        
        # Saturn remedies
        'black sesame': ['Old_age_home'],
        'mustard oil': ['Old_age_home'],
        'footwear': ['Disability'],
        'blankets': ['Old_age_home', 'Disability'],
        'wheelchair': ['Disability'],
        'walking sticks': ['Disability'],
        'hearing aids': ['Disability'],
        'prosthetics': ['Disability'],
        'audio books': ['Disability'],
        'braille books': ['Disability'],
        'physiotherapy': ['Disability'],
        'black dog': ['Stray_dogs'],
        
        # Rahu remedies
        'black gram': ['Orphanage'],
        'urad': ['Orphanage'],
        'coconut': ['Temple_trust'],
        'electronics recycling': ['Skill_development'],
        'waste management': ['Sanitation', 'Skill_development'],
        
        # Ketu remedies
        'mixed grains': ['Old_age_home', 'Animal_care'],
        'brown blankets': ['Old_age_home'],
        'spiritual books': ['Old_age_home'],
        'mixed color dogs': ['Stray_dogs'],
    }
    
    # Backward compatibility: Keep old name as alias
    REMEDY_TO_TAG_MAPPING = REMEDY_TO_CAUSES_MAPPING
    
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
    
    def tag_ngo_with_dasha(
        self, 
        ngo_id: str, 
        planet: str, 
        remedy_types: List[str]
    ) -> NGODashaTagResponse:
        """
        Create or update NGO dasha tag
        Requirements: 10.1, 10.2
        
        Args:
            ngo_id: NGO identifier
            planet: Planet name (e.g., 'Jupiter', 'Venus')
            remedy_types: List of remedy types supported
        
        Returns:
            NGODashaTagResponse with created/updated tag
        
        Raises:
            ValueError: If planet is not valid or NGO doesn't exist
        """
        # Validate planet
        if planet not in self.VALID_PLANETS:
            raise ValueError(f"Invalid planet: {planet}. Must be one of {self.VALID_PLANETS}")
        
        # Validate NGO exists
        ngo = self.db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise ValueError(f"NGO with id {ngo_id} not found")
        
        # Check if tag already exists for this NGO and planet
        existing_tag = self.db.query(NGODashaTag).filter(
            and_(
                NGODashaTag.ngo_id == ngo_id,
                NGODashaTag.planet == planet
            )
        ).first()
        
        if existing_tag:
            # Update existing tag
            existing_tag.remedy_types = remedy_types
            self.db.commit()
            self.db.refresh(existing_tag)
            
            return NGODashaTagResponse(
                id=existing_tag.id,
                ngo_id=existing_tag.ngo_id,
                planet=existing_tag.planet,
                remedy_types=existing_tag.remedy_types,
                created_at=existing_tag.created_at
            )
        else:
            # Create new tag
            new_tag = NGODashaTag(
                id=str(uuid.uuid4()),
                ngo_id=ngo_id,
                planet=planet,
                remedy_types=remedy_types
            )
            
            self.db.add(new_tag)
            self.db.commit()
            self.db.refresh(new_tag)
            
            return NGODashaTagResponse(
                id=new_tag.id,
                ngo_id=new_tag.ngo_id,
                planet=new_tag.planet,
                remedy_types=new_tag.remedy_types,
                created_at=new_tag.created_at
            )
    
    def search_ngos_by_dasha(
        self, 
        planet: str, 
        remedy_type: Optional[str] = None
    ) -> List[NGO]:
        """
        Search NGOs by dasha planet and optional remedy type
        Requirements: 10.4, 11.3
        
        Args:
            planet: Planet name to filter by
            remedy_type: Optional remedy type to filter by
        
        Returns:
            List of NGO objects matching the criteria
        
        Raises:
            ValueError: If planet is not valid
        """
        # Validate planet
        if planet not in self.VALID_PLANETS:
            raise ValueError(f"Invalid planet: {planet}. Must be one of {self.VALID_PLANETS}")
        
        # Query NGO dasha tags
        query = self.db.query(NGO).join(
            NGODashaTag,
            NGO.id == NGODashaTag.ngo_id
        ).filter(
            NGODashaTag.planet == planet
        )
        
        # Filter by remedy type if provided
        if remedy_type:
            # Filter NGOs where remedy_types JSON array contains the remedy_type
            # This requires JSON operations which vary by database
            # For PostgreSQL, we can use JSON operators
            # For SQLite, we need to fetch and filter in Python
            tags = self.db.query(NGODashaTag).filter(
                NGODashaTag.planet == planet
            ).all()
            
            matching_ngo_ids = []
            for tag in tags:
                if remedy_type in (tag.remedy_types or []):
                    matching_ngo_ids.append(tag.ngo_id)
            
            if matching_ngo_ids:
                query = query.filter(NGO.id.in_(matching_ngo_ids))
            else:
                return []
        
        # Only return approved and active NGOs
        query = query.filter(
            NGO.status == 'approved',
            NGO.is_active == True
        )
        
        return query.all()
    
    def get_ngo_causes_for_remedy(self, remedy_item: str) -> List[str]:
        """
        Convert remedy item to NGO causes for searching.
        
        This method maps traditional Vedic remedy items to NGO cause categories,
        enabling donors to find NGOs that can fulfill their remedy through donations.
        
        Args:
            remedy_item: Remedy item name (e.g., 'books', 'channa dal', 'wheelchair')
        
        Returns:
            List of NGO causes that match the remedy item
        
        Example:
            get_ngo_causes_for_remedy('books') -> ['Children_education']
            get_ngo_causes_for_remedy('channa dal') -> ['Children_education', 'Children_nutrition']
            get_ngo_causes_for_remedy('wheelchair') -> ['Disability']
        """
        remedy_lower = remedy_item.lower().strip()
        
        # Direct match
        if remedy_lower in self.REMEDY_TO_CAUSES_MAPPING:
            return self.REMEDY_TO_CAUSES_MAPPING[remedy_lower]
        
        # Partial match - check if remedy contains any key
        matching_causes = set()
        for key, causes in self.REMEDY_TO_CAUSES_MAPPING.items():
            if key in remedy_lower or remedy_lower in key:
                matching_causes.update(causes)
        
        return list(matching_causes) if matching_causes else []
    
    def get_ngo_tags_for_remedy(self, remedy_item: str) -> List[str]:
        """
        Deprecated: Use get_ngo_causes_for_remedy() instead.
        
        This method is maintained for backward compatibility but will be removed
        in a future version. The "tags" are actually "causes" - use the new method
        for clearer terminology.
        
        Args:
            remedy_item: Remedy item name
        
        Returns:
            List of NGO causes (previously called "tags")
        """
        logger.warning(
            f"get_ngo_tags_for_remedy() is deprecated. Use get_ngo_causes_for_remedy() instead. "
            f"Called with remedy_item='{remedy_item}'"
        )
        return self.get_ngo_causes_for_remedy(remedy_item)



# Note: This service requires a database session, so we don't create a singleton instance here.
# Instead, instantiate it with a database session when needed:
# planetary_mapping_service = PlanetaryMappingService(db)
