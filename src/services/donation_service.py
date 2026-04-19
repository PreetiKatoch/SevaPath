"""Donation management service"""
import uuid
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, desc
from fastapi import HTTPException, status

from src.models.donation import (
    Donation, RecurringDonation, ScheduledDonation, PaymentMethod,
    DonationStatus, RecurringFrequency, RecurringStatus,
    SchedulingType, CalendarSystem, ScheduledDonationStatus
)
from src.models.donor import Donor
from src.models.ngo import NGO
from src.models.campaign import Campaign
from src.models.audit_log import AuditLog, ActionType, UserRole
from src.services.payment_service import PaymentService
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class DonationService:
    """Service for donation management operations"""
    
    @staticmethod
    @trace_execution
    def create_one_time_donation(
        db: Session,
        donor_id: str,
        ngo_id: str,
        amount: float,
        currency: str,
        payment_method: PaymentMethod,
        campaign_id: Optional[str] = None,
        is_anonymous: bool = False,
        recurring_donation_id: Optional[str] = None,
        family_member_id: Optional[str] = None,
        dasha_planet: Optional[str] = None,
        is_dasha_remedy: bool = False,
        remedy_item_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a one-time donation
        
        Requirements: 5.1, 7.1, 7.2, 7.3, 7.4, 11.5, 18.1, 18.4, 26.1
        
        Args:
            db: Database session
            donor_id: Donor ID
            ngo_id: NGO ID
            amount: Donation amount
            currency: Currency code
            payment_method: Payment method
            campaign_id: Optional campaign ID
            is_anonymous: Whether donation is anonymous
            recurring_donation_id: Optional recurring donation ID
            family_member_id: Optional family member ID (beneficiary)
            dasha_planet: Optional planet for dasha remedy
            is_dasha_remedy: Whether this is a dasha remedy donation
            remedy_item_name: Optional remedy item name
            
        Returns:
            Payment session data for completing the donation
            
        Raises:
            HTTPException: If validation fails
        """
        from src.models.family_member import FamilyMember
        
        # Validate donor exists
        donor = db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Validate family member if provided (Requirements: 7.3, 7.4)
        if family_member_id:
            family_member = db.query(FamilyMember).filter(
                FamilyMember.id == family_member_id,
                FamilyMember.deleted_at.is_(None)
            ).first()
            
            if not family_member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family member not found"
                )
            
            # Verify ownership (Requirement: 7.4)
            if family_member.donor_id != donor_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Family member does not belong to this donor"
                )
        
        # Validate NGO exists and is approved
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if ngo.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NGO is not approved to receive donations"
            )
        
        # Validate campaign if provided
        if campaign_id:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Campaign not found"
                )
            
            if campaign.ngo_id != ngo_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Campaign does not belong to specified NGO"
                )
            
            if campaign.status != "active":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Campaign is not active"
                )
        
        # Validate amount
        if amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Donation amount must be positive"
            )
        
        # Initiate payment through payment service
        try:
            # 🔍 DEBUG: Log parameters being passed to payment service
            logger.info(f"🔍 Calling PaymentService.initiate_payment with recurring_donation_id={recurring_donation_id}")
            
            session_data = PaymentService.initiate_payment(
                db=db,
                donor_id=donor_id,
                ngo_id=ngo_id,
                amount=amount,
                currency=currency,
                payment_method=payment_method,
                campaign_id=campaign_id,
                is_recurring=False,
                recurring_donation_id=recurring_donation_id  # 🔗 Link to recurring setup
            )
            
            # Update donation with additional flags
            donation = db.query(Donation).filter(
                Donation.id == session_data["donation_id"]
            ).first()
            if donation:
                if is_anonymous:
                    donation.is_anonymous = is_anonymous
                
                # Store family member beneficiary (Requirements: 7.2, 18.4)
                if family_member_id:
                    donation.family_member_id = family_member_id
                
                # Store dasha fields (Requirements: 5.1, 11.5)
                if dasha_planet:
                    donation.dasha_planet = dasha_planet
                if is_dasha_remedy:
                    donation.is_dasha_remedy = is_dasha_remedy
                if remedy_item_name:
                    donation.remedy_item_name = remedy_item_name
                
                db.commit()
                log_db_operation("UPDATE", "donations", donation.id, {
                    "is_anonymous": is_anonymous,
                    "is_dasha_remedy": is_dasha_remedy,
                    "family_member_id": family_member_id
                })
                
                # Update recommendation donation count if applicable (Requirement: 11.5)
                if is_dasha_remedy and dasha_planet:
                    DonationService._update_recommendation_count(db, donor_id, dasha_planet)
            
            logger.info(f"One-time donation created: {session_data['donation_id']}")
            
            return session_data
            
        except Exception as e:
            logger.error(f"Error creating one-time donation: {e}")
            raise
    
    @staticmethod
    @trace_execution
    def create_scheduled_donation(
        db: Session,
        donor_id: str,
        ngo_id: str,
        amount: float,
        currency: str,
        payment_method: PaymentMethod,
        scheduled_date: date,
        calendar_system: CalendarSystem = CalendarSystem.GREGORIAN,
        campaign_id: Optional[str] = None,
        dasha_planet: Optional[str] = None,
        is_dasha_remedy: bool = False,
        is_auspicious_date: bool = False
    ) -> ScheduledDonation:
        """
        Create a scheduled one-time donation
        
        Requirements: 5.1, 7.1, 7.2, 7.3
        
        Args:
            db: Database session
            donor_id: Donor ID
            ngo_id: NGO ID
            amount: Donation amount
            currency: Currency code
            payment_method: Payment method
            scheduled_date: Future date when donation should be processed
            calendar_system: Calendar system used for date selection
            campaign_id: Optional campaign ID
            dasha_planet: Optional planet for dasha remedy
            is_dasha_remedy: Whether this is a dasha remedy donation
            is_auspicious_date: Whether scheduled date is auspicious for dasha
            
        Returns:
            Created ScheduledDonation instance
            
        Raises:
            HTTPException: If validation fails
        """
        # Validate donor exists
        donor = db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Validate NGO exists and is approved
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if ngo.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NGO is not approved to receive donations"
            )
        
        # Validate campaign if provided
        if campaign_id:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Campaign not found"
                )
            
            if campaign.ngo_id != ngo_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Campaign does not belong to specified NGO"
                )
            
            if campaign.status != "active":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Campaign is not active"
                )
        
        # Validate amount
        if amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Donation amount must be positive"
            )
        
        # Validate scheduled date is in the future
        if scheduled_date < datetime.utcnow().date():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Scheduled date must be in the future"
            )
        
        # Create scheduled donation
        scheduled_donation = ScheduledDonation(
            id=str(uuid.uuid4()),
            donor_id=donor_id,
            ngo_id=ngo_id,
            campaign_id=campaign_id,
            amount=amount,
            currency=currency,
            payment_method=payment_method,
            scheduled_date=scheduled_date,
            calendar_system=calendar_system,
            status=ScheduledDonationStatus.SCHEDULED,
            dasha_planet=dasha_planet,  # Store dasha fields (Requirement: 5.1)
            is_dasha_remedy=is_dasha_remedy,
            is_auspicious_date=is_auspicious_date
        )
        
        try:
            db.add(scheduled_donation)
            log_db_operation('INSERT', 'scheduled_donations', scheduled_donation.id)
            db.commit()
            db.refresh(scheduled_donation)
            
            logger.info(f"Scheduled donation created: {scheduled_donation.id} for {scheduled_date}")
            
            return scheduled_donation
            
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Database error creating scheduled donation: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create scheduled donation"
            )
    
    @staticmethod
    def get_scheduled_donations(
        db: Session,
        donor_id: str,
        status: Optional[ScheduledDonationStatus] = None
    ) -> List[ScheduledDonation]:
        """
        Get scheduled donations for a donor
        
        Requirements: 7.7
        
        Args:
            db: Database session
            donor_id: Donor ID
            status: Optional status filter
            
        Returns:
            List of ScheduledDonation instances
        """
        query = db.query(ScheduledDonation).filter(ScheduledDonation.donor_id == donor_id)
        
        if status:
            query = query.filter(ScheduledDonation.status == status)
        
        scheduled_donations = query.order_by(ScheduledDonation.scheduled_date).all()
        
        logger.info(f"Retrieved {len(scheduled_donations)} scheduled donations for donor {donor_id}")
        
        return scheduled_donations
    
    @staticmethod
    def get_scheduled_donation_by_id(
        db: Session,
        scheduled_donation_id: str,
        donor_id: Optional[str] = None
    ) -> ScheduledDonation:
        """
        Get a scheduled donation by ID
        
        Requirements: 7.7
        
        Args:
            db: Database session
            scheduled_donation_id: Scheduled donation ID
            donor_id: Optional donor ID for authorization
            
        Returns:
            ScheduledDonation instance
            
        Raises:
            HTTPException: If not found or unauthorized
        """
        scheduled = db.query(ScheduledDonation).filter(
            ScheduledDonation.id == scheduled_donation_id
        ).first()
        
        if not scheduled:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scheduled donation not found"
            )
        
        # Verify ownership if donor_id provided
        if donor_id and scheduled.donor_id != donor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access another donor's scheduled donation"
            )
        
        return scheduled
    
    @staticmethod
    def cancel_scheduled_donation(
        db: Session,
        scheduled_donation_id: str,
        donor_id: str
    ) -> ScheduledDonation:
        """
        Cancel a scheduled donation
        
        Requirements: 7.4
        
        Args:
            db: Database session
            scheduled_donation_id: Scheduled donation ID
            donor_id: Donor ID (for authorization)
            
        Returns:
            Cancelled ScheduledDonation instance
            
        Raises:
            HTTPException: If validation fails or unauthorized
        """
        scheduled = db.query(ScheduledDonation).filter(
            ScheduledDonation.id == scheduled_donation_id
        ).first()
        
        if not scheduled:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scheduled donation not found"
            )
        
        # Verify ownership
        if scheduled.donor_id != donor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot cancel another donor's scheduled donation"
            )
        
        # Can only cancel scheduled donations
        if scheduled.status != ScheduledDonationStatus.SCHEDULED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel donation with status {scheduled.status.value}"
            )
        
        scheduled.status = ScheduledDonationStatus.CANCELLED
        db.commit()
        db.refresh(scheduled)
        
        logger.info(f"Scheduled donation cancelled: {scheduled_donation_id}")
        
        return scheduled
    
    @staticmethod
    @trace_execution
    def setup_recurring_donation(
        db: Session,
        donor_id: str,
        ngo_id: str,
        amount: float,
        currency: str,
        frequency: RecurringFrequency,
        payment_method: PaymentMethod,
        campaign_id: Optional[str] = None,
        start_date: Optional[date] = None,
        scheduling_type: SchedulingType = SchedulingType.SIMPLE,
        calendar_system: CalendarSystem = CalendarSystem.GREGORIAN,
        scheduling_config: Optional[dict] = None,
        dasha_planet: Optional[str] = None,
        is_dasha_remedy: bool = False
    ) -> RecurringDonation:
        """
        Set up a recurring donation
        
        Requirements: 5.1, 5.2, 5.5, 1.1, 2.1, 3.1
        
        Args:
            db: Database session
            donor_id: Donor ID
            ngo_id: NGO ID
            amount: Donation amount
            currency: Currency code
            frequency: Recurring frequency
            payment_method: Payment method
            campaign_id: Optional campaign ID
            start_date: Optional start date (defaults to today)
            scheduling_type: Type of scheduling pattern
            calendar_system: Calendar system for date selection
            scheduling_config: Configuration for advanced scheduling
            dasha_planet: Optional planet for dasha remedy
            is_dasha_remedy: Whether this is a dasha remedy donation
            
        Returns:
            Created RecurringDonation instance
            
        Raises:
            HTTPException: If validation fails
        """
        # Validate donor exists
        donor = db.query(Donor).filter(Donor.id == donor_id).first()
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Validate NGO exists and is approved
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if ngo.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NGO is not approved to receive donations"
            )
        
        # Validate campaign if provided
        if campaign_id:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Campaign not found"
                )
            
            if campaign.ngo_id != ngo_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Campaign does not belong to specified NGO"
                )
        
        # Validate amount
        if amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Donation amount must be positive"
            )
        
        # Calculate next payment date
        if not start_date:
            start_date = datetime.utcnow().date()
        
        # Create recurring donation with temporary next_payment_date
        recurring_donation = RecurringDonation(
            id=str(uuid.uuid4()),
            donor_id=donor_id,
            ngo_id=ngo_id,
            campaign_id=campaign_id,
            amount=amount,
            currency=currency,
            frequency=frequency,
            next_payment_date=start_date,  # Temporary, will be recalculated
            status=RecurringStatus.ACTIVE,
            payment_method=payment_method,
            failure_count=0,
            scheduling_type=scheduling_type,
            calendar_system=calendar_system,
            scheduling_config=scheduling_config or {},
            dasha_planet=dasha_planet,  # Store dasha fields (Requirement: 5.1)
            is_dasha_remedy=is_dasha_remedy
        )
        
        # Calculate actual next payment date based on scheduling pattern
        from src.services.scheduling_engine import scheduling_engine
        next_payment_date = scheduling_engine.calculate_next_date(
            recurring_donation,
            from_date=start_date
        )
        recurring_donation.next_payment_date = next_payment_date
        
        try:
            db.add(recurring_donation)
            log_db_operation('INSERT', 'recurring_donations', recurring_donation.id)
            db.commit()
            db.refresh(recurring_donation)
            
            # Log recurring donation setup
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.PAYMENT_PROCESSED,
                user_id=donor_id,
                user_role=UserRole.DONOR,
                resource_type="recurring_donation",
                resource_id=recurring_donation.id,
                details={
                    "action": "recurring_donation_created",
                    "amount": amount,
                    "frequency": frequency.value,
                    "ngo_id": ngo_id
                },
                ip_address="",
                timestamp=datetime.utcnow()
            )
            db.add(audit_log)
            db.commit()
            
            logger.info(f"Recurring donation created: {recurring_donation.id}")
            
            return recurring_donation
            
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Database error creating recurring donation: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create recurring donation"
            )
    
    @staticmethod
    @trace_execution
    def update_recurring_donation(
        db: Session,
        recurring_donation_id: str,
        donor_id: str,
        amount: Optional[float] = None,
        frequency: Optional[RecurringFrequency] = None,
        status: Optional[RecurringStatus] = None,
        scheduling_type: Optional[SchedulingType] = None,
        calendar_system: Optional[CalendarSystem] = None,
        scheduling_config: Optional[dict] = None
    ) -> RecurringDonation:
        """
        Update a recurring donation
        
        Requirements: 5.5, 5.1, 5.2
        
        Args:
            db: Database session
            recurring_donation_id: Recurring donation ID
            donor_id: Donor ID (for authorization)
            amount: Optional new amount
            frequency: Optional new frequency
            status: Optional new status
            scheduling_type: Optional new scheduling type
            calendar_system: Optional new calendar system
            scheduling_config: Optional new scheduling configuration
            
        Returns:
            Updated RecurringDonation instance
            
        Raises:
            HTTPException: If validation fails or unauthorized
        """
        recurring = db.query(RecurringDonation).filter(
            RecurringDonation.id == recurring_donation_id
        ).first()
        
        if not recurring:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring donation not found"
            )
        
        # Verify ownership
        if recurring.donor_id != donor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify another donor's recurring donation"
            )
        
        # Update fields
        if amount is not None:
            if amount <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Donation amount must be positive"
                )
            recurring.amount = amount
        
        # Track if we need to recalculate next payment date
        needs_recalculation = False
        
        if frequency is not None:
            recurring.frequency = frequency
            needs_recalculation = True
        
        if status is not None:
            recurring.status = status
        
        # Update scheduling fields
        if scheduling_type is not None:
            recurring.scheduling_type = scheduling_type
            needs_recalculation = True
        
        if calendar_system is not None:
            recurring.calendar_system = calendar_system
            needs_recalculation = True
        
        if scheduling_config is not None:
            recurring.scheduling_config = scheduling_config
            needs_recalculation = True
        
        # Recalculate next payment date if any scheduling parameter changed
        if needs_recalculation:
            from src.services.scheduling_engine import scheduling_engine
            try:
                # Use last payment date as base if available, otherwise use today
                base_date = recurring.last_payment_date if recurring.last_payment_date else datetime.utcnow().date()
                recurring.next_payment_date = scheduling_engine.calculate_next_date(
                    recurring,
                    from_date=base_date
                )
            except Exception as e:
                logger.warning(f"Could not recalculate next payment date: {e}")
                # Keep existing next_payment_date if calculation fails
        
        db.commit()
        db.refresh(recurring)
        
        logger.info(f"Recurring donation updated: {recurring_donation_id}")
        
        return recurring
    
    @staticmethod
    @trace_execution
    def cancel_recurring_donation(
        db: Session,
        recurring_donation_id: str,
        donor_id: str
    ) -> RecurringDonation:
        """
        Cancel a recurring donation
        
        Requirements: 5.5
        
        Args:
            db: Database session
            recurring_donation_id: Recurring donation ID
            donor_id: Donor ID (for authorization)
            
        Returns:
            Cancelled RecurringDonation instance
            
        Raises:
            HTTPException: If validation fails or unauthorized
        """
        return DonationService.update_recurring_donation(
            db=db,
            recurring_donation_id=recurring_donation_id,
            donor_id=donor_id,
            status=RecurringStatus.CANCELLED
        )

    
    @staticmethod
    @trace_execution
    def get_donation_history(
        db: Session,
        donor_id: str,
        ngo_id: Optional[str] = None,
        campaign_id: Optional[str] = None,
        status: Optional[DonationStatus] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        is_dasha_remedy: Optional[bool] = None,
        dasha_planet: Optional[str] = None,
        family_member_id: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Get donation history with filtering
        
        Requirements: 5.2, 7.1, 7.2, 8.1, 8.2, 8.3, 8.4, 8.5
        
        Args:
            db: Database session
            donor_id: Donor ID
            ngo_id: Optional NGO filter
            campaign_id: Optional campaign filter
            status: Optional status filter
            start_date: Optional start date filter
            end_date: Optional end date filter
            min_amount: Optional minimum amount filter
            max_amount: Optional maximum amount filter
            is_dasha_remedy: Optional filter for dasha remedy donations
            dasha_planet: Optional filter for specific dasha planet
            family_member_id: Optional filter for family member beneficiary
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            Dictionary with donations list and total count
        """
        from sqlalchemy.orm import joinedload
        from src.models.family_member import FamilyMember
        
        # Build query with eager loading of NGO, RecurringDonation, and FamilyMember relationships
        query = db.query(Donation).options(
            joinedload(Donation.ngo),
            joinedload(Donation.recurring_donation),
            joinedload(Donation.family_member)
        ).filter(Donation.donor_id == donor_id)
        
        # Apply filters
        if ngo_id:
            query = query.filter(Donation.ngo_id == ngo_id)
        
        if campaign_id:
            query = query.filter(Donation.campaign_id == campaign_id)
        
        if status:
            query = query.filter(Donation.status == status)
        
        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        
        if end_date:
            # Add one day to include the end date
            end_datetime = datetime.combine(end_date, datetime.max.time())
            query = query.filter(Donation.created_at <= end_datetime)
        
        if min_amount is not None:
            query = query.filter(Donation.amount >= min_amount)
        
        if max_amount is not None:
            query = query.filter(Donation.amount <= max_amount)
        
        # Filter by dasha remedy donations (Requirement: 5.2)
        if is_dasha_remedy is not None:
            query = query.filter(Donation.is_dasha_remedy == is_dasha_remedy)
        
        # Filter by specific dasha planet (Requirement: 5.2)
        if dasha_planet:
            query = query.filter(Donation.dasha_planet == dasha_planet)
        
        # Filter by family member beneficiary (Requirements: 8.1, 8.3)
        if family_member_id:
            query = query.filter(Donation.family_member_id == family_member_id)
        
        # Get total count
        total_count = query.count()
        
        # Apply ordering, limit, and offset
        donations = query.order_by(desc(Donation.created_at)).limit(limit).offset(offset).all()
        
        # Explicitly access NGO and FamilyMember relationships to ensure they're loaded before session closes
        # Requirements: 8.2, 8.5 - Include family member name and relationship in response
        for donation in donations:
            if donation.ngo:
                # Access NGO attributes to trigger loading
                _ = donation.ngo.name
            
            if donation.family_member:
                # Access FamilyMember attributes to trigger loading
                # This also decrypts the name (Requirement: 8.5)
                _ = donation.family_member.name
                _ = donation.family_member.relationship_type
        
        logger.info(f"Retrieved {len(donations)} donations for donor {donor_id}")
        
        return {
            "donations": donations,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    
    @staticmethod
    def get_donation_by_id(
        db: Session,
        donation_id: str,
        donor_id: Optional[str] = None
    ) -> Donation:
        """
        Get a donation by ID
        
        Args:
            db: Database session
            donation_id: Donation ID
            donor_id: Optional donor ID for authorization
            
        Returns:
            Donation instance
            
        Raises:
            HTTPException: If donation not found or unauthorized
        """
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        # Verify ownership if donor_id provided
        if donor_id and donation.donor_id != donor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access another donor's donation"
            )
        
        return donation
    
    @staticmethod
    @trace_execution
    def update_donation_status(
        db: Session,
        donation_id: str,
        status: DonationStatus,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Donation:
        """
        Update donation status
        
        Requirements: 26.4
        
        Args:
            db: Database session
            donation_id: Donation ID
            status: New status
            metadata: Optional metadata to merge
            
        Returns:
            Updated Donation instance
            
        Raises:
            HTTPException: If donation not found
        """
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        # Update status
        old_status = donation.status
        donation.status = status
        log_db_operation('UPDATE', 'donations', donation.id, {'status': status.value})
        
        # Update completion timestamp if completed
        if status == DonationStatus.COMPLETED and not donation.completed_at:
            donation.completed_at = datetime.utcnow().date()
        
        # Merge metadata
        if metadata:
            current_metadata = donation.payment_metadata.copy() if donation.payment_metadata else {}
            current_metadata.update(metadata)
            donation.payment_metadata = current_metadata
        
        db.commit()
        db.refresh(donation)
        
        logger.info(f"Donation status updated: {donation_id}, {old_status} -> {status}")
        
        # Trigger webhooks for status changes
        DonationService._trigger_donation_webhooks(db, donation, status)
        
        return donation
    
    @staticmethod
    def _trigger_donation_webhooks(db: Session, donation: Donation, status: DonationStatus):
        """Trigger webhooks for donation status changes
        
        Requirements: 28.1
        
        Args:
            db: Database session
            donation: Donation instance
            status: New donation status
        """
        from src.models.webhook import WebhookEvent
        from src.services.webhook_service import WebhookService
        import asyncio
        
        # Map donation status to webhook events
        event_mapping = {
            DonationStatus.COMPLETED: WebhookEvent.DONATION_COMPLETED,
            DonationStatus.FAILED: WebhookEvent.DONATION_FAILED,
            DonationStatus.REFUNDED: WebhookEvent.DONATION_REFUNDED,
        }
        
        event = event_mapping.get(status)
        if not event:
            return
        
        # Prepare webhook payload
        payload = {
            "donation_id": donation.id,
            "transaction_id": donation.transaction_id,
            "amount": donation.amount,
            "currency": donation.currency,
            "status": donation.status.value,
            "ngo_id": donation.ngo_id,
            "campaign_id": donation.campaign_id,
            "created_at": donation.created_at.isoformat() if donation.created_at else None,
            "completed_at": donation.completed_at.isoformat() if donation.completed_at else None
        }
        
        # Trigger webhooks asynchronously
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        if loop.is_running():
            # If loop is already running, schedule the coroutine
            asyncio.create_task(
                WebhookService.trigger_donation_webhook(db, donation.ngo_id, event, payload)
            )
        else:
            # If no loop is running, run it
            loop.run_until_complete(
                WebhookService.trigger_donation_webhook(db, donation.ngo_id, event, payload)
            )
    
    @staticmethod
    def get_recurring_donations(
        db: Session,
        donor_id: str,
        status: Optional[RecurringStatus] = None
    ) -> List[RecurringDonation]:
        """
        Get recurring donations for a donor
        
        Requirements: 5.5
        
        Args:
            db: Database session
            donor_id: Donor ID
            status: Optional status filter
            
        Returns:
            List of RecurringDonation instances
        """
        query = db.query(RecurringDonation).filter(RecurringDonation.donor_id == donor_id)
        
        if status:
            query = query.filter(RecurringDonation.status == status)
        
        recurring_donations = query.order_by(desc(RecurringDonation.created_at)).all()
        
        logger.info(f"Retrieved {len(recurring_donations)} recurring donations for donor {donor_id}")
        
        return recurring_donations
    
    @staticmethod
    def get_recurring_donation_by_id(
        db: Session,
        recurring_donation_id: str,
        donor_id: Optional[str] = None
    ) -> RecurringDonation:
        """
        Get a recurring donation by ID
        
        Args:
            db: Database session
            recurring_donation_id: Recurring donation ID
            donor_id: Optional donor ID for authorization
            
        Returns:
            RecurringDonation instance
            
        Raises:
            HTTPException: If not found or unauthorized
        """
        recurring = db.query(RecurringDonation).filter(
            RecurringDonation.id == recurring_donation_id
        ).first()
        
        if not recurring:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring donation not found"
            )
        
        # Verify ownership if donor_id provided
        if donor_id and recurring.donor_id != donor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access another donor's recurring donation"
            )
        
        return recurring
    
    @staticmethod
    @trace_execution
    def process_due_scheduled_donations(db: Session) -> Dict[str, Any]:
        """
        Process all due scheduled donations
        
        Requirements: 7.4, 7.5, 7.6
        
        This method should be called by a scheduler (e.g., cron job)
        to process scheduled donations that are due.
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with processing results
        """
        today = datetime.utcnow().date()
        
        # Find all scheduled donations due for payment
        due_scheduled = db.query(ScheduledDonation).filter(
            and_(
                ScheduledDonation.status == ScheduledDonationStatus.SCHEDULED,
                ScheduledDonation.scheduled_date <= today
            )
        ).all()
        
        results = {
            "total_due": len(due_scheduled),
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for scheduled in due_scheduled:
            try:
                # Initiate payment through payment service
                session_data = PaymentService.initiate_payment(
                    db=db,
                    donor_id=scheduled.donor_id,
                    ngo_id=scheduled.ngo_id,
                    amount=scheduled.amount,
                    currency=scheduled.currency,
                    payment_method=scheduled.payment_method,
                    campaign_id=scheduled.campaign_id,
                    is_recurring=False
                )
                
                # Update scheduled donation status to processed
                scheduled.status = ScheduledDonationStatus.PROCESSED
                scheduled.donation_id = session_data["donation_id"]
                db.commit()
                
                results["successful"] += 1
                logger.info(f"Scheduled donation processed: {scheduled.id}")
                
            except Exception as e:
                logger.error(f"Failed to process scheduled donation {scheduled.id}: {e}")
                
                # Update status to failed
                scheduled.status = ScheduledDonationStatus.FAILED
                db.commit()
                
                results["failed"] += 1
                results["errors"].append({
                    "scheduled_donation_id": scheduled.id,
                    "error": str(e)
                })
        
        logger.info(f"Processed {results['total_due']} scheduled donations: "
                   f"{results['successful']} successful, {results['failed']} failed")
        
        return results
    
    @staticmethod
    @trace_execution
    def process_due_recurring_payments(db: Session) -> Dict[str, Any]:
        """
        Process all due recurring payments
        
        Requirements: 5.3, 5.4
        
        This method should be called by a scheduler (e.g., cron job)
        to process recurring payments that are due.
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with processing results
        """
        today = datetime.utcnow().date()
        
        # Find all active recurring donations due for payment
        due_recurring = db.query(RecurringDonation).filter(
            and_(
                RecurringDonation.status == RecurringStatus.ACTIVE,
                RecurringDonation.next_payment_date <= today
            )
        ).all()
        
        results = {
            "total_due": len(due_recurring),
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for recurring in due_recurring:
            try:
                # Process recurring payment
                PaymentService.process_recurring_payment(
                    db=db,
                    recurring_donation_id=recurring.id
                )
                results["successful"] += 1
                
            except Exception as e:
                logger.error(f"Failed to process recurring payment {recurring.id}: {e}")
                results["failed"] += 1
                results["errors"].append({
                    "recurring_donation_id": recurring.id,
                    "error": str(e)
                })
        
        logger.info(f"Processed {results['total_due']} recurring payments: "
                   f"{results['successful']} successful, {results['failed']} failed")
        
        return results
    
    @staticmethod
    def get_donation_with_lock(
        db: Session,
        donation_id: str
    ) -> Donation:
        """
        Get donation with row-level lock for concurrency control
        
        Requirements: 26.2, 26.3
        
        This method acquires a row-level lock on the donation record
        to prevent concurrent modifications.
        
        Args:
            db: Database session
            donation_id: Donation ID
            
        Returns:
            Locked Donation instance
            
        Raises:
            HTTPException: If donation not found
        """
        # Use SELECT FOR UPDATE to lock the row
        donation = db.query(Donation).filter(
            Donation.id == donation_id
        ).with_for_update().first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        return donation
    
    @staticmethod
    def update_donation_with_retry(
        db: Session,
        donation_id: str,
        update_func,
        max_retries: int = 3
    ) -> Donation:
        """
        Update donation with automatic retry on concurrency conflicts
        
        Requirements: 26.3
        
        Args:
            db: Database session
            donation_id: Donation ID
            update_func: Function that performs the update
            max_retries: Maximum number of retry attempts
            
        Returns:
            Updated Donation instance
            
        Raises:
            HTTPException: If all retries fail
        """
        from sqlalchemy.exc import OperationalError
        import time
        
        for attempt in range(max_retries):
            try:
                # Get donation with lock
                donation = DonationService.get_donation_with_lock(db, donation_id)
                
                # Apply update function
                donation = update_func(donation)
                
                # Commit transaction
                db.commit()
                db.refresh(donation)
                
                return donation
                
            except OperationalError as e:
                # Rollback on error
                db.rollback()
                
                if attempt < max_retries - 1:
                    # Wait before retry with exponential backoff
                    wait_time = 0.1 * (2 ** attempt)
                    logger.warning(f"Concurrency conflict on donation {donation_id}, "
                                 f"retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Failed to update donation {donation_id} after {max_retries} attempts")
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Failed to update donation due to concurrent modifications"
                    )
        
        # Should never reach here
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error in donation update"
        )
    
    @staticmethod
    def _update_recommendation_count(
        db: Session,
        donor_id: str,
        dasha_planet: str
    ):
        """
        Update donation count for dasha recommendations
        
        Requirements: 11.5
        
        This method increments the donation count for active recommendations
        matching the donor and planet.
        
        Args:
            db: Database session
            donor_id: Donor ID
            dasha_planet: Planet name
        """
        try:
            from src.models.dasha_recommendation import DashaRecommendation
            
            # Find active recommendations for this donor and planet
            recommendations = db.query(DashaRecommendation).filter(
                and_(
                    DashaRecommendation.donor_id == donor_id,
                    DashaRecommendation.is_active == True,
                    or_(
                        DashaRecommendation.mahadasha_planet == dasha_planet,
                        DashaRecommendation.antardasha_planet == dasha_planet
                    )
                )
            ).all()
            
            # Increment donation count for matching recommendations
            for rec in recommendations:
                if rec.donation_count is None:
                    rec.donation_count = 1
                else:
                    rec.donation_count += 1
            
            db.commit()
            
            logger.info(f"Updated recommendation count for donor {donor_id}, planet {dasha_planet}")
            
        except Exception as e:
            logger.warning(f"Failed to update recommendation count: {e}")
            # Don't fail the donation if recommendation update fails
            db.rollback()


# Singleton instance
donation_service = DonationService()
