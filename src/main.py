"""Main FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from src.config import settings
from src.database import init_db
from src.redis_client import redis_client
from src.api import auth, donor, ngo, rating, search, fraud, payment, donation, receipt, campaign, analytics, api_integration, calendar, vedic_astrology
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

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
templates_dir = os.path.join(os.path.dirname(__file__), "templates")

if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


# HTML routes for donor-facing UI
@app.get("/", include_in_schema=False)
async def serve_home():
    """Serve home page"""
    return FileResponse(os.path.join(templates_dir, "index.html"))


@app.get("/register", include_in_schema=False)
async def serve_register():
    """Serve registration page"""
    return FileResponse(os.path.join(templates_dir, "register.html"))


@app.get("/login", include_in_schema=False)
async def serve_login():
    """Serve login page"""
    return FileResponse(os.path.join(templates_dir, "login.html"))


@app.get("/search", include_in_schema=False)
async def serve_search():
    """Serve NGO search page"""
    return FileResponse(os.path.join(templates_dir, "search.html"))


@app.get("/dashboard", include_in_schema=False)
async def serve_dashboard():
    """Serve donor dashboard"""
    return FileResponse(os.path.join(templates_dir, "dashboard.html"))


@app.get("/donate", include_in_schema=False)
async def serve_donate():
    """Serve donation page"""
    return FileResponse(os.path.join(templates_dir, "donate.html"))


@app.get("/recurring", include_in_schema=False)
async def serve_recurring():
    """Serve recurring donations page"""
    return FileResponse(os.path.join(templates_dir, "recurring.html"))


@app.get("/scheduled", include_in_schema=False)
async def serve_scheduled():
    """Serve scheduled donations page"""
    return FileResponse(os.path.join(templates_dir, "scheduled.html"))


@app.get("/receipts", include_in_schema=False)
async def serve_receipts():
    """Serve receipts page"""
    return FileResponse(os.path.join(templates_dir, "receipts.html"))


@app.get("/privacy", include_in_schema=False)
async def serve_privacy():
    """Serve privacy settings page"""
    return FileResponse(os.path.join(templates_dir, "privacy.html"))


@app.get("/birth-details", include_in_schema=False)
async def serve_birth_details():
    """Serve birth details form for Vedic astrology"""
    return FileResponse(os.path.join(templates_dir, "birth-details.html"))


@app.get("/dasha", include_in_schema=False)
async def serve_dasha():
    """Serve dasha periods display page"""
    return FileResponse(os.path.join(templates_dir, "dasha.html"))


@app.get("/recommendations", include_in_schema=False)
async def serve_recommendations():
    """Serve remedy recommendations page"""
    return FileResponse(os.path.join(templates_dir, "recommendations.html"))


# HTML routes for NGO-facing UI
@app.get("/ngo-portal", include_in_schema=False)
async def serve_ngo_home():
    """Serve NGO home page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "index.html"))


@app.get("/ngo-portal/register", include_in_schema=False)
async def serve_ngo_register():
    """Serve NGO registration page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "register.html"))


@app.get("/ngo-portal/login", include_in_schema=False)
async def serve_ngo_login():
    """Serve NGO login page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "login.html"))


@app.get("/ngo-portal/dashboard", include_in_schema=False)
async def serve_ngo_dashboard():
    """Serve NGO dashboard"""
    return FileResponse(os.path.join(templates_dir, "ngo", "dashboard.html"))


@app.get("/ngo-portal/campaigns", include_in_schema=False)
async def serve_ngo_campaigns():
    """Serve NGO campaigns page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "campaigns.html"))


@app.get("/ngo-portal/analytics", include_in_schema=False)
async def serve_ngo_analytics():
    """Serve NGO analytics page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "analytics.html"))


@app.get("/ngo-portal/documents", include_in_schema=False)
async def serve_ngo_documents():
    """Serve NGO documents page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "documents.html"))


@app.get("/ngo-portal/profile", include_in_schema=False)
async def serve_ngo_profile():
    """Serve NGO profile page"""
    return FileResponse(os.path.join(templates_dir, "ngo", "profile.html"))


@app.get("/api")
async def api_root():
    """API root endpoint"""
    return {
        "message": "Welcome to NGO Donation Platform API",
        "version": settings.app_version,
        "status": "running"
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
