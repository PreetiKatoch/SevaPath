"""Analytics API endpoints for NGO reporting"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from src.database import get_db
from src.middleware.auth import get_current_user, require_role
from src.models.role import UserRole
from src.schemas.analytics import (
    AnalyticsFilters,
    AnalyticsReport,
    AnalyticsExportRequest,
    AnalyticsExportResponse,
    ExportFormat
)
from src.services.analytics_service import AnalyticsService
from src.utils.trace_logging import trace_execution, log_api_request

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/ngo/{ngo_id}", response_model=AnalyticsReport)
@trace_execution
async def get_ngo_analytics(
    ngo_id: str,
    time_window: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    campaign_id: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get comprehensive analytics report for an NGO
    
    Requirements: 17.1, 17.2, 17.3, 17.5
    
    - **ngo_id**: NGO identifier
    - **time_window**: Predefined time window (last_7_days, last_30_days, last_90_days, last_year)
    - **start_date**: Custom start date (YYYY-MM-DD)
    - **end_date**: Custom end date (YYYY-MM-DD)
    - **campaign_id**: Filter by specific campaign
    - **city**: Filter by donor city
    - **state**: Filter by donor state
    """
    # Verify user has access to this NGO's analytics
    # NGO users can only access their own analytics
    if current_user["role"] == UserRole.NGO.value and current_user["user_id"] != ngo_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access analytics for your own NGO"
        )
    
    # Build filters
    filters = None
    if any([time_window, start_date, end_date, campaign_id, city, state]):
        from datetime import date as date_type
        filters = AnalyticsFilters(
            time_window=time_window,
            start_date=date_type.fromisoformat(start_date) if start_date else None,
            end_date=date_type.fromisoformat(end_date) if end_date else None,
            campaign_id=campaign_id,
            city=city,
            state=state
        )
    
    try:
        report = AnalyticsService.get_analytics_report(db, ngo_id, filters)
        return report
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate analytics report: {str(e)}"
        )


@router.post("/ngo/{ngo_id}/export", response_model=AnalyticsExportResponse)
@trace_execution
async def export_ngo_analytics(
    ngo_id: str,
    export_request: AnalyticsExportRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Export analytics data in CSV or PDF format
    
    Requirement: 17.4
    
    - **ngo_id**: NGO identifier
    - **export_request**: Export format and filters
    """
    # Verify user has access to this NGO's analytics
    if current_user["role"] == UserRole.NGO.value and current_user["user_id"] != ngo_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only export analytics for your own NGO"
        )
    
    try:
        export_response = AnalyticsService.export_analytics(
            db,
            ngo_id,
            export_request.format,
            export_request.filters
        )
        return export_response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export analytics: {str(e)}"
        )


@router.get("/ngo/{ngo_id}/realtime")
@trace_execution
async def get_realtime_donations(
    ngo_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get real-time donation tracking for today
    
    Requirement: 17.1 - Real-time donation tracking
    
    - **ngo_id**: NGO identifier
    """
    # Verify user has access
    if current_user["role"] == UserRole.NGO.value and current_user["user_id"] != ngo_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access analytics for your own NGO"
        )
    
    from datetime import date
    from src.schemas.analytics import TimeWindow
    
    # Get today's data
    filters = AnalyticsFilters(
        start_date=date.today(),
        end_date=date.today()
    )
    
    try:
        report = AnalyticsService.get_analytics_report(db, ngo_id, filters)
        
        # Return simplified real-time metrics
        return {
            "ngo_id": ngo_id,
            "date": date.today(),
            "total_donations_today": report.total_donations,
            "donation_count_today": report.total_transaction_count,
            "donor_count_today": report.total_donor_count,
            "average_donation_today": report.average_donation,
            "time_series": report.time_series
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get real-time data: {str(e)}"
        )
