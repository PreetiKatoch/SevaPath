"""Remedy Management Service for Admin Portal"""
import uuid
import logging
from typing import Optional, List, Dict, Any
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.models.remedy import Remedy
from src.services.audit_service import AuditService

logger = logging.getLogger(__name__)

# Valid Navagraha planets
VALID_PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']


class RemedyService:
    """
    Service for managing remedy CRUD operations
    Requirements: BR-1.2
    """
    
    def __init__(self, db: Session):
        """
        Initialize the remedy service with database session
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.audit_service = AuditService(db)
    
    def create_remedy(
        self,
        planet: str,
        item: str,
        quantity: str,
        unit: str,
        base_price_inr: Decimal,
        priority: int,
        created_by: str,
        recipient_type: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Remedy:
        """
        Create a new remedy
        
        Args:
            planet: Planet name (must be one of 9 Navagraha)
            item: Remedy item name
            quantity: Quantity as string
            unit: Unit of measurement
            base_price_inr: Base price in INR (must be > 0)
            priority: Priority (1-99)
            created_by: Admin user ID creating the remedy
            recipient_type: Optional recipient type (e.g., "widows", "women", "children")
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Returns:
            Created Remedy instance
        
        Raises:
            ValueError: If validation fails
        
        Requirements: BR-1.2, BR-1.9
        """
        # Validate planet
        if planet not in VALID_PLANETS:
            raise ValueError(f"Planet must be one of: {', '.join(VALID_PLANETS)}")
        
        # Validate base_price_inr
        if base_price_inr <= 0:
            raise ValueError("base_price_inr must be greater than 0")
        
        # Validate priority
        if priority < 1 or priority > 99:
            raise ValueError("priority must be between 1 and 99")
        
        # Check for duplicate (planet, item, quantity, unit)
        existing = self.db.query(Remedy).filter(
            and_(
                Remedy.planet == planet,
                Remedy.item == item,
                Remedy.quantity == quantity,
                Remedy.unit == unit
            )
        ).first()
        
        if existing:
            raise ValueError(
                f"Remedy already exists: {planet} - {item} ({quantity} {unit})"
            )
        
        # Create remedy
        remedy = Remedy(
            id=str(uuid.uuid4()),
            planet=planet,
            item=item,
            quantity=quantity,
            unit=unit,
            recipient_type=recipient_type,
            base_price_inr=base_price_inr,
            priority=priority,
            is_active=True,
            created_by=created_by
        )
        
        self.db.add(remedy)
        self.db.commit()
        self.db.refresh(remedy)
        
        # Log action
        self.audit_service.log_action(
            admin_id=created_by,
            action='create',
            entity_type='remedy',
            entity_id=remedy.id,
            new_value=remedy.to_dict(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Remedy created: {remedy.id} - {planet} - {item}")
        
        return remedy
    
    def get_remedies(
        self,
        planet: Optional[str] = None,
        is_active: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Remedy]:
        """
        Get remedies with optional filters
        
        Args:
            planet: Filter by planet name
            is_active: Filter by active status
            limit: Maximum number of results (default: 100)
            offset: Number of results to skip (default: 0)
        
        Returns:
            List of Remedy instances
        
        Requirements: BR-1.2
        """
        query = self.db.query(Remedy)
        
        # Apply filters
        if planet:
            query = query.filter(Remedy.planet == planet)
        
        if is_active is not None:
            query = query.filter(Remedy.is_active == is_active)
        
        # Order by priority, then created_at
        query = query.order_by(Remedy.priority, Remedy.created_at.desc())
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        results = query.all()
        
        logger.info(f"Remedies queried: planet={planet}, is_active={is_active}, results={len(results)}")
        
        return results
    
    def get_remedy_by_id(self, remedy_id: str) -> Optional[Remedy]:
        """
        Get a remedy by ID
        
        Args:
            remedy_id: Remedy ID
        
        Returns:
            Remedy instance or None if not found
        """
        return self.db.query(Remedy).filter(Remedy.id == remedy_id).first()
    
    def update_remedy(
        self,
        remedy_id: str,
        updates: Dict[str, Any],
        updated_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Remedy:
        """
        Update a remedy
        
        Args:
            remedy_id: Remedy ID
            updates: Dictionary of fields to update
            updated_by: Admin user ID performing the update
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Returns:
            Updated Remedy instance
        
        Raises:
            ValueError: If remedy not found or validation fails
        
        Requirements: BR-1.2, BR-1.9
        """
        remedy = self.get_remedy_by_id(remedy_id)
        
        if not remedy:
            raise ValueError(f"Remedy not found: {remedy_id}")
        
        # Store old values for audit
        old_value = remedy.to_dict()
        
        # Validate updates
        if 'planet' in updates:
            if updates['planet'] not in VALID_PLANETS:
                raise ValueError(f"Planet must be one of: {', '.join(VALID_PLANETS)}")
        
        if 'base_price_inr' in updates:
            if Decimal(str(updates['base_price_inr'])) <= 0:
                raise ValueError("base_price_inr must be greater than 0")
        
        if 'priority' in updates:
            if updates['priority'] < 1 or updates['priority'] > 99:
                raise ValueError("priority must be between 1 and 99")
        
        # Check for duplicate if updating unique fields
        if any(k in updates for k in ['planet', 'item', 'quantity', 'unit']):
            planet = updates.get('planet', remedy.planet)
            item = updates.get('item', remedy.item)
            quantity = updates.get('quantity', remedy.quantity)
            unit = updates.get('unit', remedy.unit)
            
            existing = self.db.query(Remedy).filter(
                and_(
                    Remedy.planet == planet,
                    Remedy.item == item,
                    Remedy.quantity == quantity,
                    Remedy.unit == unit,
                    Remedy.id != remedy_id
                )
            ).first()
            
            if existing:
                raise ValueError(
                    f"Remedy already exists: {planet} - {item} ({quantity} {unit})"
                )
        
        # Apply updates
        for key, value in updates.items():
            if hasattr(remedy, key):
                setattr(remedy, key, value)
        
        self.db.commit()
        self.db.refresh(remedy)
        
        # Log action
        self.audit_service.log_action(
            admin_id=updated_by,
            action='update',
            entity_type='remedy',
            entity_id=remedy.id,
            old_value=old_value,
            new_value=remedy.to_dict(),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Remedy updated: {remedy.id}")
        
        return remedy
    
    def delete_remedy(
        self,
        remedy_id: str,
        deleted_by: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """
        Soft delete a remedy (set is_active = False)
        
        Args:
            remedy_id: Remedy ID
            deleted_by: Admin user ID performing the deletion
            ip_address: IP address of admin user
            user_agent: User agent string
        
        Raises:
            ValueError: If remedy not found
        
        Requirements: BR-1.2, BR-1.9
        """
        remedy = self.get_remedy_by_id(remedy_id)
        
        if not remedy:
            raise ValueError(f"Remedy not found: {remedy_id}")
        
        # Store old values for audit
        old_value = remedy.to_dict()
        
        # Soft delete
        remedy.is_active = False
        
        self.db.commit()
        
        # Log action
        self.audit_service.log_action(
            admin_id=deleted_by,
            action='delete',
            entity_type='remedy',
            entity_id=remedy.id,
            old_value=old_value,
            new_value={'is_active': False},
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        logger.info(f"Remedy deleted (soft): {remedy.id}")
    
    def get_remedies_for_planet(self, planet: str) -> List[Remedy]:
        """
        Get all active remedies for a specific planet
        
        Args:
            planet: Planet name
        
        Returns:
            List of active Remedy instances for the planet
        
        Requirements: BR-2.1
        """
        return self.get_remedies(planet=planet, is_active=True)
    
    def count_remedies(
        self,
        planet: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """
        Count remedies matching the given filters
        
        Args:
            planet: Filter by planet name
            is_active: Filter by active status
        
        Returns:
            Count of matching remedies
        """
        query = self.db.query(Remedy)
        
        if planet:
            query = query.filter(Remedy.planet == planet)
        
        if is_active is not None:
            query = query.filter(Remedy.is_active == is_active)
        
        count = query.count()
        
        logger.info(f"Remedies counted: planet={planet}, is_active={is_active}, count={count}")
        
        return count
