"""Analytics schemas for NGO donation reporting"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from enum import Enum


class TimeWindow(str, Enum):
    """Time window options for analytics"""
    LAST_7_DAYS = "last_7_days"
    LAST_30_DAYS = "last_30_days"
    LAST_90_DAYS = "last_90_days"
    LAST_YEAR = "last_year"
    CUSTOM = "custom"


class ExportFormat(str, Enum):
    """Export format options"""
    CSV = "csv"
    PDF = "pdf"


class AnalyticsFilters(BaseModel):
    """Filters for analytics queries"""
    time_window: Optional[TimeWindow] = Field(None, description="Predefined time window")
    start_date: Optional[date] = Field(None, description="Custom start date")
    end_date: Optional[date] = Field(None, description="Custom end date")
    campaign_id: Optional[str] = Field(None, description="Filter by specific campaign")
    city: Optional[str] = Field(None, description="Filter by donor city")
    state: Optional[str] = Field(None, description="Filter by donor state")


class CampaignMetrics(BaseModel):
    """Metrics for a specific campaign"""
    campaign_id: str
    campaign_name: str
    total_donations: float
    donor_count: int
    average_donation: float
    target_amount: float
    progress_percentage: float
    status: str


class RegionalMetrics(BaseModel):
    """Donation metrics by region"""
    region: str  # city or state
    total_donations: float
    donor_count: int
    average_donation: float


class TimeSeriesDataPoint(BaseModel):
    """Single data point in time series"""
    date: date
    total_donations: float
    donation_count: int
    donor_count: int


class AnalyticsReport(BaseModel):
    """Comprehensive analytics report for an NGO"""
    ngo_id: str
    ngo_name: str
    period_start: date
    period_end: date
    
    # Overall metrics
    total_donations: float
    total_donor_count: int
    average_donation: float
    total_transaction_count: int
    
    # Campaign breakdown
    campaign_metrics: List[CampaignMetrics]
    
    # Regional breakdown
    regional_metrics: List[RegionalMetrics]
    
    # Time series data
    time_series: List[TimeSeriesDataPoint]
    
    # Top donors (anonymized if privacy enabled)
    top_donation_amounts: List[float]


class AnalyticsExportRequest(BaseModel):
    """Request for exporting analytics data"""
    format: ExportFormat
    filters: Optional[AnalyticsFilters] = None


class AnalyticsExportResponse(BaseModel):
    """Response containing exported analytics data"""
    format: ExportFormat
    file_url: Optional[str] = None
    file_content: Optional[str] = None  # Base64 encoded for PDF, CSV text for CSV
    generated_at: date
