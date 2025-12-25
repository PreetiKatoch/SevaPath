"""Tests for analytics and reporting system"""
import pytest
import uuid
from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session

from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.campaign import Campaign, CampaignStatus
from src.services.analytics_service import AnalyticsService
from src.schemas.analytics import (
    AnalyticsFilters,
    TimeWindow,
    ExportFormat
)


@pytest.fixture
def donor(db_session: Session):
    """Create a test donor"""
    from src.utils.auth import hash_password
    
    donor = Donor(
        id=str(uuid.uuid4()),
        pan="ABCDE1234F",
        aadhaar="123456789012",
        name="Test Donor",
        email="donor@test.com",
        phone_number="9876543210",
        address="Mumbai, Maharashtra",
        preferred_language="en",
        password_hash=hash_password("TestPassword123!")
    )
    db_session.add(donor)
    db_session.commit()
    return donor


@pytest.fixture
def donor2(db_session: Session):
    """Create a second test donor"""
    from src.utils.auth import hash_password
    
    donor = Donor(
        id=str(uuid.uuid4()),
        pan="FGHIJ5678K",
        aadhaar="987654321098",
        name="Test Donor 2",
        email="donor2@test.com",
        phone_number="9876543211",
        address="Delhi, Delhi",
        preferred_language="en",
        password_hash=hash_password("TestPassword123!")
    )
    db_session.add(donor)
    db_session.commit()
    return donor


@pytest.fixture
def ngo(db_session: Session):
    """Create a test NGO"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG123456",
        pan="ABCDE1234N",
        name="Test NGO",
        description="Test NGO for analytics testing",
        address="456 NGO Street",
        phone_number="9876543211",
        city="Mumbai",
        state="Maharashtra",
        causes=["education", "health"],
        status=NGOStatus.APPROVED,
        bank_account={
            "account_number": "1234567890",
            "ifsc_code": "SBIN0001234",
            "account_holder_name": "Test NGO",
            "bank_name": "State Bank of India"
        }
    )
    db_session.add(ngo)
    db_session.commit()
    return ngo


@pytest.fixture
def campaign(db_session: Session, ngo: NGO):
    """Create a test campaign"""
    campaign = Campaign(
        id=str(uuid.uuid4()),
        ngo_id=ngo.id,
        name="Education Campaign",
        description="Test campaign for analytics",
        cause="education",
        target_amount=100000.0,
        current_amount=15000.0,
        start_date=date.today() - timedelta(days=30),
        end_date=date.today() + timedelta(days=30),
        status=CampaignStatus.ACTIVE
    )
    db_session.add(campaign)
    db_session.commit()
    return campaign


@pytest.fixture
def campaign2(db_session: Session, ngo: NGO):
    """Create a second test campaign"""
    campaign = Campaign(
        id=str(uuid.uuid4()),
        ngo_id=ngo.id,
        name="Health Campaign",
        description="Second test campaign",
        cause="health",
        target_amount=50000.0,
        current_amount=5000.0,
        start_date=date.today() - timedelta(days=15),
        end_date=date.today() + timedelta(days=15),
        status=CampaignStatus.ACTIVE
    )
    db_session.add(campaign)
    db_session.commit()
    return campaign


@pytest.fixture
def completed_donations(db_session: Session, donor: Donor, donor2: Donor, ngo: NGO, campaign: Campaign, campaign2: Campaign):
    """Create multiple completed donations for testing"""
    donations = []
    
    # Campaign 1 donations
    for i in range(5):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor.id if i % 2 == 0 else donor2.id,
            ngo_id=ngo.id,
            campaign_id=campaign.id,
            amount=1000.0 + (i * 500),
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=date.today() - timedelta(days=i),
            is_recurring=False
        )
        donations.append(donation)
        db_session.add(donation)
    
    # Campaign 2 donations
    for i in range(3):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            campaign_id=campaign2.id,
            amount=2000.0,
            currency="INR",
            payment_method=PaymentMethod.GOOGLE_PAY,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=date.today() - timedelta(days=i),
            is_recurring=False
        )
        donations.append(donation)
        db_session.add(donation)
    
    # Donations without campaign
    for i in range(2):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor2.id,
            ngo_id=ngo.id,
            campaign_id=None,
            amount=500.0,
            currency="INR",
            payment_method=PaymentMethod.PAYTM,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=date.today() - timedelta(days=i + 10),
            is_recurring=False
        )
        donations.append(donation)
        db_session.add(donation)
    
    db_session.commit()
    return donations


class TestAnalyticsTimeWindowFiltering:
    """Test analytics time window filtering (Requirement 17.2)"""
    
    def test_default_time_window(self, db_session: Session, ngo: NGO, completed_donations):
        """Test analytics with default time window (last 30 days)"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        assert report.ngo_id == ngo.id
        assert report.ngo_name == ngo.name
        assert report.total_transaction_count == 10  # All donations within 30 days
        assert report.total_donations > 0
    
    def test_last_7_days_window(self, db_session: Session, ngo: NGO, completed_donations):
        """Test analytics with last 7 days window"""
        filters = AnalyticsFilters(time_window=TimeWindow.LAST_7_DAYS)
        report = AnalyticsService.get_analytics_report(db_session, ngo.id, filters)
        
        # Should include donations from last 7 days
        assert report.total_transaction_count >= 5  # At least the recent ones
        assert report.period_start == date.today() - timedelta(days=7)
        assert report.period_end == date.today()
    
    def test_custom_date_range(self, db_session: Session, ngo: NGO, completed_donations):
        """Test analytics with custom date range"""
        start = date.today() - timedelta(days=5)
        end = date.today()
        
        filters = AnalyticsFilters(start_date=start, end_date=end)
        report = AnalyticsService.get_analytics_report(db_session, ngo.id, filters)
        
        assert report.period_start == start
        assert report.period_end == end
        assert report.total_transaction_count >= 3


class TestCampaignAnalytics:
    """Test campaign analytics completeness (Requirement 17.3)"""
    
    def test_campaign_metrics_completeness(self, db_session: Session, ngo: NGO, completed_donations, campaign: Campaign, campaign2: Campaign):
        """
        Test that campaign analytics include all required fields
        Property 40: Campaign analytics completeness
        """
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Should have metrics for both campaigns
        assert len(report.campaign_metrics) >= 2
        
        # Check each campaign metric has all required fields
        for cm in report.campaign_metrics:
            assert cm.campaign_id is not None
            assert cm.campaign_name is not None
            assert cm.total_donations >= 0
            assert cm.donor_count >= 0
            assert cm.average_donation >= 0
            assert cm.target_amount > 0
            assert cm.progress_percentage >= 0
            assert cm.status is not None
    
    def test_campaign_filter(self, db_session: Session, ngo: NGO, completed_donations, campaign: Campaign):
        """Test filtering analytics by specific campaign"""
        filters = AnalyticsFilters(campaign_id=campaign.id)
        report = AnalyticsService.get_analytics_report(db_session, ngo.id, filters)
        
        # Should only have metrics for the filtered campaign
        assert len(report.campaign_metrics) == 1
        assert report.campaign_metrics[0].campaign_id == campaign.id
        assert report.campaign_metrics[0].campaign_name == campaign.name
    
    def test_campaign_progress_calculation(self, db_session: Session, ngo: NGO, completed_donations, campaign: Campaign):
        """Test campaign progress percentage calculation"""
        filters = AnalyticsFilters(campaign_id=campaign.id)
        report = AnalyticsService.get_analytics_report(db_session, ngo.id, filters)
        
        cm = report.campaign_metrics[0]
        expected_progress = (campaign.current_amount / campaign.target_amount) * 100
        assert abs(cm.progress_percentage - expected_progress) < 0.01


class TestRegionalAnalytics:
    """Test regional analytics aggregation (Requirement 17.5)"""
    
    def test_regional_aggregation_accuracy(self, db_session: Session, ngo: NGO, completed_donations):
        """
        Test that donations are correctly aggregated by region
        Property 42: Regional aggregation accuracy
        """
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Should have regional metrics
        assert len(report.regional_metrics) > 0
        
        # Check each regional metric has required fields
        for rm in report.regional_metrics:
            assert rm.region is not None
            assert rm.total_donations >= 0
            assert rm.donor_count >= 0
            assert rm.average_donation >= 0
    
    def test_regional_donor_count(self, db_session: Session, ngo: NGO, completed_donations):
        """Test that regional donor counts are accurate"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Total unique donors across all regions should match overall donor count
        total_regional_donors = sum(rm.donor_count for rm in report.regional_metrics)
        # Note: This might not be exact if donors are in multiple regions
        assert total_regional_donors >= report.total_donor_count


class TestAnalyticsExport:
    """Test analytics export formats (Requirement 17.4)"""
    
    def test_csv_export_format(self, db_session: Session, ngo: NGO, completed_donations):
        """
        Test CSV export format
        Property 41: Analytics export formats
        """
        export_response = AnalyticsService.export_analytics(
            db_session,
            ngo.id,
            ExportFormat.CSV
        )
        
        assert export_response.format == ExportFormat.CSV
        assert export_response.file_content is not None
        assert "NGO Analytics Report" in export_response.file_content
        assert ngo.name in export_response.file_content
        assert export_response.generated_at == date.today()
    
    def test_pdf_export_format(self, db_session: Session, ngo: NGO, completed_donations):
        """
        Test PDF export format
        Property 41: Analytics export formats
        """
        export_response = AnalyticsService.export_analytics(
            db_session,
            ngo.id,
            ExportFormat.PDF
        )
        
        assert export_response.format == ExportFormat.PDF
        assert export_response.file_content is not None
        assert export_response.generated_at == date.today()
    
    def test_export_with_filters(self, db_session: Session, ngo: NGO, completed_donations, campaign: Campaign):
        """Test exporting analytics with filters applied"""
        filters = AnalyticsFilters(campaign_id=campaign.id)
        
        export_response = AnalyticsService.export_analytics(
            db_session,
            ngo.id,
            ExportFormat.CSV,
            filters
        )
        
        assert export_response.format == ExportFormat.CSV
        assert campaign.name in export_response.file_content


class TestOverallMetrics:
    """Test overall analytics metrics"""
    
    def test_total_donations_calculation(self, db_session: Session, ngo: NGO, completed_donations):
        """Test that total donations are calculated correctly"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Calculate expected total
        expected_total = sum(d.amount for d in completed_donations)
        assert abs(report.total_donations - expected_total) < 0.01
    
    def test_unique_donor_count(self, db_session: Session, ngo: NGO, completed_donations, donor: Donor, donor2: Donor):
        """Test that unique donor count is accurate"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Should have 2 unique donors
        assert report.total_donor_count == 2
    
    def test_average_donation_calculation(self, db_session: Session, ngo: NGO, completed_donations):
        """Test average donation calculation"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        expected_avg = report.total_donations / report.total_transaction_count
        assert abs(report.average_donation - expected_avg) < 0.01


class TestTimeSeriesData:
    """Test time series data for real-time tracking (Requirement 17.1)"""
    
    def test_time_series_generation(self, db_session: Session, ngo: NGO, completed_donations):
        """Test that time series data is generated correctly"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        # Should have time series data
        assert len(report.time_series) > 0
        
        # Each data point should have required fields
        for ts in report.time_series:
            assert ts.date is not None
            assert ts.total_donations >= 0
            assert ts.donation_count >= 0
            assert ts.donor_count >= 0
    
    def test_time_series_ordering(self, db_session: Session, ngo: NGO, completed_donations):
        """Test that time series data is ordered by date"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        if len(report.time_series) > 1:
            for i in range(len(report.time_series) - 1):
                assert report.time_series[i].date <= report.time_series[i + 1].date


class TestErrorHandling:
    """Test error handling in analytics service"""
    
    def test_invalid_ngo_id(self, db_session: Session):
        """Test analytics with invalid NGO ID"""
        with pytest.raises(ValueError, match="NGO with id .* not found"):
            AnalyticsService.get_analytics_report(db_session, "invalid-ngo-id")
    
    def test_ngo_with_no_donations(self, db_session: Session, ngo: NGO):
        """Test analytics for NGO with no donations"""
        report = AnalyticsService.get_analytics_report(db_session, ngo.id)
        
        assert report.total_donations == 0
        assert report.total_donor_count == 0
        assert report.total_transaction_count == 0
        assert report.average_donation == 0
