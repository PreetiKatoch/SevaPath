"""Analytics service for NGO donation reporting"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import date, timedelta
from typing import Optional, List, Dict
import csv
import io
from collections import defaultdict

from src.models.donation import Donation, DonationStatus
from src.models.campaign import Campaign
from src.models.ngo import NGO
from src.models.donor import Donor
from src.schemas.analytics import (
    AnalyticsFilters,
    AnalyticsReport,
    CampaignMetrics,
    RegionalMetrics,
    TimeSeriesDataPoint,
    TimeWindow,
    ExportFormat,
    AnalyticsExportResponse
)


class AnalyticsService:
    """Service for generating analytics and reports"""
    
    @staticmethod
    def _get_date_range(filters: Optional[AnalyticsFilters]) -> tuple[date, date]:
        """Calculate date range from filters"""
        if not filters:
            # Default to last 30 days
            end_date = date.today()
            start_date = end_date - timedelta(days=30)
            return start_date, end_date
        
        # Custom date range takes precedence
        if filters.start_date and filters.end_date:
            return filters.start_date, filters.end_date
        
        # Use time window
        end_date = date.today()
        if filters.time_window == TimeWindow.LAST_7_DAYS:
            start_date = end_date - timedelta(days=7)
        elif filters.time_window == TimeWindow.LAST_30_DAYS:
            start_date = end_date - timedelta(days=30)
        elif filters.time_window == TimeWindow.LAST_90_DAYS:
            start_date = end_date - timedelta(days=90)
        elif filters.time_window == TimeWindow.LAST_YEAR:
            start_date = end_date - timedelta(days=365)
        else:
            # Default to last 30 days
            start_date = end_date - timedelta(days=30)
        
        return start_date, end_date
    
    @staticmethod
    def _build_donation_query(
        db: Session,
        ngo_id: str,
        start_date: date,
        end_date: date,
        filters: Optional[AnalyticsFilters] = None
    ):
        """Build base query for donations with filters"""
        query = db.query(Donation).filter(
            Donation.ngo_id == ngo_id,
            Donation.status == DonationStatus.COMPLETED,
            Donation.completed_at >= start_date,
            Donation.completed_at <= end_date
        )
        
        if filters:
            if filters.campaign_id:
                query = query.filter(Donation.campaign_id == filters.campaign_id)
            
            # Regional filters require joining with donor
            if filters.city or filters.state:
                query = query.join(Donor, Donation.donor_id == Donor.id)
                if filters.city:
                    query = query.filter(Donor.address.contains(filters.city))
                if filters.state:
                    query = query.filter(Donor.address.contains(filters.state))
        
        return query
    
    @staticmethod
    def get_analytics_report(
        db: Session,
        ngo_id: str,
        filters: Optional[AnalyticsFilters] = None
    ) -> AnalyticsReport:
        """
        Generate comprehensive analytics report for an NGO
        Requirements: 17.1, 17.2, 17.3, 17.5
        """
        # Get NGO details
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        if not ngo:
            raise ValueError(f"NGO with id {ngo_id} not found")
        
        # Calculate date range
        start_date, end_date = AnalyticsService._get_date_range(filters)
        
        # Build base query
        base_query = AnalyticsService._build_donation_query(
            db, ngo_id, start_date, end_date, filters
        )
        
        # Overall metrics
        donations = base_query.all()
        total_donations = sum(d.amount for d in donations)
        total_transaction_count = len(donations)
        unique_donors = set(d.donor_id for d in donations)
        total_donor_count = len(unique_donors)
        average_donation = total_donations / total_transaction_count if total_transaction_count > 0 else 0.0
        
        # Campaign metrics
        campaign_metrics = AnalyticsService._get_campaign_metrics(
            db, ngo_id, start_date, end_date, filters
        )
        
        # Regional metrics
        regional_metrics = AnalyticsService._get_regional_metrics(
            db, ngo_id, start_date, end_date, filters
        )
        
        # Time series data
        time_series = AnalyticsService._get_time_series(
            db, ngo_id, start_date, end_date, filters
        )
        
        # Top donation amounts (anonymized)
        top_amounts = sorted([d.amount for d in donations], reverse=True)[:10]
        
        return AnalyticsReport(
            ngo_id=ngo_id,
            ngo_name=ngo.name,
            period_start=start_date,
            period_end=end_date,
            total_donations=total_donations,
            total_donor_count=total_donor_count,
            average_donation=average_donation,
            total_transaction_count=total_transaction_count,
            campaign_metrics=campaign_metrics,
            regional_metrics=regional_metrics,
            time_series=time_series,
            top_donation_amounts=top_amounts
        )
    
    @staticmethod
    def _get_campaign_metrics(
        db: Session,
        ngo_id: str,
        start_date: date,
        end_date: date,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[CampaignMetrics]:
        """
        Get metrics broken down by campaign
        Requirement: 17.3
        """
        # Get all campaigns for this NGO
        campaigns_query = db.query(Campaign).filter(Campaign.ngo_id == ngo_id)
        
        if filters and filters.campaign_id:
            campaigns_query = campaigns_query.filter(Campaign.id == filters.campaign_id)
        
        campaigns = campaigns_query.all()
        
        metrics = []
        for campaign in campaigns:
            # Get donations for this campaign in the date range
            donations = db.query(Donation).filter(
                Donation.campaign_id == campaign.id,
                Donation.status == DonationStatus.COMPLETED,
                Donation.completed_at >= start_date,
                Donation.completed_at <= end_date
            ).all()
            
            if not donations:
                # Include campaigns with no donations in the period
                metrics.append(CampaignMetrics(
                    campaign_id=campaign.id,
                    campaign_name=campaign.name,
                    total_donations=0.0,
                    donor_count=0,
                    average_donation=0.0,
                    target_amount=campaign.target_amount,
                    progress_percentage=0.0,
                    status=campaign.status.value
                ))
                continue
            
            total = sum(d.amount for d in donations)
            donor_count = len(set(d.donor_id for d in donations))
            avg = total / len(donations) if donations else 0.0
            progress = (campaign.current_amount / campaign.target_amount * 100) if campaign.target_amount > 0 else 0.0
            
            metrics.append(CampaignMetrics(
                campaign_id=campaign.id,
                campaign_name=campaign.name,
                total_donations=total,
                donor_count=donor_count,
                average_donation=avg,
                target_amount=campaign.target_amount,
                progress_percentage=progress,
                status=campaign.status.value
            ))
        
        return metrics
    
    @staticmethod
    def _get_regional_metrics(
        db: Session,
        ngo_id: str,
        start_date: date,
        end_date: date,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[RegionalMetrics]:
        """
        Get metrics aggregated by donor location
        Requirement: 17.5
        """
        # Get all completed donations with donor information
        donations = db.query(Donation, Donor).join(
            Donor, Donation.donor_id == Donor.id
        ).filter(
            Donation.ngo_id == ngo_id,
            Donation.status == DonationStatus.COMPLETED,
            Donation.completed_at >= start_date,
            Donation.completed_at <= end_date
        ).all()
        
        # Aggregate by region (extracted from address)
        regional_data = defaultdict(lambda: {"total": 0.0, "donors": set(), "count": 0})
        
        for donation, donor in donations:
            # Extract region from address (simplified - in production, use proper geocoding)
            region = "Unknown"
            if donor.address:
                # Try to extract city/state from address
                # This is a simplified approach - production should use proper address parsing
                address_parts = donor.address.split(",")
                if len(address_parts) >= 2:
                    region = address_parts[-2].strip()  # Assume second-to-last is city/state
                elif len(address_parts) == 1:
                    region = address_parts[0].strip()
            
            regional_data[region]["total"] += donation.amount
            regional_data[region]["donors"].add(donor.id)
            regional_data[region]["count"] += 1
        
        # Convert to list of RegionalMetrics
        metrics = []
        for region, data in regional_data.items():
            avg = data["total"] / data["count"] if data["count"] > 0 else 0.0
            metrics.append(RegionalMetrics(
                region=region,
                total_donations=data["total"],
                donor_count=len(data["donors"]),
                average_donation=avg
            ))
        
        # Sort by total donations descending
        metrics.sort(key=lambda x: x.total_donations, reverse=True)
        
        return metrics
    
    @staticmethod
    def _get_time_series(
        db: Session,
        ngo_id: str,
        start_date: date,
        end_date: date,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[TimeSeriesDataPoint]:
        """
        Get time series data for donations
        Enables real-time donation tracking (Requirement 17.1)
        """
        # Query donations grouped by date
        query = db.query(
            Donation.completed_at,
            func.sum(Donation.amount).label('total'),
            func.count(Donation.id).label('count'),
            func.count(func.distinct(Donation.donor_id)).label('unique_donors')
        ).filter(
            Donation.ngo_id == ngo_id,
            Donation.status == DonationStatus.COMPLETED,
            Donation.completed_at >= start_date,
            Donation.completed_at <= end_date
        ).group_by(Donation.completed_at).order_by(Donation.completed_at)
        
        if filters and filters.campaign_id:
            query = query.filter(Donation.campaign_id == filters.campaign_id)
        
        results = query.all()
        
        # Convert to time series data points
        time_series = []
        for row in results:
            time_series.append(TimeSeriesDataPoint(
                date=row.completed_at,
                total_donations=float(row.total or 0),
                donation_count=int(row.count or 0),
                donor_count=int(row.unique_donors or 0)
            ))
        
        return time_series
    
    @staticmethod
    def export_analytics(
        db: Session,
        ngo_id: str,
        export_format: ExportFormat,
        filters: Optional[AnalyticsFilters] = None
    ) -> AnalyticsExportResponse:
        """
        Export analytics data in CSV or PDF format
        Requirement: 17.4
        """
        # Get the analytics report
        report = AnalyticsService.get_analytics_report(db, ngo_id, filters)
        
        if export_format == ExportFormat.CSV:
            csv_content = AnalyticsService._generate_csv(report)
            return AnalyticsExportResponse(
                format=ExportFormat.CSV,
                file_content=csv_content,
                generated_at=date.today()
            )
        elif export_format == ExportFormat.PDF:
            # For PDF, we would use a library like ReportLab or WeasyPrint
            # For now, return a placeholder
            pdf_content = AnalyticsService._generate_pdf_placeholder(report)
            return AnalyticsExportResponse(
                format=ExportFormat.PDF,
                file_content=pdf_content,
                generated_at=date.today()
            )
        else:
            raise ValueError(f"Unsupported export format: {export_format}")
    
    @staticmethod
    def _generate_csv(report: AnalyticsReport) -> str:
        """Generate CSV export of analytics data"""
        output = io.StringIO()
        
        # Write summary section
        writer = csv.writer(output)
        writer.writerow(["NGO Analytics Report"])
        writer.writerow(["NGO Name", report.ngo_name])
        writer.writerow(["Period", f"{report.period_start} to {report.period_end}"])
        writer.writerow([])
        
        # Overall metrics
        writer.writerow(["Overall Metrics"])
        writer.writerow(["Total Donations", report.total_donations])
        writer.writerow(["Total Donors", report.total_donor_count])
        writer.writerow(["Average Donation", report.average_donation])
        writer.writerow(["Total Transactions", report.total_transaction_count])
        writer.writerow([])
        
        # Campaign metrics
        writer.writerow(["Campaign Metrics"])
        writer.writerow(["Campaign Name", "Total Donations", "Donor Count", "Average Donation", "Target", "Progress %", "Status"])
        for cm in report.campaign_metrics:
            writer.writerow([
                cm.campaign_name,
                cm.total_donations,
                cm.donor_count,
                cm.average_donation,
                cm.target_amount,
                cm.progress_percentage,
                cm.status
            ])
        writer.writerow([])
        
        # Regional metrics
        writer.writerow(["Regional Metrics"])
        writer.writerow(["Region", "Total Donations", "Donor Count", "Average Donation"])
        for rm in report.regional_metrics:
            writer.writerow([rm.region, rm.total_donations, rm.donor_count, rm.average_donation])
        writer.writerow([])
        
        # Time series
        writer.writerow(["Time Series Data"])
        writer.writerow(["Date", "Total Donations", "Donation Count", "Donor Count"])
        for ts in report.time_series:
            writer.writerow([ts.date, ts.total_donations, ts.donation_count, ts.donor_count])
        
        return output.getvalue()
    
    @staticmethod
    def _generate_pdf_placeholder(report: AnalyticsReport) -> str:
        """Generate PDF export placeholder (base64 encoded)"""
        # In production, use ReportLab or WeasyPrint to generate actual PDF
        # For now, return a simple text representation as base64
        import base64
        
        content = f"""
NGO Analytics Report
====================

NGO: {report.ngo_name}
Period: {report.period_start} to {report.period_end}

Overall Metrics:
- Total Donations: {report.total_donations}
- Total Donors: {report.total_donor_count}
- Average Donation: {report.average_donation}
- Total Transactions: {report.total_transaction_count}

Campaign Metrics:
"""
        for cm in report.campaign_metrics:
            content += f"\n{cm.campaign_name}: {cm.total_donations} ({cm.progress_percentage}% of target)\n"
        
        content += "\nRegional Breakdown:\n"
        for rm in report.regional_metrics:
            content += f"{rm.region}: {rm.total_donations} from {rm.donor_count} donors\n"
        
        # Encode as base64
        return base64.b64encode(content.encode()).decode()
