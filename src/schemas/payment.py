"""Payment schemas for request/response validation"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from src.models.donation import PaymentMethod, DonationStatus


class PaymentInitiationRequest(BaseModel):
    """Request to initiate a payment"""
    donor_id: str = Field(..., description="Donor ID")
    ngo_id: str = Field(..., description="NGO ID")
    amount: float = Field(..., gt=0, description="Donation amount")
    currency: str = Field(default="INR", description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method")
    campaign_id: Optional[str] = Field(None, description="Campaign ID if donating to a campaign")
    is_recurring: bool = Field(default=False, description="Whether this is a recurring donation")
    recurring_frequency: Optional[str] = Field(None, description="Frequency for recurring donations")
    idempotency_key: Optional[str] = Field(None, description="Idempotency key to prevent duplicate charges")


class PaymentSessionResponse(BaseModel):
    """Response containing payment session details"""
    session_id: str = Field(..., description="Payment session ID")
    donation_id: str = Field(..., description="Donation record ID")
    payment_gateway: str = Field(..., description="Payment gateway name")
    gateway_order_id: str = Field(..., description="Payment gateway order ID")
    amount: float = Field(..., description="Amount to be paid")
    currency: str = Field(..., description="Currency code")
    payment_url: Optional[str] = Field(None, description="Payment URL for redirect")
    gateway_key: Optional[str] = Field(None, description="Gateway public key for client-side integration")
    expires_at: datetime = Field(..., description="Session expiration time")


class PaymentConfirmationRequest(BaseModel):
    """Request to confirm a payment"""
    session_id: str = Field(..., description="Payment session ID")
    payment_gateway_response: Dict[str, Any] = Field(..., description="Payment gateway response data")


class PaymentResult(BaseModel):
    """Result of payment processing"""
    donation_id: str = Field(..., description="Donation ID")
    transaction_id: str = Field(..., description="Transaction ID")
    status: DonationStatus = Field(..., description="Payment status")
    amount: float = Field(..., description="Amount paid")
    currency: str = Field(..., description="Currency code")
    payment_method: PaymentMethod = Field(..., description="Payment method used")
    payment_gateway_transaction_id: Optional[str] = Field(None, description="Gateway transaction ID")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    error_message: Optional[str] = Field(None, description="Error message if failed")


class WebhookPayload(BaseModel):
    """Webhook payload from payment gateway"""
    event: str = Field(..., description="Event type")
    payload: Dict[str, Any] = Field(..., description="Event payload")
    signature: Optional[str] = Field(None, description="Webhook signature for verification")


class RefundRequest(BaseModel):
    """Request to refund a payment"""
    donation_id: str = Field(..., description="Donation ID to refund")
    reason: str = Field(..., description="Reason for refund")
    amount: Optional[float] = Field(None, description="Partial refund amount (full refund if not specified)")


class RefundResult(BaseModel):
    """Result of refund processing"""
    donation_id: str = Field(..., description="Donation ID")
    refund_id: str = Field(..., description="Refund ID from gateway")
    amount: float = Field(..., description="Refunded amount")
    status: str = Field(..., description="Refund status")
    processed_at: datetime = Field(..., description="Refund processing timestamp")


class PaymentRetryRequest(BaseModel):
    """Request to retry a failed payment"""
    donation_id: str = Field(..., description="Donation ID to retry")
    payment_method: Optional[PaymentMethod] = Field(None, description="New payment method if changing")
