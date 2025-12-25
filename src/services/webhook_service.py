"""Service for webhook management and delivery"""
from sqlalchemy.orm import Session
from src.models.webhook import Webhook, WebhookDelivery, WebhookEvent, WebhookStatus
from src.schemas.api_integration import WebhookCreate, WebhookUpdate, DonationWebhookPayload, DonationWebhookData
from typing import List, Optional, Tuple
import secrets
import hmac
import hashlib
import uuid
import httpx
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class WebhookService:
    """Service for managing webhooks and delivering events"""
    
    @staticmethod
    def generate_webhook_secret() -> str:
        """Generate a secure webhook secret for HMAC signing
        
        Returns:
            Webhook secret
        """
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_webhook(
        db: Session,
        ngo_id: str,
        webhook_data: WebhookCreate
    ) -> Tuple[Webhook, str]:
        """Create a new webhook for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            webhook_data: Webhook creation data
            
        Returns:
            Tuple of (Webhook instance, webhook secret)
        """
        secret = WebhookService.generate_webhook_secret()
        
        webhook = Webhook(
            id=str(uuid.uuid4()),
            ngo_id=ngo_id,
            url=str(webhook_data.url),
            secret=secret,
            events=[event.value for event in webhook_data.events],
            max_retries=webhook_data.max_retries,
            retry_delay_seconds=webhook_data.retry_delay_seconds,
            is_active=True
        )
        
        db.add(webhook)
        db.commit()
        db.refresh(webhook)
        
        return webhook, secret
    
    @staticmethod
    def get_webhook_by_id(db: Session, webhook_id: str, ngo_id: str) -> Optional[Webhook]:
        """Get a webhook by ID
        
        Args:
            db: Database session
            webhook_id: Webhook ID
            ngo_id: NGO ID (for authorization)
            
        Returns:
            Webhook instance or None
        """
        return db.query(Webhook).filter(
            Webhook.id == webhook_id,
            Webhook.ngo_id == ngo_id
        ).first()
    
    @staticmethod
    def get_webhooks_by_ngo(db: Session, ngo_id: str) -> List[Webhook]:
        """Get all webhooks for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            
        Returns:
            List of Webhook instances
        """
        return db.query(Webhook).filter(Webhook.ngo_id == ngo_id).all()
    
    @staticmethod
    def get_webhooks_for_event(db: Session, ngo_id: str, event: WebhookEvent) -> List[Webhook]:
        """Get active webhooks subscribed to a specific event
        
        Args:
            db: Database session
            ngo_id: NGO ID
            event: Webhook event type
            
        Returns:
            List of Webhook instances
        """
        webhooks = db.query(Webhook).filter(
            Webhook.ngo_id == ngo_id,
            Webhook.is_active == True
        ).all()
        
        # Filter webhooks that are subscribed to this event
        return [w for w in webhooks if event.value in w.events]
    
    @staticmethod
    def update_webhook(
        db: Session,
        webhook_id: str,
        ngo_id: str,
        update_data: WebhookUpdate
    ) -> Optional[Webhook]:
        """Update a webhook
        
        Args:
            db: Database session
            webhook_id: Webhook ID
            ngo_id: NGO ID (for authorization)
            update_data: Update data
            
        Returns:
            Updated Webhook instance or None
        """
        webhook = WebhookService.get_webhook_by_id(db, webhook_id, ngo_id)
        
        if not webhook:
            return None
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            if field == "url":
                value = str(value)
            elif field == "events":
                value = [event.value for event in value]
            setattr(webhook, field, value)
        
        db.commit()
        db.refresh(webhook)
        
        return webhook
    
    @staticmethod
    def delete_webhook(db: Session, webhook_id: str, ngo_id: str) -> bool:
        """Delete a webhook
        
        Args:
            db: Database session
            webhook_id: Webhook ID
            ngo_id: NGO ID (for authorization)
            
        Returns:
            True if deleted, False if not found
        """
        webhook = WebhookService.get_webhook_by_id(db, webhook_id, ngo_id)
        
        if not webhook:
            return False
        
        db.delete(webhook)
        db.commit()
        
        return True
    
    @staticmethod
    def generate_signature(payload: str, secret: str) -> str:
        """Generate HMAC signature for webhook payload
        
        Args:
            payload: JSON payload string
            secret: Webhook secret
            
        Returns:
            HMAC signature
        """
        return hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
    
    @staticmethod
    async def deliver_webhook(
        db: Session,
        webhook: Webhook,
        event: WebhookEvent,
        payload: dict
    ) -> WebhookDelivery:
        """Deliver a webhook event
        
        Args:
            db: Database session
            webhook: Webhook to deliver to
            event: Event type
            payload: Event payload
            
        Returns:
            WebhookDelivery instance
        """
        # Create delivery record
        delivery = WebhookDelivery(
            id=str(uuid.uuid4()),
            webhook_id=webhook.id,
            event_type=event,
            payload=payload,
            status=WebhookStatus.PENDING,
            attempt_count=0
        )
        
        db.add(delivery)
        db.commit()
        db.refresh(delivery)
        
        # Attempt delivery
        await WebhookService._attempt_delivery(db, webhook, delivery)
        
        return delivery
    
    @staticmethod
    async def _attempt_delivery(
        db: Session,
        webhook: Webhook,
        delivery: WebhookDelivery
    ) -> bool:
        """Attempt to deliver a webhook
        
        Args:
            db: Database session
            webhook: Webhook configuration
            delivery: Delivery record
            
        Returns:
            True if successful, False otherwise
        """
        delivery.attempt_count += 1
        
        try:
            # Prepare payload
            payload_dict = {
                "event": delivery.event_type.value,
                "timestamp": datetime.utcnow().isoformat(),
                "data": delivery.payload
            }
            payload_str = json.dumps(payload_dict)
            
            # Generate signature
            signature = WebhookService.generate_signature(payload_str, webhook.secret)
            
            # Send webhook
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    webhook.url,
                    content=payload_str,
                    headers={
                        "Content-Type": "application/json",
                        "X-Webhook-Signature": signature,
                        "X-Webhook-Event": delivery.event_type.value,
                        "X-Webhook-Delivery-Id": delivery.id
                    }
                )
                
                delivery.response_status_code = response.status_code
                delivery.response_body = response.text[:2000]  # Truncate to fit column
                
                if 200 <= response.status_code < 300:
                    delivery.status = WebhookStatus.DELIVERED
                    webhook.total_deliveries += 1
                    db.commit()
                    logger.info(f"Webhook delivered successfully: {delivery.id}")
                    return True
                else:
                    raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        except Exception as e:
            error_msg = str(e)[:1000]
            delivery.error_message = error_msg
            logger.error(f"Webhook delivery failed: {delivery.id} - {error_msg}")
            
            # Check if we should retry
            if delivery.attempt_count < webhook.max_retries:
                delivery.status = WebhookStatus.RETRYING
            else:
                delivery.status = WebhookStatus.FAILED
                webhook.failed_deliveries += 1
            
            db.commit()
            return False
    
    @staticmethod
    async def trigger_donation_webhook(
        db: Session,
        ngo_id: str,
        event: WebhookEvent,
        donation_data: dict
    ):
        """Trigger webhooks for a donation event
        
        Args:
            db: Database session
            ngo_id: NGO ID
            event: Webhook event type
            donation_data: Donation data
        """
        # Get webhooks subscribed to this event
        webhooks = WebhookService.get_webhooks_for_event(db, ngo_id, event)
        
        if not webhooks:
            logger.debug(f"No webhooks found for event {event.value} and NGO {ngo_id}")
            return
        
        # Deliver to each webhook
        for webhook in webhooks:
            try:
                await WebhookService.deliver_webhook(db, webhook, event, donation_data)
            except Exception as e:
                logger.error(f"Failed to deliver webhook {webhook.id}: {e}")
