"""Planetary remedy mapping model for Vedic astrology"""
from sqlalchemy import Column, String, JSON
from src.database import Base
from src.models.base import TimestampMixin


class PlanetaryRemedyMapping(Base, TimestampMixin):
    """Planetary remedy mapping entity for storing planet-cause-remedy associations"""
    
    __tablename__ = "planetary_remedy_mappings"
    
    # Primary key
    id = Column(String(36), primary_key=True)
    
    # Planet name (unique)
    planet = Column(String(50), nullable=False, unique=True, index=True)
    
    # Associated causes (stored as JSON array)
    # Example: ["Education", "Child Welfare", "Religious"]
    associated_causes = Column(JSON, nullable=False)
    
    # Remedy items (stored as JSON array of objects)
    # Example: [{"name": "Yellow Channa Daal", "quantity": 5, "unit": "kg", "base_price_inr": 120}]
    remedy_items = Column(JSON, nullable=False)
    
    # Description of the planet and its effects
    description = Column(String(2000), nullable=True)
    
    def __repr__(self):
        return f"<PlanetaryRemedyMapping(id={self.id}, planet={self.planet})>"
