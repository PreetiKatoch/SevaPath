"""
Remedy Recommendation Service for generating personalized dasha-based donation recommendations.

This service orchestrates:
- Generating recommendations based on donor's current dasha
- Calculating equivalent amounts for remedy items
- Finding matching NGOs for recommendations
- Managing recommendation lifecycle (expiry, archival)
- Calculating auspicious dates for donations

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 7.2, 9.1, 9.2, 9.3, 9.4, 10.5
"""
import logging
from datetime import datetime, timedelta, date
from typing import List, Optional
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import uuid

from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel
from src.models.ngo import NGO
from src.models.donor import Donor
from src.services.dasha_calculation_service import DashaCalculationService, DashaCalculationError
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.schemas.vedic_astrology import (
    DashaRecommendation,
    RemedyItem,
    RecommendationList
)
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class RemedyRecommendationError(Exception):
    """Custom exception for remedy recommendation errors"""
    pass


class RemedyRecommendationService:
    """
    Service for generating and managing dasha-based donation recommendations.
    
    This service handles:
    - Generating personalized recommendations based on dasha periods
    - Calculating equivalent amounts for remedy items
    - Finding matching NGOs for recommendations
    - Managing recommendation expiry and archival
    - Calculating auspicious dates for donations
    
    Requirements: 3.1
    """
    
    def __init__(
        self,
        db: Session,
        dasha_calculation_service: Optional[DashaCalculationService] = None,
        planetary_mapping_service: Optional[PlanetaryMappingService] = None
    ):
        """
        Initialize the Remedy Recommendation Service.
        
        Args:
            db: Database session
            dasha_calculation_service: Optional DashaCalculationService instance
            planetary_mapping_service: Optional PlanetaryMappingService instance
        """
        self.db = db
        self.dasha_calculation_service = dasha_calculation_service or DashaCalculationService(db)
        self.planetary_mapping_service = planetary_mapping_service or PlanetaryMappingService(db)
        
        logger.info("RemedyRecommendationService initialized")

    @trace_execution
    def calculate_equivalent_amount(self, remedy_item: RemedyItem) -> Decimal:
        """
        Calculate the equivalent donation amount for a remedy item.
        
        This method:
        1. Gets base price from remedy item
        2. Multiplies by quantity
        3. Applies any price adjustments (currently none)
        4. Returns Decimal amount
        
        Requirements: 3.3, 3.4
        
        Args:
            remedy_item: RemedyItem with quantity and base price
            
        Returns:
            Decimal amount representing the equivalent donation
            
        Raises:
            RemedyRecommendationError: If calculation fails or result is invalid
        """
        try:
            # Get base price and quantity
            base_price = Decimal(str(remedy_item.base_price_inr))
            quantity = Decimal(str(remedy_item.quantity))
            
            # Validate inputs are positive
            if base_price <= 0:
                raise RemedyRecommendationError(
                    f"Base price must be positive, got {base_price}"
                )
            if quantity <= 0:
                raise RemedyRecommendationError(
                    f"Quantity must be positive, got {quantity}"
                )
            
            # Calculate equivalent amount
            equivalent_amount = quantity * base_price
            
            # Apply any price adjustments (currently none, but placeholder for future)
            # For example: seasonal adjustments, regional pricing, etc.
            
            # Validate result is positive
            if equivalent_amount <= 0:
                raise RemedyRecommendationError(
                    f"Calculated equivalent amount must be positive, got {equivalent_amount}"
                )
            
            logger.debug(
                f"Calculated equivalent amount: {quantity} {remedy_item.unit} "
                f"× ₹{base_price} = ₹{equivalent_amount}"
            )
            
            return equivalent_amount
            
        except (ValueError, TypeError) as e:
            logger.error(f"Error calculating equivalent amount: {str(e)}")
            raise RemedyRecommendationError(f"Failed to calculate equivalent amount: {str(e)}")

    @trace_execution
    def find_matching_ngos(
        self,
        planet: str,
        causes: List[str],
        limit: int = 10
    ) -> List[NGO]:
        """
        Find NGOs matching the dasha planet and associated causes.
        
        This method:
        1. Gets causes for planet
        2. Searches NGOs by causes
        3. Prioritizes NGOs with matching dasha tags
        4. Returns ranked list
        
        Requirements: 3.2, 10.5
        
        Args:
            planet: Planet name (e.g., 'Jupiter', 'Venus')
            causes: List of cause categories to match
            limit: Maximum number of NGOs to return
            
        Returns:
            List of NGO objects, prioritized by dasha tag match
            
        Raises:
            RemedyRecommendationError: If search fails
        """
        try:
            # First, get NGOs with matching dasha tags (highest priority)
            ngos_with_dasha_tags = self.planetary_mapping_service.search_ngos_by_dasha(planet)
            ngo_ids_with_tags = {ngo.id for ngo in ngos_with_dasha_tags}
            
            # Then, search for NGOs by causes
            # NGOs must be approved and active
            query = self.db.query(NGO).filter(
                NGO.status == 'approved',
                NGO.is_active == True
            )
            
            # Filter by causes if provided
            if causes:
                # NGO.causes is a JSON array, we need to check if any cause matches
                # For SQLite/PostgreSQL compatibility, we'll fetch and filter in Python
                all_ngos = query.all()
                
                matching_ngos = []
                for ngo in all_ngos:
                    ngo_causes = ngo.causes or []
                    # Check if any of the NGO's causes match the requested causes
                    if any(cause in ngo_causes for cause in causes):
                        matching_ngos.append(ngo)
            else:
                matching_ngos = query.all()
            
            # Prioritize NGOs with dasha tags
            # Sort: NGOs with dasha tags first, then others
            prioritized_ngos = []
            
            # Add NGOs with dasha tags first
            for ngo in matching_ngos:
                if ngo.id in ngo_ids_with_tags:
                    prioritized_ngos.append(ngo)
            
            # Add remaining NGOs
            for ngo in matching_ngos:
                if ngo.id not in ngo_ids_with_tags:
                    prioritized_ngos.append(ngo)
            
            # Limit results
            result = prioritized_ngos[:limit]
            
            logger.info(
                f"Found {len(result)} matching NGOs for planet {planet} "
                f"({len([n for n in result if n.id in ngo_ids_with_tags])} with dasha tags)"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error finding matching NGOs: {str(e)}")
            raise RemedyRecommendationError(f"Failed to find matching NGOs: {str(e)}")

    
    def calculate_auspicious_dates(
        self,
        mahadasha_planet: str,
        antardasha_planet: str,
        count: int = 5
    ) -> List[date]:
        """
        Calculate auspicious dates for donations based on planetary periods.
        
        This method calculates favorable dates based on:
        - Planetary transits
        - Day of the week associated with planets
        - Hindu calendar considerations
        
        Requirements: 9.1, 9.2, 9.3, 9.4
        
        Args:
            mahadasha_planet: Current Mahadasha planet
            antardasha_planet: Current Antardasha planet
            count: Number of auspicious dates to return (default 5)
            
        Returns:
            List of auspicious dates (Gregorian calendar)
            
        Note:
            This is a simplified implementation. A full implementation would:
            - Use actual planetary transit calculations
            - Consider Hindu calendar (Panchang) data
            - Account for Nakshatra, Tithi, and other factors
            - Integrate with a Panchang API or library
        """
        # Mapping of planets to their favorable days of the week
        # Based on traditional Vedic astrology
        planet_days = {
            'Sun': 0,      # Sunday
            'Moon': 1,     # Monday
            'Mars': 2,     # Tuesday
            'Mercury': 3,  # Wednesday
            'Jupiter': 4,  # Thursday
            'Venus': 5,    # Friday
            'Saturn': 6,   # Saturday
            'Rahu': 6,     # Saturday (associated with Saturn)
            'Ketu': 2      # Tuesday (associated with Mars)
        }
        
        auspicious_dates = []
        current_date = date.today()
        
        # Get favorable days for both Mahadasha and Antardasha
        # Prioritize Antardasha planet's day
        primary_day = planet_days.get(antardasha_planet)
        secondary_day = planet_days.get(mahadasha_planet)
        
        # Find next occurrences of favorable days
        days_checked = 0
        max_days_to_check = 90  # Look ahead 3 months
        
        while len(auspicious_dates) < count and days_checked < max_days_to_check:
            check_date = current_date + timedelta(days=days_checked)
            day_of_week = check_date.weekday()
            
            # Monday is 0 in Python, but we use Sunday as 0
            # Convert: Python's Monday(0) -> Our Sunday(0) mapping
            adjusted_day = (day_of_week + 1) % 7
            
            # Check if this day matches either planet's favorable day
            if adjusted_day == primary_day or adjusted_day == secondary_day:
                # Additional filters could be added here:
                # - Avoid inauspicious dates (eclipses, etc.)
                # - Check Hindu calendar for Tithi
                # - Verify planetary positions
                
                auspicious_dates.append(check_date)
            
            days_checked += 1
        
        logger.debug(
            f"Calculated {len(auspicious_dates)} auspicious dates for "
            f"Mahadasha={mahadasha_planet}, Antardasha={antardasha_planet}"
        )
        
        return auspicious_dates[:count]

    @trace_execution
    def expire_old_recommendations(
        self,
        donor_id: Optional[str] = None,
        expiry_days: int = 90
    ) -> int:
        """
        Mark recommendations older than expiry_days as inactive.
        
        This method:
        1. Finds recommendations older than expiry_days
        2. Marks them as inactive (is_active = False)
        3. Archives expired recommendations
        
        Requirements: 7.2
        
        Args:
            donor_id: Optional donor ID to expire recommendations for specific donor
                     If None, expires for all donors
            expiry_days: Number of days after which recommendations expire (default 90)
            
        Returns:
            Number of recommendations expired
            
        Raises:
            RemedyRecommendationError: If expiry operation fails
        """
        try:
            # Calculate expiry cutoff date
            cutoff_date = datetime.utcnow() - timedelta(days=expiry_days)
            
            # Build query for recommendations to expire
            query = self.db.query(DashaRecommendationModel).filter(
                DashaRecommendationModel.is_active == True,
                DashaRecommendationModel.created_at < cutoff_date
            )
            
            # Filter by donor if specified
            if donor_id:
                query = query.filter(DashaRecommendationModel.donor_id == donor_id)
            
            # Get recommendations to expire
            recommendations_to_expire = query.all()
            
            # Mark as inactive and set expiry date
            expired_count = 0
            for recommendation in recommendations_to_expire:
                recommendation.is_active = False
                recommendation.expires_at = datetime.utcnow()
                expired_count += 1
            
            # Commit changes
            if expired_count > 0:
                self.db.commit()
                logger.info(
                    f"Expired {expired_count} recommendations "
                    f"{'for donor ' + donor_id if donor_id else 'across all donors'}"
                )
            else:
                logger.debug("No recommendations to expire")
            
            return expired_count
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error expiring recommendations: {str(e)}")
            raise RemedyRecommendationError(f"Failed to expire recommendations: {str(e)}")

    @trace_execution
    def generate_recommendations(
        self,
        donor_id: str,
        force_regenerate: bool = False
    ) -> List[DashaRecommendation]:
        """
        Generate personalized donation recommendations based on donor's dasha.
        
        This method:
        1. Gets donor's current dasha
        2. Gets remedy items for Mahadasha and Antardasha
        3. Calculates equivalent amounts
        4. Finds matching NGOs
        5. Creates DashaRecommendation records
        6. Prioritizes Antardasha over Mahadasha
        
        Requirements: 3.1, 3.2, 3.3, 3.5, 3.6
        
        Args:
            donor_id: ID of the donor
            force_regenerate: If True, expire old recommendations and generate new ones
            
        Returns:
            List of DashaRecommendation objects
            
        Raises:
            RemedyRecommendationError: If generation fails
        """
        try:
            # Check if donor exists
            donor = self.db.query(Donor).filter(Donor.id == donor_id).first()
            if not donor:
                raise RemedyRecommendationError(f"Donor not found: {donor_id}")
            
            # If force_regenerate, expire old recommendations
            if force_regenerate:
                self.expire_old_recommendations(donor_id=donor_id, expiry_days=0)
            
            # Check if active recommendations already exist
            existing_recommendations = self.db.query(DashaRecommendationModel).filter(
                DashaRecommendationModel.donor_id == donor_id,
                DashaRecommendationModel.is_active == True
            ).all()
            
            if existing_recommendations and not force_regenerate:
                logger.info(f"Returning {len(existing_recommendations)} existing recommendations for donor {donor_id}")
                return self._convert_to_schema(existing_recommendations)
            
            # Get donor's current dasha
            try:
                dasha_periods = self.dasha_calculation_service.get_donor_dasha(donor_id)
            except DashaCalculationError as e:
                raise RemedyRecommendationError(f"Cannot generate recommendations: {str(e)}")
            
            mahadasha_planet = dasha_periods.mahadasha.planet
            antardasha_planet = dasha_periods.antardasha.planet
            
            logger.info(
                f"Generating recommendations for donor {donor_id}: "
                f"Mahadasha={mahadasha_planet}, Antardasha={antardasha_planet}"
            )
            
            # Generate recommendations for both Antardasha (priority 1) and Mahadasha (priority 2)
            recommendations = []
            
            # Antardasha recommendations (higher priority)
            antardasha_recommendations = self._generate_recommendations_for_planet(
                donor_id=donor_id,
                planet=antardasha_planet,
                is_antardasha=True,
                mahadasha_planet=mahadasha_planet,
                antardasha_planet=antardasha_planet,
                priority_base=1
            )
            recommendations.extend(antardasha_recommendations)
            
            # Mahadasha recommendations (lower priority)
            # Only generate if different from Antardasha
            if mahadasha_planet != antardasha_planet:
                mahadasha_recommendations = self._generate_recommendations_for_planet(
                    donor_id=donor_id,
                    planet=mahadasha_planet,
                    is_antardasha=False,
                    mahadasha_planet=mahadasha_planet,
                    antardasha_planet=antardasha_planet,
                    priority_base=10
                )
                recommendations.extend(mahadasha_recommendations)
            
            # Store recommendations in database
            for rec in recommendations:
                self.db.add(rec)
            
            self.db.commit()
            
            logger.info(f"Generated {len(recommendations)} recommendations for donor {donor_id}")
            
            # Convert to schema and return
            return self._convert_to_schema(recommendations)
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating recommendations: {str(e)}")
            raise RemedyRecommendationError(f"Failed to generate recommendations: {str(e)}")
    
    def _generate_recommendations_for_planet(
        self,
        donor_id: str,
        planet: str,
        is_antardasha: bool,
        mahadasha_planet: str,
        antardasha_planet: str,
        priority_base: int
    ) -> List[DashaRecommendationModel]:
        """
        Generate recommendations for a specific planet.
        
        Args:
            donor_id: Donor ID
            planet: Planet to generate recommendations for
            is_antardasha: Whether this is for Antardasha (vs Mahadasha)
            mahadasha_planet: Current Mahadasha planet
            antardasha_planet: Current Antardasha planet
            priority_base: Base priority value (lower is higher priority)
            
        Returns:
            List of DashaRecommendationModel objects (not yet committed)
        """
        recommendations = []
        
        # Get remedy items for this planet
        remedy_items = self.planetary_mapping_service.get_remedy_items_for_planet(planet)
        
        if not remedy_items:
            logger.warning(f"No remedy items found for planet {planet}")
            return recommendations
        
        # Get causes for this planet
        causes = self.planetary_mapping_service.get_causes_for_planet(planet)
        
        # Find matching NGOs
        matching_ngos = self.find_matching_ngos(planet, causes, limit=10)
        matching_ngo_ids = [ngo.id for ngo in matching_ngos]
        
        # Calculate auspicious dates
        auspicious_dates = self.calculate_auspicious_dates(
            mahadasha_planet=mahadasha_planet,
            antardasha_planet=antardasha_planet,
            count=5
        )
        
        # Create recommendations for each remedy item
        for idx, remedy_item in enumerate(remedy_items):
            # Calculate equivalent amount
            equivalent_amount = self.calculate_equivalent_amount(remedy_item)
            
            # Create description
            period_type = "Antardasha" if is_antardasha else "Mahadasha"
            description = (
                f"Donation recommendation for {planet} {period_type}. "
                f"Traditional remedy: {remedy_item.quantity} {remedy_item.unit} of {remedy_item.name}. "
                f"This donation can help mitigate negative influences and enhance positive effects "
                f"of {planet} in your current planetary period."
            )
            
            # Determine recommended cause (first cause if available)
            recommended_cause = causes[0] if causes else "General Charity"
            
            # Create recommendation model
            recommendation = DashaRecommendationModel(
                id=str(uuid.uuid4()),
                donor_id=donor_id,
                mahadasha_planet=mahadasha_planet,
                antardasha_planet=antardasha_planet if is_antardasha else None,
                remedy_item_name=remedy_item.name,
                remedy_item_quantity=str(remedy_item.quantity),
                remedy_item_unit=remedy_item.unit,
                equivalent_amount=float(equivalent_amount),
                currency="INR",
                recommended_cause=recommended_cause,
                description=description,
                auspicious_dates=[d.isoformat() for d in auspicious_dates],
                priority=priority_base + idx,
                is_active=True,
                expires_at=datetime.utcnow() + timedelta(days=90)
            )
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _convert_to_schema(
        self,
        recommendations: List[DashaRecommendationModel]
    ) -> List[DashaRecommendation]:
        """
        Convert database models to Pydantic schemas.
        
        Args:
            recommendations: List of DashaRecommendationModel objects
            
        Returns:
            List of DashaRecommendation schema objects
        """
        schema_recommendations = []
        
        for rec in recommendations:
            # Create RemedyItem
            remedy_item = RemedyItem(
                name=rec.remedy_item_name,
                quantity=float(rec.remedy_item_quantity) if rec.remedy_item_quantity else 0,
                unit=rec.remedy_item_unit or "",
                base_price_inr=Decimal(str(rec.equivalent_amount)) / Decimal(str(rec.remedy_item_quantity or 1)),
                equivalent_amount=Decimal(str(rec.equivalent_amount))
            )
            
            # Parse auspicious dates
            auspicious_dates = []
            if rec.auspicious_dates:
                for date_str in rec.auspicious_dates:
                    try:
                        auspicious_dates.append(date.fromisoformat(date_str))
                    except (ValueError, TypeError):
                        logger.warning(f"Invalid date format in recommendation {rec.id}: {date_str}")
            
            # Find matching NGOs for this recommendation
            causes = self.planetary_mapping_service.get_causes_for_planet(rec.mahadasha_planet)
            matching_ngos = self.find_matching_ngos(rec.mahadasha_planet, causes, limit=10)
            matching_ngo_ids = [ngo.id for ngo in matching_ngos]
            
            # Create schema
            schema_rec = DashaRecommendation(
                id=rec.id,
                mahadasha_planet=rec.mahadasha_planet,
                antardasha_planet=rec.antardasha_planet,
                remedy_item=remedy_item,
                recommended_cause=rec.recommended_cause or "General Charity",
                description=rec.description or "",
                auspicious_dates=auspicious_dates,
                priority=rec.priority,
                matching_ngos=matching_ngo_ids,
                is_active=rec.is_active,
                created_at=rec.created_at,
                expires_at=rec.expires_at
            )
            
            schema_recommendations.append(schema_rec)
        
        return schema_recommendations
