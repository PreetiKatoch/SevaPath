"""Public Causes API - For NGO registration dropdown"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from src.database import get_db
from src.services.cause_service import CauseService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/causes", tags=["Causes"])


class CauseResponse(BaseModel):
    """Response schema for public cause"""
    id: str
    cause_code: str
    display_name: str
    description: str | None
    display_order: int


@router.get("", response_model=List[CauseResponse])
async def get_active_causes(db: Session = Depends(get_db)):
    """
    Get all active causes for NGO registration dropdown (PUBLIC endpoint)
    
    Returns only active causes, ordered by display_order
    
    Requirements: BR-6.1
    """
    try:
        cause_service = CauseService(db)
        
        # Get only active causes
        causes = cause_service.get_active_causes()
        
        # Convert to response format
        cause_responses = [
            CauseResponse(
                id=cause.id,
                cause_code=cause.cause_code,
                display_name=cause.display_name,
                description=cause.description,
                display_order=cause.display_order
            )
            for cause in causes
        ]
        
        logger.info(f"Public causes endpoint accessed: returned {len(causes)} active causes")
        
        return cause_responses
    
    except Exception as e:
        logger.error(f"Error fetching active causes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch causes: {str(e)}"
        )
