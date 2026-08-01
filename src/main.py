"""Main FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.database import init_db
from src.redis_client import redis_client
from src.api import auth, donor, ngo, rating, search, fraud, payment, donation, receipt, campaign, analytics, api_integration, calendar, vedic_astrology, admin_auth, admin_remedies, admin_causes, admin_planets, admin_ngos, admin_donors, causes, family_members, geo
import logging
import os

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description="""
    NGO Donation Platform API - A comprehensive platform for secure, transparent charitable donations.
    
    ## Features
    
    * **Donor Management**: Registration, authentication, and profile management
    * **NGO Management**: Onboarding, verification, and campaign management
    * **Donations**: One-time and recurring donations with multiple payment methods
    * **Fraud Detection**: QR code and VPA verification
    * **Receipts**: Automated tax-compliant receipt generation
    * **Analytics**: Comprehensive donation analytics and reporting
    * **API Integration**: External API access for NGOs with API keys and webhooks
    
    ## Authentication
    
    The API supports two authentication methods:
    
    1. **JWT Bearer Token**: For web application users (donors, NGOs, compliance officers)
    2. **API Key**: For external integrations (NGO accounting systems)
    
    ## Rate Limiting
    
    API key requests are rate limited:
    - Default: 60 requests per minute, 1000 requests per hour
    - Configurable per API key
    - Returns 429 status code when exceeded
    
    ## Webhooks
    
    NGOs can configure webhooks to receive real-time notifications for:
    - Donation created
    - Donation completed
    - Donation failed
    - Donation refunded
    - Recurring payment processed
    - Recurring payment failed
    """,
    contact={
        "name": "NGO Donation Platform Support",
        "email": "support@ngodonation.example.com"
    },
    license_info={
        "name": "Proprietary"
    }
)

# Configure CORS - Updated for mobile app support
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development - RESTRICT IN PRODUCTION
    allow_credentials=False,  # Must be False when allow_origins is "*"
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(donor.router)
app.include_router(ngo.router)
app.include_router(rating.router)
app.include_router(search.router)
app.include_router(fraud.router)
app.include_router(payment.router)
app.include_router(donation.router)
app.include_router(receipt.router)
app.include_router(campaign.router)
app.include_router(analytics.router)
app.include_router(api_integration.router)
app.include_router(calendar.router)
app.include_router(vedic_astrology.router)
app.include_router(vedic_astrology.dasha_router)
app.include_router(family_members.router)
app.include_router(admin_auth.router)
app.include_router(admin_remedies.router)
app.include_router(admin_causes.router)
app.include_router(admin_planets.router)
app.include_router(admin_ngos.router)
app.include_router(admin_donors.router)
app.include_router(causes.router)
app.include_router(geo.router)

# Static files removed - using mobile app frontend
# Templates directory kept for potential email templates
templates_dir = os.path.join(os.path.dirname(__file__), "templates")


# API root endpoint
@app.get("/api")
async def api_root():
    """API root endpoint"""
    return {
        "message": "Welcome to NGO Donation Platform API",
        "version": settings.app_version,
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "auth": "/auth",
            "donors": "/donors",
            "ngos": "/ngos",
            "donations": "/donations",
            "receipts": "/receipts",
            "vedic_astrology": "/api/donors/me/birth-details"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    redis_status = "connected" if redis_client.ping() else "disconnected"
    
    return {
        "status": "healthy",
        "redis": redis_status,
        "version": settings.app_version
    }


@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup"""
    logger.info("Starting NGO Donation Platform...")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    
    # Check Redis connection
    if redis_client.ping():
        logger.info("Redis connection established")
    else:
        logger.warning("Redis connection failed - caching may not work")
    
    # Start background jobs for Vedic Astrology feature
    if settings.enable_vedic_astrology:
        try:
            from src.services.background_jobs import start_background_jobs
            start_background_jobs()
            logger.info("Vedic Astrology background jobs started")
        except Exception as e:
            logger.error(f"Failed to start background jobs: {e}")
            # Don't raise - allow app to continue without background jobs


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Shutting down NGO Donation Platform...")
    
    # Stop background jobs
    if settings.enable_vedic_astrology:
        try:
            from src.services.background_jobs import stop_background_jobs
            stop_background_jobs()
            logger.info("Vedic Astrology background jobs stopped")
        except Exception as e:
            logger.error(f"Failed to stop background jobs: {e}")
    
    redis_client.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
