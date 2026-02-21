"""Payment processing service with gateway integration"""
import uuid
import hashlib
import hmac
import time
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from src.models.donation import (
    Donation, RecurringDonation, PaymentMethod, 
    DonationStatus, RecurringFrequency, RecurringStatus
)
from src.models.ngo import NGO
from src.models.donor import Donor
from src.models.audit_log import AuditLog, ActionType, UserRole
from src.config import settings
from src.redis_client import redis_client
from src.utils.trace_logging import trace_execution, log_db_operation

logger = logging.getLogger(__name__)


class PaymentGatewayError(Exception):
    """Custom exception for payment gateway errors"""
    pass


class PaymentService:
    """Service for payment processing and gateway integration"""
    
    # Payment session expiry (30 minutes)
    SESSION_EXPIRY_SECONDS = 1800
    
    # Retry configuration
    MAX_RETRY_ATTEMPTS = 3
    INITIAL_RETRY_DELAY = 1  # seconds
    MAX_RETRY_DELAY = 32  # seconds
    
    @staticmethod
    def _generate_idempotency_key(donor_id: str, ngo_id: str, amount: float, timestamp: str) -> str:
        """Generate idempotency key for payment"""
        data = f"{donor_id}:{ngo_id}:{amount}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def _check_idempotency(db: Session, idempotency_key: str) -> Optional[Donation]:
        """Check if payment with idempotency key already exists"""
        # Query all donations and filter in Python (simpler for JSON fields)
        donations = db.query(Donation).all()
        for donation in donations:
            if donation.payment_metadata.get("idempotency_key") == idempotency_key:
                return donation
        return None
    
    @staticmethod
    def _create_razorpay_order(amount: float, currency: str, receipt_id: str) -> Dict[str, Any]:
        """
        Create order in Razorpay using real API
        
        Args:
            amount: Amount in rupees (will be converted to paise)
            currency: Currency code (INR)
            receipt_id: Receipt/transaction ID for reference
        
        Returns:
            Razorpay order object
        
        Raises:
            PaymentGatewayError: If order creation fails
        """
        try:
            import razorpay
            
            # Initialize Razorpay client
            client = razorpay.Client(
                auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
            )
            
            # Create order
            order_data = {
                'amount': int(amount * 100),  # Convert rupees to paise
                'currency': currency,
                'receipt': receipt_id,
                'payment_capture': 1  # Auto-capture payment
            }
            
            order = client.order.create(data=order_data)
            
            logger.info(f"✓ REAL API: Created Razorpay order: {order['id']} for amount {amount} {currency}")
            
            return order
            
        except Exception as e:
            # Handle all Razorpay errors
            error_msg = str(e)
            logger.error(f"Failed to create Razorpay order: {error_msg}")
            
            # Check if it's an authentication error
            if "authentication" in error_msg.lower() or "unauthorized" in error_msg.lower():
                raise PaymentGatewayError("Invalid payment gateway credentials")
            
            # Check if it's a network error
            if "connection" in error_msg.lower() or "timeout" in error_msg.lower():
                raise PaymentGatewayError("Payment gateway temporarily unavailable")
            
            # Generic error
            raise PaymentGatewayError(f"Failed to create payment order: {error_msg}")
    
    @staticmethod
    def _verify_razorpay_signature(order_id: str, payment_id: str, signature: str) -> bool:
        """
        Verify Razorpay payment signature using HMAC
        
        Args:
            order_id: Razorpay order ID
            payment_id: Razorpay payment ID
            signature: Signature from Razorpay response
        
        Returns:
            True if signature is valid, False otherwise
        """
        try:
            import razorpay
            
            # Initialize Razorpay client
            client = razorpay.Client(
                auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
            )
            
            # Prepare parameters for verification
            params_dict = {
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }
            
            # Verify signature using Razorpay SDK
            client.utility.verify_payment_signature(params_dict)
            
            logger.info(f"✓ REAL API: Signature verified for order {order_id}, payment {payment_id}")
            return True
            
        except Exception as e:
            # Razorpay SDK raises SignatureVerificationError for invalid signatures
            error_msg = str(e)
            logger.error(f"✗ REAL API: Signature verification failed for order {order_id}: {error_msg}")
            return False
    
    @staticmethod
    @trace_execution
    def initiate_payment(
        db: Session,
        donor_id: str,
        ngo_id: str,
        amount: float,
        currency: str,
        payment_method: PaymentMethod,
        campaign_id: Optional[str] = None,
        is_recurring: bool = False,
        recurring_frequency: Optional[str] = None,
        recurring_donation_id: Optional[str] = None,
        idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Initiate a payment and create payment session
        
        Requirements: 13.1, 13.2, 13.3
        """
        # 🔍 DEBUG: Log recurring_donation_id parameter
        logger.info(f"🔍 initiate_payment called with recurring_donation_id={recurring_donation_id}, is_recurring={is_recurring}")
        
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
        
        # Generate or use provided idempotency key
        if not idempotency_key:
            timestamp = datetime.utcnow().isoformat()
            idempotency_key = PaymentService._generate_idempotency_key(
                donor_id, ngo_id, amount, timestamp
            )
        
        # Check for duplicate payment
        existing_donation = PaymentService._check_idempotency(db, idempotency_key)
        if existing_donation:
            logger.warning(f"Duplicate payment attempt detected: {idempotency_key}")
            # Return existing donation details
            session_data = redis_client.get(f"payment_session:{existing_donation.id}")
            if session_data:
                return session_data
            else:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Payment already processed"
                )
        
        # Create donation record
        donation_id = str(uuid.uuid4())
        transaction_id = f"TXN{uuid.uuid4().hex[:12].upper()}"
        
        # Create payment gateway order first to get order_id
        try:
            gateway_order = PaymentService._create_razorpay_order(
                amount=amount,
                currency=currency,
                receipt_id=transaction_id
            )
        except Exception as e:
            logger.error(f"Failed to create payment gateway order: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Payment gateway unavailable"
            )
        
        donation = Donation(
            id=donation_id,
            transaction_id=transaction_id,
            donor_id=donor_id,
            ngo_id=ngo_id,
            campaign_id=campaign_id,
            recurring_donation_id=recurring_donation_id,  # 🔗 Link to recurring setup
            amount=amount,
            currency=currency,
            payment_method=payment_method,
            payment_gateway="razorpay",
            status=DonationStatus.PENDING,
            is_recurring=bool(recurring_donation_id) if recurring_donation_id else is_recurring,  # 🔗 Auto-set if linked
            payment_metadata={
                "idempotency_key": idempotency_key,
                "initiated_at": datetime.utcnow().isoformat(),
                "gateway_order_id": gateway_order["id"]
            }
        )
        
        # 🔍 DEBUG: Log donation object before saving
        logger.info(f"🔍 Created donation object: id={donation_id}, recurring_donation_id={donation.recurring_donation_id}, is_recurring={donation.is_recurring}")
        
        try:
            db.add(donation)
            db.commit()
            db.refresh(donation)
            log_db_operation("INSERT", "donations", donation_id)
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Database error creating donation: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create donation record"
            )
        
        # Store payment session in Redis (or memory if Redis unavailable)
        session_id = str(uuid.uuid4())
        expires_at = datetime.utcnow() + timedelta(seconds=PaymentService.SESSION_EXPIRY_SECONDS)
        
        session_data = {
            "session_id": session_id,
            "donation_id": donation_id,
            "payment_gateway": "razorpay",
            "gateway_order_id": gateway_order["id"],
            "amount": amount,
            "currency": currency,
            "payment_url": None,  # For redirect-based flows
            "gateway_key": settings.razorpay_key_id,  # Use Razorpay key ID, not legacy payment key
            "expires_at": expires_at.isoformat()
        }
        
        try:
            redis_client.setex(
                f"payment_session:{donation_id}",
                PaymentService.SESSION_EXPIRY_SECONDS,
                session_data
            )
        except Exception as e:
            logger.warning(f"Redis unavailable, session data included in response: {e}")
            # If Redis fails, we'll return session data directly
            # The client can use donation_id to track the payment
        
        # Log payment initiation
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.PAYMENT_PROCESSED,
            user_id=donor_id,
            user_role=UserRole.DONOR,
            resource_type="donation",
            resource_id=donation_id,
            details={
                "action": "payment_initiated",
                "amount": amount,
                "ngo_id": ngo_id,
                "payment_method": payment_method.value
            },
            ip_address="",
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"Payment initiated: {donation_id}, session: {session_id}")
        
        return session_data
    
    @staticmethod
    @trace_execution
    def process_payment(
        db: Session,
        session_id: str,
        gateway_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process payment confirmation from gateway
        
        Requirements: 13.4, 13.5
        """
        # Get donation from session
        donation = None
        try:
            for key in redis_client.scan_iter("payment_session:*"):
                session_data = redis_client.get(key)
                if session_data and session_data.get("session_id") == session_id:
                    donation_id = session_data.get("donation_id")
                    donation = db.query(Donation).filter(Donation.id == donation_id).first()
                    break
        except Exception as e:
            logger.warning(f"Redis unavailable, trying to find donation by order_id: {e}")
            # If Redis fails, try to find donation by gateway order ID
            order_id = gateway_response.get("razorpay_order_id")
            if order_id:
                donations = db.query(Donation).filter(Donation.status == DonationStatus.PENDING).all()
                for d in donations:
                    if d.payment_metadata.get("gateway_order_id") == order_id:
                        donation = d
                        break
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment session not found or expired"
            )
        
        # Verify payment signature
        order_id = gateway_response.get("razorpay_order_id")
        payment_id = gateway_response.get("razorpay_payment_id")
        signature = gateway_response.get("razorpay_signature")
        
        if not PaymentService._verify_razorpay_signature(order_id, payment_id, signature):
            donation.status = DonationStatus.FAILED
            donation.payment_metadata["error"] = "Invalid signature"
            db.commit()
            
            logger.warning(f"Payment signature verification failed: {donation.id}")
            
            return {
                "donation_id": donation.id,
                "transaction_id": donation.transaction_id,
                "status": DonationStatus.FAILED,
                "amount": donation.amount,
                "currency": donation.currency,
                "payment_method": donation.payment_method,
                "error_message": "Payment verification failed"
            }
        
        # Update donation status
        donation.status = DonationStatus.COMPLETED
        donation.payment_gateway_transaction_id = payment_id
        donation.completed_at = datetime.utcnow().date()
        donation.payment_metadata["gateway_response"] = gateway_response
        donation.payment_metadata["completed_at"] = datetime.utcnow().isoformat()
        
        db.commit()
        db.refresh(donation)
        log_db_operation("UPDATE", "donations", donation.id, {"status": "COMPLETED"})
        
        # Clean up session (ignore errors if Redis unavailable)
        try:
            redis_client.delete(f"payment_session:{donation.id}")
        except Exception as e:
            logger.warning(f"Failed to delete Redis session: {e}")
        
        # Log successful payment
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.PAYMENT_PROCESSED,
            user_id=donation.donor_id,
            user_role=UserRole.DONOR,
            resource_type="donation",
            resource_id=donation.id,
            details={
                "action": "payment_completed",
                "amount": donation.amount,
                "ngo_id": donation.ngo_id,
                "payment_gateway_transaction_id": payment_id
            },
            ip_address="",
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        # Automatically generate receipt (Requirement 6.1, 14.1)
        try:
            from src.services.receipt_service import ReceiptService
            receipt_service = ReceiptService(db)
            receipt = receipt_service.generate_receipt(
                transaction_id=donation.transaction_id,
                language="en"  # TODO: Get from donor preferences
            )
            logger.info(f"Receipt generated automatically: {receipt.id}")
        except Exception as e:
            logger.error(f"Failed to generate receipt for donation {donation.id}: {e}")
            # Don't fail the payment if receipt generation fails
        
        logger.info(f"Payment completed: {donation.id}, gateway txn: {payment_id}")
        
        return {
            "donation_id": donation.id,
            "transaction_id": donation.transaction_id,
            "status": donation.status,
            "amount": donation.amount,
            "currency": donation.currency,
            "payment_method": donation.payment_method,
            "payment_gateway_transaction_id": payment_id,
            "completed_at": donation.completed_at
        }
    
    @staticmethod
    @trace_execution
    def handle_webhook(
        db: Session,
        gateway: str,
        event: str,
        payload: Dict[str, Any],
        signature: Optional[str] = None
    ) -> None:
        """
        Handle webhook from payment gateway
        
        Requirements: 13.4
        """
        logger.info(f"Received webhook from {gateway}: {event}")
        
        if gateway != "razorpay":
            logger.warning(f"Unsupported gateway: {gateway}")
            return
        
        # Verify webhook signature
        if signature and settings.razorpay_webhook_secret:
            try:
                # For webhook verification, we need the raw payload as bytes
                # In the actual API endpoint, you should pass the raw request body
                import json
                payload_bytes = json.dumps(payload, separators=(',', ':')).encode('utf-8')
                
                expected_signature = hmac.new(
                    settings.razorpay_webhook_secret.encode(),
                    payload_bytes,
                    hashlib.sha256
                ).hexdigest()
                
                if not hmac.compare_digest(signature, expected_signature):
                    logger.error("✗ Invalid webhook signature")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid webhook signature"
                    )
                
                logger.info("✓ REAL API: Webhook signature verified")
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Webhook signature verification failed: {e}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid webhook signature"
                )
        else:
            logger.warning("⚠ No webhook signature provided or webhook secret not configured")
            # In production, you should reject webhooks without signatures
            # For development/testing, we'll allow it but log a warning
        
        # Handle different event types
        if event == "payment.captured":
            payment_entity = payload.get("payment", {}).get("entity", {})
            order_id = payment_entity.get("order_id")
            payment_id = payment_entity.get("id")
            
            # Find donation by gateway order ID (query all and filter in Python)
            donations = db.query(Donation).filter(Donation.status == DonationStatus.PENDING).all()
            donation = None
            for d in donations:
                if d.payment_metadata.get("gateway_order_id") == order_id:
                    donation = d
                    break
            
            if donation:
                donation.status = DonationStatus.COMPLETED
                donation.payment_gateway_transaction_id = payment_id
                donation.completed_at = datetime.utcnow().date()
                db.commit()
                logger.info(f"Payment captured via webhook: {donation.id}")
        
        elif event == "payment.failed":
            payment_entity = payload.get("payment", {}).get("entity", {})
            order_id = payment_entity.get("order_id")
            error_description = payment_entity.get("error_description")
            
            # Find donation by gateway order ID
            donations = db.query(Donation).all()
            donation = None
            for d in donations:
                if d.payment_metadata.get("gateway_order_id") == order_id:
                    donation = d
                    break
            
            if donation:
                metadata = donation.payment_metadata.copy() if donation.payment_metadata else {}
                metadata["error"] = error_description
                donation.payment_metadata = metadata
                donation.status = DonationStatus.FAILED
                db.commit()
                logger.warning(f"Payment failed via webhook: {donation.id}, error: {error_description}")
        
        elif event == "refund.processed":
            refund_entity = payload.get("refund", {}).get("entity", {})
            payment_id = refund_entity.get("payment_id")
            
            donation = db.query(Donation).filter(
                Donation.payment_gateway_transaction_id == payment_id
            ).first()
            
            if donation:
                metadata = donation.payment_metadata.copy() if donation.payment_metadata else {}
                metadata["refund"] = refund_entity
                donation.payment_metadata = metadata
                donation.status = DonationStatus.REFUNDED
                db.commit()
                logger.info(f"Refund processed via webhook: {donation.id}")
    
    @staticmethod
    def refund_payment(
        db: Session,
        donation_id: str,
        reason: str,
        amount: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Process refund for a donation
        
        Requirements: 13.5
        """
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        if donation.status != DonationStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only completed donations can be refunded"
            )
        
        # Determine refund amount
        refund_amount = amount if amount else donation.amount
        
        if refund_amount > donation.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Refund amount cannot exceed donation amount"
            )
        
        # Process refund with Razorpay
        try:
            import razorpay
            
            client = razorpay.Client(
                auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
            )
            
            refund_data = {
                'amount': int(refund_amount * 100),  # Convert to paise
                'notes': {
                    'reason': reason,
                    'donation_id': donation_id
                }
            }
            
            refund = client.payment.refund(
                donation.payment_gateway_transaction_id,
                refund_data
            )
            
            refund_id = refund['id']
            logger.info(f"✓ REAL API: Refund created: {refund_id} for payment {donation.payment_gateway_transaction_id}")
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Refund request failed: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Refund failed: {error_msg}"
            )
        
        # Update donation status
        donation.status = DonationStatus.REFUNDED
        donation.payment_metadata["refund"] = {
            "refund_id": refund_id,
            "amount": refund_amount,
            "reason": reason,
            "processed_at": datetime.utcnow().isoformat()
        }
        
        db.commit()
        
        # Log refund
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.PAYMENT_PROCESSED,
            user_id=donation.donor_id,
            user_role=UserRole.DONOR,
            resource_type="donation",
            resource_id=donation_id,
            details={
                "action": "payment_refunded",
                "amount": refund_amount,
                "reason": reason,
                "refund_id": refund_id
            },
            ip_address="",
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"Refund processed: {donation_id}, amount: {refund_amount}")
        
        return {
            "donation_id": donation_id,
            "refund_id": refund_id,
            "amount": refund_amount,
            "status": "processed",
            "processed_at": datetime.utcnow()
        }
    
    @staticmethod
    def retry_payment_with_backoff(
        db: Session,
        donation_id: str,
        attempt: int = 0
    ) -> Dict[str, Any]:
        """
        Retry failed payment with exponential backoff
        
        Requirements: 13.4
        """
        if attempt >= PaymentService.MAX_RETRY_ATTEMPTS:
            logger.error(f"Max retry attempts reached for donation {donation_id}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Payment processing failed after multiple retries"
            )
        
        # Calculate backoff delay
        delay = min(
            PaymentService.INITIAL_RETRY_DELAY * (2 ** attempt),
            PaymentService.MAX_RETRY_DELAY
        )
        
        logger.info(f"Retrying payment {donation_id}, attempt {attempt + 1}, delay {delay}s")
        
        # In production, this would be handled by a background job queue
        # For now, we'll just log the retry attempt
        time.sleep(delay)
        
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        # Update retry metadata
        metadata = donation.payment_metadata.copy() if donation.payment_metadata else {}
        metadata["retry_attempt"] = attempt + 1
        metadata["last_retry_at"] = datetime.utcnow().isoformat()
        donation.payment_metadata = metadata
        donation.status = DonationStatus.PROCESSING
        db.commit()
        
        return {
            "donation_id": donation_id,
            "retry_attempt": attempt + 1,
            "status": "retrying"
        }
    
    @staticmethod
    def process_recurring_payment(
        db: Session,
        recurring_donation_id: str
    ) -> Dict[str, Any]:
        """
        Process a scheduled recurring payment
        
        Requirements: 5.3, 5.4, 6.1, 6.2, 6.3, 6.4, 6.5
        """
        from src.services.scheduling_engine import SchedulingEngine
        
        recurring = db.query(RecurringDonation).filter(
            RecurringDonation.id == recurring_donation_id
        ).first()
        
        if not recurring:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recurring donation not found"
            )
        
        if recurring.status != RecurringStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recurring donation is not active"
            )
        
        # Check if payment is due
        if recurring.next_payment_date > datetime.utcnow().date():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment is not due yet"
            )
        
        # Initiate payment
        try:
            session_data = PaymentService.initiate_payment(
                db=db,
                donor_id=recurring.donor_id,
                ngo_id=recurring.ngo_id,
                amount=recurring.amount,
                currency=recurring.currency,
                payment_method=recurring.payment_method,
                campaign_id=recurring.campaign_id,
                is_recurring=True
            )
            
            # Update recurring donation
            recurring.last_payment_date = datetime.utcnow().date()
            
            # Calculate next payment date using SchedulingEngine
            # This supports all scheduling types including advanced patterns
            try:
                next_date = SchedulingEngine.calculate_next_date(
                    recurring,
                    from_date=recurring.last_payment_date
                )
                recurring.next_payment_date = next_date
            except Exception as calc_error:
                logger.error(f"Error calculating next payment date: {calc_error}")
                # Fallback to simple frequency calculation
                if recurring.frequency == RecurringFrequency.MONTHLY:
                    next_date = recurring.last_payment_date + timedelta(days=30)
                elif recurring.frequency == RecurringFrequency.QUARTERLY:
                    next_date = recurring.last_payment_date + timedelta(days=90)
                else:  # YEARLY
                    next_date = recurring.last_payment_date + timedelta(days=365)
                recurring.next_payment_date = next_date
            
            recurring.failure_count = 0
            
            db.commit()
            
            logger.info(f"Recurring payment processed: {recurring_donation_id}, next payment: {recurring.next_payment_date}")
            
            return session_data
            
        except Exception as e:
            logger.error(f"Recurring payment failed: {recurring_donation_id}, error: {e}")
            
            # Increment failure count
            recurring.failure_count += 1
            
            # Pause recurring donation after 3 failures
            if recurring.failure_count >= 3:
                recurring.status = RecurringStatus.FAILED
                logger.warning(f"Recurring donation paused due to failures: {recurring_donation_id}")
            
            db.commit()
            
            raise
