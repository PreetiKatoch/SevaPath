"""
Tests for Background Jobs

This module tests the background job functionality for:
- Dasha calculation job
- Recommendation refresh job
- Remedy price update job
"""
import pytest
from datetime import datetime, timedelta, date, time
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session

from src.services.background_jobs import (
    calculate_outdated_dashas_job,
    refresh_recommendations_job,
    update_remedy_prices_job,
    BackgroundJobsManager
)
from src.models.donor import Donor
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from src.models.dasha_recommendation import DashaRecommendation as DashaRecommendationModel


class TestDashaCalculationJob:
    """Tests for the dasha calculation background job"""
    
    def test_calculate_outdated_dashas_job_finds_outdated_donors(self, db_session):
        """Test that the job finds and recalculates outdated dashas"""
        # Create a donor with outdated dasha
        donor = Donor(
            id="test-donor-1",
            name="Test Donor",
            password_hash="dummy_hash"
        )
        # Set encrypted fields
        donor.email = "test@example.com"
        donor.phone_number = "+919876543210"
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.date_of_birth = date(1990, 1, 1)
        donor.time_of_birth = time(10, 30)
        donor.place_of_birth = "Mumbai, India"
        donor.birth_latitude = 19.0760
        donor.birth_longitude = 72.8777
        donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=35)  # Outdated
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        
        db_session.add(donor)
        db_session.commit()
        
        # Mock the SessionLocal to return our test session
        with patch('src.services.background_jobs.SessionLocal', return_value=db_session):
            # Mock the dasha calculation to avoid actual vedicastro calls
            with patch('src.services.dasha_calculation_service.VedicAstrologyService') as mock_vedic:
                mock_vedic_instance = Mock()
                mock_vedic.return_value = mock_vedic_instance
                
                # Mock the calculate_dasha_periods method
                from src.schemas.vedic_astrology import DashaPeriod, DashaPeriods
                mock_dasha = DashaPeriods(
                    mahadasha=DashaPeriod(
                        planet="Jupiter",
                        start_date=date(2020, 1, 1),
                        end_date=date(2036, 1, 1),
                        is_current=True
                    ),
                    antardasha=DashaPeriod(
                        planet="Saturn",
                        start_date=date(2023, 1, 1),
                        end_date=date(2026, 1, 1),
                        is_current=True
                    ),
                    calculated_at=datetime.utcnow()
                )
                mock_vedic_instance.calculate_dasha_periods.return_value = mock_dasha
                
                # Run the job
                calculate_outdated_dashas_job()
                
                # Verify the donor's dasha was recalculated
                db_session.refresh(donor)
                assert donor.dasha_last_calculated is not None
                assert (datetime.utcnow() - donor.dasha_last_calculated).total_seconds() < 60
    
    def test_calculate_outdated_dashas_job_skips_current_dashas(self, db_session):
        """Test that the job skips donors with current dashas"""
        # Create a donor with current dasha
        donor = Donor(
            id="test-donor-2",
            name="Test Donor 2",
            password_hash="dummy_hash"
        )
        donor.email = "test2@example.com"
        donor.phone_number = "+919876543211"
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.date_of_birth = date(1990, 1, 1)
        donor.time_of_birth = time(10, 30)
        donor.place_of_birth = "Mumbai, India"
        donor.birth_latitude = 19.0760
        donor.birth_longitude = 72.8777
        donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=5)  # Current
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        donor.mahadasha_end_date = date.today() + timedelta(days=365)
        donor.antardasha_end_date = date.today() + timedelta(days=180)
        
        db_session.add(donor)
        db_session.commit()
        
        original_calculated = donor.dasha_last_calculated
        
        # Mock the SessionLocal to return our test session
        with patch('src.services.background_jobs.SessionLocal', return_value=db_session):
            # Run the job
            calculate_outdated_dashas_job()
            
            # Verify the donor's dasha was NOT recalculated
            db_session.refresh(donor)
            assert donor.dasha_last_calculated == original_calculated


class TestRecommendationRefreshJob:
    """Tests for the recommendation refresh background job"""
    
    def test_refresh_recommendations_job_expires_old_recommendations(self, db_session):
        """Test that the job expires old recommendations"""
        # Create a donor
        donor = Donor(
            id="test-donor-3",
            name="Test Donor 3",
            password_hash="dummy_hash"
        )
        donor.email = "test3@example.com"
        donor.phone_number = "+919876543212"
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.date_of_birth = date(1990, 1, 1)
        donor.time_of_birth = time(10, 30)
        donor.place_of_birth = "Mumbai, India"
        donor.birth_latitude = 19.0760
        donor.birth_longitude = 72.8777
        donor.dasha_last_calculated = datetime.utcnow()
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        donor.mahadasha_end_date = date.today() + timedelta(days=365)
        donor.antardasha_end_date = date.today() + timedelta(days=180)
        
        db_session.add(donor)
        
        # Create an old recommendation
        old_recommendation = DashaRecommendationModel(
            id="test-rec-1",
            donor_id=donor.id,
            mahadasha_planet="Jupiter",
            antardasha_planet="Venus",
            remedy_item_name="Yellow Channa Daal",
            remedy_item_quantity="5",
            remedy_item_unit="kg",
            equivalent_amount=600.0,
            currency="INR",
            recommended_cause="Education",
            description="Test recommendation",
            auspicious_dates=[],
            priority=1,
            is_active=True,
            created_at=datetime.utcnow() - timedelta(days=95)  # Old
        )
        db_session.add(old_recommendation)
        db_session.commit()
        
        # Mock the SessionLocal to return our test session
        with patch('src.services.background_jobs.SessionLocal', return_value=db_session):
            # Run the job
            refresh_recommendations_job()
            
            # Verify the recommendation was expired
            db_session.refresh(old_recommendation)
            assert old_recommendation.is_active == False
            assert old_recommendation.expires_at is not None
    
    def test_refresh_recommendations_job_handles_dasha_transitions(self, db_session):
        """Test that the job handles dasha transitions"""
        # Create a donor with transitioned dasha
        donor = Donor(
            id="test-donor-4",
            name="Test Donor 4",
            password_hash="dummy_hash"
        )
        donor.email = "test4@example.com"
        donor.phone_number = "+919876543213"
        donor.pan = "ABCDE1234F"
        donor.aadhaar = "123456789012"
        donor.date_of_birth = date(1990, 1, 1)
        donor.time_of_birth = time(10, 30)
        donor.place_of_birth = "Mumbai, India"
        donor.birth_latitude = 19.0760
        donor.birth_longitude = 72.8777
        donor.dasha_last_calculated = datetime.utcnow() - timedelta(days=35)
        donor.current_mahadasha = "Jupiter"
        donor.current_antardasha = "Venus"
        donor.antardasha_end_date = date.today() - timedelta(days=1)  # Transitioned
        
        db_session.add(donor)
        db_session.commit()
        
        # Mock the SessionLocal to return our test session
        with patch('src.services.background_jobs.SessionLocal', return_value=db_session):
            # Mock the dasha calculation and recommendation generation
            with patch('src.services.dasha_calculation_service.VedicAstrologyService') as mock_vedic:
                mock_vedic_instance = Mock()
                mock_vedic.return_value = mock_vedic_instance
                
                from src.schemas.vedic_astrology import DashaPeriod, DashaPeriods
                mock_dasha = DashaPeriods(
                    mahadasha=DashaPeriod(
                        planet="Jupiter",
                        start_date=date(2020, 1, 1),
                        end_date=date(2036, 1, 1),
                        is_current=True
                    ),
                    antardasha=DashaPeriod(
                        planet="Saturn",
                        start_date=date.today(),
                        end_date=date.today() + timedelta(days=365),
                        is_current=True
                    ),
                    calculated_at=datetime.utcnow()
                )
                mock_vedic_instance.calculate_dasha_periods.return_value = mock_dasha
                
                # Mock planetary mapping service
                with patch('src.services.planetary_mapping_service.PlanetaryMappingService') as mock_mapping:
                    mock_mapping_instance = Mock()
                    mock_mapping.return_value = mock_mapping_instance
                    mock_mapping_instance.get_remedy_items_for_planet.return_value = []
                    mock_mapping_instance.get_causes_for_planet.return_value = ["Education"]
                    
                    # Run the job
                    refresh_recommendations_job()
                    
                    # Verify the donor's dasha was recalculated
                    db_session.refresh(donor)
                    assert donor.current_antardasha == "Saturn"


class TestRemedyPriceUpdateJob:
    """Tests for the remedy price update background job"""
    
    def test_update_remedy_prices_job_processes_mappings(self, db_session):
        """Test that the job processes planetary remedy mappings"""
        # Create a planetary remedy mapping
        mapping = PlanetaryRemedyMapping(
            id="test-mapping-1",
            planet="Jupiter",
            associated_causes=["Education", "Child Welfare"],
            remedy_items=[
                {
                    "name": "Yellow Channa Daal",
                    "quantity": 5,
                    "unit": "kg",
                    "base_price_inr": 120
                }
            ],
            description="Jupiter remedies"
        )
        db_session.add(mapping)
        db_session.commit()
        
        # Mock the SessionLocal to return our test session
        with patch('src.services.background_jobs.SessionLocal', return_value=db_session):
            # Run the job
            update_remedy_prices_job()
            
            # The job should complete without errors
            # In the placeholder implementation, it doesn't actually update prices
            # but it should process the mapping
            db_session.refresh(mapping)
            assert mapping.planet == "Jupiter"


class TestBackgroundJobsManager:
    """Tests for the BackgroundJobsManager"""
    
    def test_manager_initialization(self):
        """Test that the manager initializes correctly"""
        manager = BackgroundJobsManager()
        assert manager.scheduler is not None
        assert manager.scheduler.running
        manager.shutdown()
    
    def test_manager_schedule_all_jobs(self):
        """Test that all jobs are scheduled"""
        manager = BackgroundJobsManager()
        
        # Mock settings to enable vedic astrology
        with patch('src.services.background_jobs.settings') as mock_settings:
            mock_settings.enable_vedic_astrology = True
            
            manager.schedule_all_jobs()
            
            # Verify jobs are scheduled
            jobs = manager.scheduler.get_jobs()
            job_ids = [job.id for job in jobs]
            
            assert 'dasha_calculation_job' in job_ids
            assert 'recommendation_refresh_job' in job_ids
            assert 'remedy_price_update_job' in job_ids
        
        manager.shutdown()
    
    def test_manager_respects_feature_flag(self):
        """Test that manager respects the vedic astrology feature flag"""
        manager = BackgroundJobsManager()
        
        # Mock settings to disable vedic astrology
        with patch('src.services.background_jobs.settings') as mock_settings:
            mock_settings.enable_vedic_astrology = False
            
            manager.schedule_all_jobs()
            
            # Verify no jobs are scheduled
            jobs = manager.scheduler.get_jobs()
            assert len(jobs) == 0
        
        manager.shutdown()
