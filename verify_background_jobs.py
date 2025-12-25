"""
Verification script for Background Jobs

This script demonstrates the background jobs functionality for the Vedic Astrology feature.
It shows how the jobs are scheduled and can be started/stopped.
"""
import logging
from src.services.background_jobs import (
    BackgroundJobsManager,
    start_background_jobs,
    stop_background_jobs
)
from src.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    """Verify background jobs functionality"""
    
    print("=" * 80)
    print("Background Jobs Verification")
    print("=" * 80)
    print()
    
    # Check if Vedic Astrology feature is enabled
    print(f"Vedic Astrology Feature Enabled: {settings.enable_vedic_astrology}")
    print()
    
    if not settings.enable_vedic_astrology:
        print("⚠️  Vedic Astrology feature is disabled in configuration.")
        print("   Set ENABLE_VEDIC_ASTROLOGY=True in .env to enable background jobs.")
        print()
        return
    
    # Create background jobs manager
    print("Creating Background Jobs Manager...")
    manager = BackgroundJobsManager()
    print("✓ Manager created successfully")
    print()
    
    # Schedule all jobs
    print("Scheduling background jobs...")
    manager.schedule_all_jobs()
    print("✓ Jobs scheduled successfully")
    print()
    
    # List scheduled jobs
    print("Scheduled Jobs:")
    print("-" * 80)
    jobs = manager.scheduler.get_jobs()
    
    if not jobs:
        print("No jobs scheduled (feature may be disabled)")
    else:
        for job in jobs:
            print(f"  • {job.name}")
            print(f"    ID: {job.id}")
            print(f"    Trigger: {job.trigger}")
            print(f"    Next run: {job.next_run_time}")
            print()
    
    print("-" * 80)
    print()
    
    # Job descriptions
    print("Job Descriptions:")
    print("-" * 80)
    print()
    
    print("1. Dasha Calculation Job")
    print("   • Runs: Daily at 2:00 AM")
    print("   • Purpose: Calculate dasha for donors with outdated calculations")
    print("   • Requirements: 1.4, 4.5")
    print()
    
    print("2. Recommendation Refresh Job")
    print("   • Runs: Daily at 3:00 AM")
    print("   • Purpose: Expire old recommendations and generate new ones for dasha transitions")
    print("   • Requirements: 7.1, 7.2")
    print()
    
    print("3. Remedy Price Update Job")
    print("   • Runs: Weekly on Monday at 1:00 AM")
    print("   • Purpose: Update remedy item base prices")
    print("   • Requirements: 3.4")
    print("   • Note: Currently a placeholder implementation")
    print()
    
    print("-" * 80)
    print()
    
    # Shutdown
    print("Shutting down Background Jobs Manager...")
    manager.shutdown()
    print("✓ Manager shut down successfully")
    print()
    
    print("=" * 80)
    print("Verification Complete!")
    print("=" * 80)
    print()
    
    print("Integration with FastAPI:")
    print("  • Background jobs are automatically started on application startup")
    print("  • Jobs are stopped on application shutdown")
    print("  • See src/main.py for integration code")
    print()
    
    print("To manually trigger jobs (for testing):")
    print("  • Import the job functions from src.services.background_jobs")
    print("  • Call calculate_outdated_dashas_job()")
    print("  • Call refresh_recommendations_job()")
    print("  • Call update_remedy_prices_job()")
    print()


if __name__ == "__main__":
    main()
