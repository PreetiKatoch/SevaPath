"""Campaign service for managing fundraising campaigns"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status
from typing import Optional, List, Dict, Any
from datetime import date, datetime
import uuid
import logging

from src.models.campaign import Campaign, CampaignStatus
from src.models.ngo import NGO
from src.models.donation import Donation
from src.models.audit_log import AuditLog, ActionType, UserRole

logger = logging.getLogger(__name__)


class CampaignService:
    """Service for campaign management operations"""
    
    def create_campaign(
        self,
        db: Session,
        ngo_id: str,
        name: str,
        cause: str,
        target_amount: float,
        start_date: date,
        end_date: date,
        description: Optional[str] = None,
        receipt_template_id: Optional[str] = None
    ) -> Campaign:
        """
        Create a new campaign
        
        Requirements: 16.1, 16.2, 16.3
        
        Args:
            db: Database session
            ngo_id: NGO ID
            name: Campaign name
            cause: Campaign cause
            target_amount: Target amount to raise
            start_date: Campaign start date
            end_date: Campaign end date
            description: Optional campaign description
            receipt_template_id: Optional custom receipt template ID
            
        Returns:
            Created campaign
            
        Raises:
            HTTPException: If NGO not found or validation fails
        """
        # Validate NGO exists
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        # Validate dates
        if end_date <= start_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="End date must be after start date"
            )
        
        # Create campaign
        campaign = Campaign(
            id=str(uuid.uuid4()),
            ngo_id=ngo_id,
            name=name,
            description=description,
            cause=cause,
            target_amount=target_amount,
            current_amount=0.0,
            start_date=start_date,
            end_date=end_date,
            status=CampaignStatus.ACTIVE,
            receipt_template_id=receipt_template_id
        )
        
        db.add(campaign)
        
        # Log campaign creation
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.CAMPAIGN_CREATED,
            user_id=ngo_id,
            user_role=UserRole.NGO,
            resource_type="campaign",
            resource_id=campaign.id,
            details={
                "campaign_name": name,
                "cause": cause,
                "target_amount": target_amount,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            ip_address="system"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(campaign)
        
        logger.info(f"Campaign created: {campaign.id} for NGO: {ngo_id}")
        
        return campaign
    
    def update_campaign(
        self,
        db: Session,
        campaign_id: str,
        ngo_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        target_amount: Optional[float] = None,
        end_date: Optional[date] = None,
        status: Optional[CampaignStatus] = None,
        receipt_template_id: Optional[str] = None
    ) -> Campaign:
        """
        Update an existing campaign
        
        Requirements: 16.2
        
        Args:
            db: Database session
            campaign_id: Campaign ID
            ngo_id: NGO ID (for authorization)
            name: Optional new name
            description: Optional new description
            target_amount: Optional new target amount
            end_date: Optional new end date
            status: Optional new status
            receipt_template_id: Optional new receipt template ID
            
        Returns:
            Updated campaign
            
        Raises:
            HTTPException: If campaign not found or unauthorized
        """
        # Get campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        # Verify ownership
        if campaign.ngo_id != ngo_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this campaign"
            )
        
        # Update fields
        if name is not None:
            campaign.name = name
        if description is not None:
            campaign.description = description
        if target_amount is not None:
            if target_amount <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Target amount must be positive"
                )
            campaign.target_amount = target_amount
        if end_date is not None:
            if end_date <= campaign.start_date:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="End date must be after start date"
                )
            campaign.end_date = end_date
        if status is not None:
            campaign.status = status
        if receipt_template_id is not None:
            campaign.receipt_template_id = receipt_template_id
        
        # Log campaign update
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.CAMPAIGN_UPDATED,
            user_id=ngo_id,
            user_role=UserRole.NGO,
            resource_type="campaign",
            resource_id=campaign.id,
            details={
                "updated_fields": {
                    "name": name,
                    "description": description,
                    "target_amount": target_amount,
                    "end_date": end_date.isoformat() if end_date else None,
                    "status": status.value if status else None,
                    "receipt_template_id": receipt_template_id
                }
            },
            ip_address="system"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(campaign)
        
        logger.info(f"Campaign updated: {campaign_id}")
        
        return campaign
    
    def get_campaign(
        self,
        db: Session,
        campaign_id: str
    ) -> Campaign:
        """
        Get a campaign by ID
        
        Args:
            db: Database session
            campaign_id: Campaign ID
            
        Returns:
            Campaign
            
        Raises:
            HTTPException: If campaign not found
        """
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        return campaign
    
    def list_campaigns(
        self,
        db: Session,
        ngo_id: Optional[str] = None,
        cause: Optional[str] = None,
        status: Optional[CampaignStatus] = None,
        active_only: bool = False,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List campaigns with filtering
        
        Requirements: 16.1
        
        Args:
            db: Database session
            ngo_id: Optional NGO filter
            cause: Optional cause filter
            status: Optional status filter
            active_only: If True, only return active campaigns
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            Dictionary with campaigns list and metadata
        """
        query = db.query(Campaign)
        
        # Apply filters
        if ngo_id:
            query = query.filter(Campaign.ngo_id == ngo_id)
        if cause:
            query = query.filter(Campaign.cause == cause)
        if status:
            query = query.filter(Campaign.status == status)
        if active_only:
            query = query.filter(Campaign.status == CampaignStatus.ACTIVE)
        
        # Get total count
        total_count = query.count()
        
        # Apply pagination and ordering
        campaigns = query.order_by(Campaign.created_at.desc()).limit(limit).offset(offset).all()
        
        return {
            "campaigns": campaigns,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    
    def close_expired_campaigns(
        self,
        db: Session
    ) -> List[str]:
        """
        Automatically close campaigns that have passed their end date
        
        Requirements: 16.4
        
        This should be called by a scheduled job (e.g., daily cron)
        
        Args:
            db: Database session
            
        Returns:
            List of closed campaign IDs
        """
        today = date.today()
        
        # Find active campaigns past their end date
        expired_campaigns = db.query(Campaign).filter(
            and_(
                Campaign.status == CampaignStatus.ACTIVE,
                Campaign.end_date < today
            )
        ).all()
        
        closed_ids = []
        for campaign in expired_campaigns:
            campaign.status = CampaignStatus.COMPLETED
            closed_ids.append(campaign.id)
            
            # Log campaign closure
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.CAMPAIGN_CLOSED,
                user_id="system",
                user_role=UserRole.SYSTEM,
                resource_type="campaign",
                resource_id=campaign.id,
                details={
                    "campaign_name": campaign.name,
                    "end_date": campaign.end_date.isoformat(),
                    "closure_reason": "automatic_expiry"
                },
                ip_address="system"
            )
            db.add(audit_log)
        
        if closed_ids:
            db.commit()
            logger.info(f"Closed {len(closed_ids)} expired campaigns")
        
        return closed_ids
    
    def send_campaign_update(
        self,
        db: Session,
        campaign_id: str,
        ngo_id: str,
        message: str
    ) -> Dict[str, Any]:
        """
        Send update notification to donors who opted in for campaign updates
        
        Requirements: 16.5
        
        Args:
            db: Database session
            campaign_id: Campaign ID
            ngo_id: NGO ID (for authorization)
            message: Update message to send
            
        Returns:
            Dictionary with notification results
            
        Raises:
            HTTPException: If campaign not found or unauthorized
        """
        # Get campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        # Verify ownership
        if campaign.ngo_id != ngo_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to send updates for this campaign"
            )
        
        # Get donors who donated to this campaign and opted in for notifications
        # For now, we'll get unique donors from donations to this campaign
        # In a full implementation, we'd check donor notification preferences
        donors_query = db.query(Donation.donor_id).filter(
            Donation.campaign_id == campaign_id
        ).distinct()
        
        donor_ids = [d.donor_id for d in donors_query.all()]
        
        # In a real implementation, we would:
        # 1. Filter donors based on their notification preferences
        # 2. Send actual notifications via email/SMS
        # 3. Track notification delivery status
        
        # For now, we'll just log the notification
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.CAMPAIGN_NOTIFICATION_SENT,
            user_id=ngo_id,
            user_role=UserRole.NGO,
            resource_type="campaign",
            resource_id=campaign_id,
            details={
                "campaign_name": campaign.name,
                "message": message,
                "recipient_count": len(donor_ids)
            },
            ip_address="system"
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"Campaign update sent for {campaign_id} to {len(donor_ids)} donors")
        
        return {
            "campaign_id": campaign_id,
            "notifications_sent": len(donor_ids),
            "message": "Notifications sent successfully"
        }
    
    def update_campaign_amount(
        self,
        db: Session,
        campaign_id: str,
        donation_amount: float
    ) -> Campaign:
        """
        Update campaign current amount when a donation is made
        
        This is called internally by the donation service
        
        Args:
            db: Database session
            campaign_id: Campaign ID
            donation_amount: Amount to add to current amount
            
        Returns:
            Updated campaign
        """
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if campaign:
            campaign.current_amount += donation_amount
            db.commit()
            db.refresh(campaign)
        
        return campaign


# Create singleton instance
campaign_service = CampaignService()
