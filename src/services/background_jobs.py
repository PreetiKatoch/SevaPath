"""
Background Jobs for Vedic Astrology Feature

This module contains scheduled background jobs for:
- Calculating dasha for donors with birth details
- Refreshing recommendations for dasha transitions
- Updating remedy item base prices

Requirements: 1.4, 4.5, 7.1, 7.2, 3.4
"""
import logging
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from src.database import SessionLocal
from src.models.donor import Donor
from src.models.planetary_remedy_mapping import PlanetaryRemedyMapping
from src.services.dasha_calculation_service import DashaCalculationService, DashaCalculationError
from src.services.remedy_recommendation_service import RemedyRecommendationService, RemedyRecommendationError
from src.config import settings

logger = logging.getLogger(__name__)


class BackgroundJobsManager:
    """
    Manager for background jobs related to Vedic Astrology feature.
    
    This class handles:
    - Scheduling and running background jobs
    - Managing job lifecycle
    - Error handling and logging
    """
    
    def __init__(self):
        """Initialize the background jobs manager"""
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        logger.info("Background jobs scheduler started")
    
    def shutdown(self):
        """Shutdown the scheduler gracefully"""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=True)
            logger.info("Background jobs scheduler shut down")
    
    def schedule_all_jobs(self):
        """
        Schedule all background jobs.
        
        This method sets up:
        - Daily dasha calculation job
        - Daily recommendation refresh job
        - Weekly remedy price update job
        """
        if not settings.enable_vedic_astrology:
            logger.info("Vedic astrology feature disabled, skipping background job scheduling")
            return
        
        # Job 1: Daily dasha calculation job (runs at 2 AM)
        self.scheduler.add_job(
            func=calculate_outdated_dashas_job,
            trigger=CronTrigger(hour=2, minute=0),
            id='dasha_calculation_job',
            name='Calculate outdated dashas',
            replace_existing=True,
            misfire_grace_time=3600  # Allow 1 hour grace period
        )
        logger.info("Scheduled dasha calculation job (daily at 2 AM)")
        
        # Job 2: Daily recommendation refresh job (runs at 3 AM)
        self.scheduler.add_job(
            func=refresh_recommendations_job,
            trigger=CronTrigger(hour=3, minute=0),
            id='recommendation_refresh_job',
            name='Refresh recommendations',
            replace_existing=True,
            misfire_grace_time=3600
        )
        logger.info("Scheduled recommendation refresh job (daily at 3 AM)")
        
        # Job 3: Weekly remedy price update job (runs every Monday at 1 AM)
        self.scheduler.add_job(
            func=update_remedy_prices_job,
            trigger=CronTrigger(day_of_week='mon', hour=1, minute=0),
            id='remedy_price_update_job',
            name='Update remedy prices',
            replace_existing=True,
            misfire_grace_time=3600
        )
        logger.info("Scheduled remedy price update job (weekly on Monday at 1 AM)")
        
        # Job 4: Daily KYC expiry check job (runs at 4 AM)
        self.scheduler.add_job(
            func=check_kyc_expiry_job,
            trigger=CronTrigger(hour=4, minute=0),
            id='kyc_expiry_check_job',
            name='Check KYC expiry',
            replace_existing=True,
            misfire_grace_time=3600
        )
        logger.info("Scheduled KYC expiry check job (daily at 4 AM)")
        
        logger.info("All background jobs scheduled successfully")


# Job 1: Dasha Calculation Job
def calculate_outdated_dashas_job():
    """
    Background job to calculate dasha for donors with outdated calculations.
    
    This job:
    - Finds donors with birth details
    - Checks if their dasha is outdated (>30 days old or period transitioned)
    - Recalculates dasha for outdated donors
    
    Requirements: 1.4, 4.5
    
    Runs: Daily at 2 AM
    """
    logger.info("Starting dasha calculation job")
    
    db: Optional[Session] = None
    try:
        db = SessionLocal()
        dasha_service = DashaCalculationService(db)
        
        # Find all donors with complete birth details
        donors_with_birth_details = db.query(Donor).filter(
            Donor.date_of_birth.isnot(None),
            Donor.time_of_birth.isnot(None),
            Donor.birth_latitude.isnot(None),
            Donor.birth_longitude.isnot(None)
        ).all()
        
        logger.info(f"Found {len(donors_with_birth_details)} donors with complete birth details")
        
        # Check each donor for outdated dasha
        outdated_count = 0
        success_count = 0
        error_count = 0
        
        for donor in donors_with_birth_details:
            try:
                # Check if dasha is outdated
                if dasha_service.is_dasha_outdated(donor):
                    outdated_count += 1
                    logger.info(f"Recalculating dasha for donor {donor.id}")
                    
                    # Recalculate dasha
                    dasha_service.calculate_and_store_dasha(donor.id)
                    success_count += 1
                    
            except DashaCalculationError as e:
                error_count += 1
                logger.error(f"Failed to calculate dasha for donor {donor.id}: {str(e)}")
            except Exception as e:
                error_count += 1
                logger.error(f"Unexpected error calculating dasha for donor {donor.id}: {str(e)}")
        
        logger.info(
            f"Dasha calculation job completed: "
            f"{outdated_count} outdated, {success_count} recalculated, {error_count} errors"
        )
        
    except Exception as e:
        logger.error(f"Dasha calculation job failed: {str(e)}")
    finally:
        if db:
            db.close()


# Job 2: Recommendation Refresh Job
def refresh_recommendations_job():
    """
    Background job to expire old recommendations and generate new ones for dasha transitions.
    
    This job:
    - Expires recommendations older than 90 days
    - Finds donors whose dasha has transitioned
    - Generates new recommendations for transitioned donors
    
    Requirements: 7.1, 7.2
    
    Runs: Daily at 3 AM
    """
    logger.info("Starting recommendation refresh job")
    
    db: Optional[Session] = None
    try:
        db = SessionLocal()
        recommendation_service = RemedyRecommendationService(db)
        dasha_service = DashaCalculationService(db)
        
        # Step 1: Expire old recommendations (older than 90 days)
        logger.info("Expiring old recommendations...")
        expired_count = recommendation_service.expire_old_recommendations(
            donor_id=None,  # Expire for all donors
            expiry_days=90
        )
        logger.info(f"Expired {expired_count} old recommendations")
        
        # Step 2: Find donors with dasha transitions
        # A dasha has transitioned if:
        # - dasha_last_calculated is not None
        # - Current date is past the antardasha_end_date or mahadasha_end_date
        
        donors_with_transitions = db.query(Donor).filter(
            Donor.dasha_last_calculated.isnot(None),
            Donor.date_of_birth.isnot(None),
            Donor.time_of_birth.isnot(None),
            Donor.birth_latitude.isnot(None),
            Donor.birth_longitude.isnot(None)
        ).all()
        
        logger.info(f"Checking {len(donors_with_transitions)} donors for dasha transitions")
        
        transition_count = 0
        success_count = 0
        error_count = 0
        
        for donor in donors_with_transitions:
            try:
                # Check if dasha has transitioned
                if dasha_service.is_dasha_outdated(donor):
                    transition_count += 1
                    logger.info(f"Dasha transitioned for donor {donor.id}, refreshing recommendations")
                    
                    # Recalculate dasha first
                    dasha_service.calculate_and_store_dasha(donor.id)
                    
                    # Generate new recommendations
                    recommendation_service.generate_recommendations(
                        donor_id=donor.id,
                        force_regenerate=True
                    )
                    success_count += 1
                    
            except (DashaCalculationError, RemedyRecommendationError) as e:
                error_count += 1
                logger.error(f"Failed to refresh recommendations for donor {donor.id}: {str(e)}")
            except Exception as e:
                error_count += 1
                logger.error(f"Unexpected error refreshing recommendations for donor {donor.id}: {str(e)}")
        
        logger.info(
            f"Recommendation refresh job completed: "
            f"{transition_count} transitions detected, {success_count} refreshed, {error_count} errors"
        )
        
    except Exception as e:
        logger.error(f"Recommendation refresh job failed: {str(e)}")
    finally:
        if db:
            db.close()


# Job 3: Remedy Price Update Job
def update_remedy_prices_job():
    """
    Background job to update remedy item base prices.
    
    This job:
    - Fetches current market prices for remedy items
    - Updates base prices in planetary_remedy_mappings table
    
    Requirements: 3.4
    
    Runs: Weekly on Monday at 1 AM
    
    Note:
        This is a placeholder implementation. In production, this would:
        - Integrate with a commodity price API
        - Apply regional pricing adjustments
        - Handle currency conversions
        - Log price changes for audit
    """
    logger.info("Starting remedy price update job")
    
    db: Optional[Session] = None
    try:
        db = SessionLocal()
        
        # Get all planetary remedy mappings
        mappings = db.query(PlanetaryRemedyMapping).all()
        
        logger.info(f"Found {len(mappings)} planetary remedy mappings to update")
        
        updated_count = 0
        error_count = 0
        
        for mapping in mappings:
            try:
                # In production, this would fetch real market prices
                # For now, we'll just log that we would update prices
                
                remedy_items = mapping.remedy_items or []
                
                for item in remedy_items:
                    item_name = item.get('name', 'Unknown')
                    current_price = item.get('base_price_inr', 0)
                    
                    # Placeholder: In production, fetch new price from API
                    # new_price = fetch_market_price(item_name)
                    # item['base_price_inr'] = new_price
                    
                    logger.debug(
                        f"Would update price for {item_name} "
                        f"(current: ₹{current_price})"
                    )
                
                # Update the mapping
                # mapping.remedy_items = remedy_items
                # mapping.updated_at = datetime.utcnow()
                # db.commit()
                
                updated_count += 1
                
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to update prices for mapping {mapping.id}: {str(e)}")
        
        logger.info(
            f"Remedy price update job completed: "
            f"{updated_count} mappings processed, {error_count} errors"
        )
        
        # Note: Actual price updates are commented out in this placeholder implementation
        logger.info(
            "Note: This is a placeholder implementation. "
            "Integrate with a commodity price API for production use."
        )
        
    except Exception as e:
        logger.error(f"Remedy price update job failed: {str(e)}")
    finally:
        if db:
            db.close()


# Global instance of the background jobs manager
_jobs_manager: Optional[BackgroundJobsManager] = None


def get_jobs_manager() -> BackgroundJobsManager:
    """
    Get or create the global background jobs manager instance.
    
    Returns:
        BackgroundJobsManager instance
    """
    global _jobs_manager
    
    if _jobs_manager is None:
        _jobs_manager = BackgroundJobsManager()
    
    return _jobs_manager


def start_background_jobs():
    """
    Start all background jobs.
    
    This function should be called during application startup.
    """
    if not settings.enable_vedic_astrology:
        logger.info("Vedic astrology feature disabled, background jobs not started")
        return
    
    manager = get_jobs_manager()
    manager.schedule_all_jobs()
    logger.info("Background jobs started successfully")


def stop_background_jobs():
    """
    Stop all background jobs.
    
    This function should be called during application shutdown.
    """
    global _jobs_manager
    
    if _jobs_manager is not None:
        _jobs_manager.shutdown()
        _jobs_manager = None
        logger.info("Background jobs stopped successfully")



# Job 4: KYC Expiry Check Job
def check_kyc_expiry_job():
    """
    Background job to check NGO KYC expiry and send reminders.
    
    This job:
    - Checks for NGOs where kyc_expiry_date < today AND kyc_status = 'verified'
    - Updates kyc_status to 'expired'
    - Sends email notification to NGO
    - Checks for NGOs where kyc_expiry_date is 30 days away
    - Sends reminder email
    
    Requirements: BR-1.7, BR-7
    
    Runs: Daily at 4 AM
    """
    logger.info("Starting KYC expiry check job")
    
    db: Optional[Session] = None
    try:
        from datetime import date, timedelta
        from src.models.ngo import NGO
        from src.services.email_service import EmailService
        
        db = SessionLocal()
        email_service = EmailService()
        
        today = date.today()
        reminder_date = today + timedelta(days=30)
        
        # Step 1: Find and expire NGOs with expired KYC
        expired_ngos = db.query(NGO).filter(
            NGO.kyc_status == 'verified',
            NGO.kyc_expiry_date < today,
            NGO.is_active == True
        ).all()
        
        logger.info(f"Found {len(expired_ngos)} NGOs with expired KYC")
        
        expired_count = 0
        for ngo in expired_ngos:
            try:
                # Update status to expired
                ngo.kyc_status = 'expired'
                db.commit()
                
                # Send expiry notification email
                if ngo.email:
                    email_service.send_kyc_expired_email(ngo.email, ngo.name)
                
                expired_count += 1
                logger.info(f"Marked NGO {ngo.id} KYC as expired and sent notification")
                
            except Exception as e:
                logger.error(f"Failed to process expired KYC for NGO {ngo.id}: {str(e)}")
                db.rollback()
        
        # Step 2: Find NGOs with KYC expiring in 30 days and send reminders
        reminder_ngos = db.query(NGO).filter(
            NGO.kyc_status == 'verified',
            NGO.kyc_expiry_date == reminder_date,
            NGO.is_active == True
        ).all()
        
        logger.info(f"Found {len(reminder_ngos)} NGOs with KYC expiring in 30 days")
        
        reminder_count = 0
        for ngo in reminder_ngos:
            try:
                # Send reminder email
                if ngo.email:
                    email_service.send_kyc_expiry_reminder_email(ngo.email, ngo.name, 30)
                    reminder_count += 1
                    logger.info(f"Sent KYC expiry reminder to NGO {ngo.id}")
                
            except Exception as e:
                logger.error(f"Failed to send KYC reminder for NGO {ngo.id}: {str(e)}")
        
        logger.info(
            f"KYC expiry check job completed: "
            f"{expired_count} NGOs expired, {reminder_count} reminders sent"
        )
        
    except Exception as e:
        logger.error(f"KYC expiry check job failed: {str(e)}")
    finally:
        if db:
            db.close()
