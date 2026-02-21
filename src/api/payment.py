"""Payment API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional
import logging

from src.database import get_db
from src.schemas.payment import (
    PaymentInitiationRequest,
    PaymentSessionResponse,
    PaymentConfirmationRequest,
    PaymentResult,
    WebhookPayload,
    RefundRequest,
    RefundResult,
    PaymentRetryRequest
)
from src.services.payment_service import PaymentService
from src.middleware.auth import get_current_user
from src.models.donor import Donor
from src.utils.trace_logging import trace_execution, log_api_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.post("/initiate", response_model=PaymentSessionResponse)
@trace_execution
def initiate_payment(
    request: PaymentInitiationRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Initiate a payment and create payment session
    
    Requirements: 13.1, 13.2, 13.3
    
    This endpoint:
    - Creates a donation record
    - Generates payment session with gateway
    - Returns session details for client-side payment processing
    - Implements idempotency to prevent duplicate charges
    """
    try:
        # Ensure donor_id matches authenticated user
        if request.donor_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot initiate payment for another donor"
            )
        
        session_data = PaymentService.initiate_payment(
            db=db,
            donor_id=request.donor_id,
            ngo_id=request.ngo_id,
            amount=request.amount,
            currency=request.currency,
            payment_method=request.payment_method,
            campaign_id=request.campaign_id,
            is_recurring=request.is_recurring,
            recurring_frequency=request.recurring_frequency,
            idempotency_key=request.idempotency_key
        )
        
        return PaymentSessionResponse(**session_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error initiating payment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initiate payment"
        )


@router.post("/confirm", response_model=PaymentResult)
@trace_execution
def confirm_payment(
    request: PaymentConfirmationRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Confirm payment after gateway processing
    
    Requirements: 13.4, 13.5
    
    This endpoint:
    - Verifies payment signature from gateway
    - Updates donation status
    - Returns payment result
    """
    try:
        result = PaymentService.process_payment(
            db=db,
            session_id=request.session_id,
            gateway_response=request.payment_gateway_response
        )
        
        return PaymentResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error confirming payment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to confirm payment"
        )


@router.post("/webhook/{gateway}")
@trace_execution
def payment_webhook(
    gateway: str,
    payload: WebhookPayload,
    db: Session = Depends(get_db),
    x_razorpay_signature: Optional[str] = Header(None)
):
    """
    Handle webhook from payment gateway
    
    Requirements: 13.4
    
    This endpoint:
    - Receives payment status updates from gateway
    - Verifies webhook signature
    - Updates donation status accordingly
    """
    try:
        PaymentService.handle_webhook(
            db=db,
            gateway=gateway,
            event=payload.event,
            payload=payload.payload,
            signature=x_razorpay_signature or payload.signature
        )
        
        return {"status": "success", "message": "Webhook processed"}
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        # Return 200 to prevent gateway from retrying
        return {"status": "error", "message": str(e)}


@router.post("/refund", response_model=RefundResult)
@trace_execution
def refund_payment(
    request: RefundRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Process refund for a donation
    
    Requirements: 13.5
    
    This endpoint:
    - Validates refund eligibility
    - Processes refund with gateway
    - Updates donation status
    """
    try:
        result = PaymentService.refund_payment(
            db=db,
            donation_id=request.donation_id,
            reason=request.reason,
            amount=request.amount
        )
        
        return RefundResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing refund: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process refund"
        )


@router.post("/retry", response_model=PaymentResult)
@trace_execution
def retry_payment(
    request: PaymentRetryRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Retry a failed payment
    
    Requirements: 13.4
    
    This endpoint:
    - Implements exponential backoff for retries
    - Allows changing payment method
    - Returns updated payment status
    """
    try:
        # Get donation to verify ownership
        from src.models.donation import Donation
        donation = db.query(Donation).filter(Donation.id == request.donation_id).first()
        
        if not donation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donation not found"
            )
        
        if donation.donor_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot retry payment for another donor"
            )
        
        # Get retry attempt from metadata
        attempt = donation.payment_metadata.get("retry_attempt", 0)
        
        result = PaymentService.retry_payment_with_backoff(
            db=db,
            donation_id=request.donation_id,
            attempt=attempt
        )
        
        return PaymentResult(
            donation_id=result["donation_id"],
            transaction_id=donation.transaction_id,
            status=donation.status,
            amount=donation.amount,
            currency=donation.currency,
            payment_method=donation.payment_method
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrying payment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retry payment"
        )


@router.get("/session/{donation_id}")
@trace_execution
def get_payment_session(
    donation_id: str,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Get payment session details
    
    This endpoint retrieves session information for a donation
    """
    try:
        from src.redis_client import redis_client
        
        session_data = redis_client.get(f"payment_session:{donation_id}")
        
        if not session_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment session not found or expired"
            )
        
        return session_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving payment session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payment session"
        )
