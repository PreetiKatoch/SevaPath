"""Receipt API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os

from src.database import get_db
from src.schemas.receipt import (
    ReceiptGenerateRequest,
    ReceiptResponse,
    ReceiptDeliveryRequest,
    ReceiptDeliveryResponse,
    ReceiptFilterRequest,
    BulkReceiptDownloadRequest,
    BulkReceiptDownloadResponse
)
from src.services.receipt_service import ReceiptService
from src.middleware.auth import get_current_user
from src.models.donor import Donor
from src.utils.trace_logging import trace_execution, log_api_request


router = APIRouter(prefix="/api/receipts", tags=["receipts"])


@router.post("/generate", response_model=ReceiptResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
def generate_receipt(
    request: ReceiptGenerateRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Generate a receipt for a completed donation
    Requirement 6.1: Automatic receipt generation
    """
    try:
        service = ReceiptService(db)
        receipt = service.generate_receipt(
            transaction_id=request.transaction_id,
            language=request.language
        )
        return receipt
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate receipt: {str(e)}"
        )


@router.get("/{receipt_id}", response_model=ReceiptResponse)
@trace_execution
def get_receipt(
    receipt_id: str,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Get receipt by ID with dasha remedy information
    Requirement 6.3: Receipt retrieval
    Requirement 5.5: Include dasha info if donation is remedy
    """
    service = ReceiptService(db)
    receipt_dict = service.get_receipt_with_dasha_info(receipt_id)
    
    if not receipt_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Receipt {receipt_id} not found"
        )
    
    # Check authorization - donor can only access their own receipts
    if receipt_dict["donor_id"] != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this receipt"
        )
    
    return receipt_dict


@router.get("/{receipt_id}/download")
@trace_execution
def download_receipt(
    receipt_id: str,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Download receipt PDF
    Requirement 6.4: Receipt PDF format
    """
    service = ReceiptService(db)
    receipt = service.get_receipt(receipt_id)
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Receipt {receipt_id} not found"
        )
    
    # Check authorization
    if receipt.donor_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this receipt"
        )
    
    if not receipt.receipt_file_path or not os.path.exists(receipt.receipt_file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt PDF file not found"
        )
    
    return FileResponse(
        path=receipt.receipt_file_path,
        media_type="application/pdf",
        filename=f"receipt_{receipt.transaction_id}.pdf"
    )


@router.get("/donation/{donation_id}/download")
@trace_execution
def download_receipt_by_donation(
    donation_id: str,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Download receipt PDF by donation ID
    Generates receipt if it doesn't exist yet
    Requirement 6.4: Receipt PDF format
    """
    from src.models.donation import Donation, DonationStatus
    
    # Get donation
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    
    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donation {donation_id} not found"
        )
    
    # Check authorization
    if donation.donor_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this donation"
        )
    
    # Check if donation is completed
    if donation.status != DonationStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot generate receipt for donation with status {donation.status}"
        )
    
    service = ReceiptService(db)
    
    # Get or generate receipt
    if donation.receipt_id:
        receipt = service.get_receipt(donation.receipt_id)
    else:
        # Generate receipt if it doesn't exist
        try:
            receipt = service.generate_receipt(
                transaction_id=donation.transaction_id,
                language="en"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate receipt: {str(e)}"
            )
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found"
        )
    
    if not receipt.receipt_file_path or not os.path.exists(receipt.receipt_file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt PDF file not found"
        )
    
    return FileResponse(
        path=receipt.receipt_file_path,
        media_type="application/pdf",
        filename=f"receipt_{receipt.transaction_id}.pdf"
    )


@router.get("", response_model=List[ReceiptResponse])
@trace_execution
def get_receipts(
    ngo_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    financial_year: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Get receipts for the authenticated donor with optional filtering
    Includes dasha remedy information
    Requirement 7.2: Transaction history filtering
    Requirement 5.5: Include dasha info if donation is remedy
    """
    from datetime import datetime
    from typing import Optional
    
    service = ReceiptService(db)
    
    # Parse dates if provided
    parsed_start_date = None
    parsed_end_date = None
    
    try:
        if start_date:
            parsed_start_date = datetime.fromisoformat(start_date).date()
        if end_date:
            parsed_end_date = datetime.fromisoformat(end_date).date()
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {str(e)}"
        )
    
    try:
        receipts = service.get_receipts_with_dasha_info(
            donor_id=current_user.user_id,
            ngo_id=ngo_id,
            start_date=parsed_start_date,
            end_date=parsed_end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            financial_year=financial_year
        )
        
        return receipts
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve receipts: {str(e)}"
        )


@router.post("/filter", response_model=List[ReceiptResponse])
@trace_execution
def filter_receipts(
    filters: ReceiptFilterRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Filter receipts by various criteria (POST version)
    Includes dasha remedy information
    Requirement 7.2: Transaction history filtering
    Requirement 5.5: Include dasha info if donation is remedy
    """
    service = ReceiptService(db)
    
    # Ensure donor can only filter their own receipts
    donor_id = filters.donor_id or current_user.user_id
    if donor_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access other donor's receipts"
        )
    
    receipts = service.get_receipts_with_dasha_info(
        donor_id=donor_id,
        ngo_id=filters.ngo_id,
        start_date=filters.start_date,
        end_date=filters.end_date,
        min_amount=filters.min_amount,
        max_amount=filters.max_amount,
        financial_year=filters.financial_year
    )
    
    return receipts


@router.post("/deliver", response_model=ReceiptDeliveryResponse)
@trace_execution
def deliver_receipt(
    request: ReceiptDeliveryRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Deliver receipt via email and/or WhatsApp
    Requirement 7.4: Receipt delivery options
    """
    service = ReceiptService(db)
    receipt = service.get_receipt(request.receipt_id)
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Receipt {request.receipt_id} not found"
        )
    
    # Check authorization
    if receipt.donor_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to deliver this receipt"
        )
    
    try:
        delivery_status = service.deliver_receipt(
            receipt_id=request.receipt_id,
            channels=[ch.value for ch in request.channels],
            email=request.email,
            phone=request.phone
        )
        
        return ReceiptDeliveryResponse(
            receipt_id=request.receipt_id,
            delivery_status=delivery_status,
            message="Receipt delivery initiated"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to deliver receipt: {str(e)}"
        )


@router.post("/bulk-download")
@trace_execution
def bulk_download_receipts(
    request: BulkReceiptDownloadRequest,
    db: Session = Depends(get_db),
    current_user: Donor = Depends(get_current_user)
):
    """
    Download multiple receipts as a zip archive
    Requirement 7.5: Bulk receipt download
    """
    from src.models.receipt import Receipt
    
    service = ReceiptService(db)
    
    # Verify all receipts belong to current user
    receipts = db.query(Receipt).filter(
        Receipt.id.in_(request.receipt_ids)
    ).all()
    
    for receipt in receipts:
        if receipt.donor_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to download some receipts"
            )
    
    try:
        archive_path = service.bulk_download(request.receipt_ids)
        
        if not os.path.exists(archive_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Archive file not found"
            )
        
        return FileResponse(
            path=archive_path,
            media_type="application/zip",
            filename=os.path.basename(archive_path)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create archive: {str(e)}"
        )
