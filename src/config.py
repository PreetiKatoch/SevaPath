"""Application Configuration"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra fields in .env file
    )
    
    # Application
    app_name: str = "NGO Donation Platform"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Database
    database_url: str
    database_pool_size: int = 20
    database_max_overflow: int = 10
    
    # Redis
    redis_url: str
    redis_session_db: int = 1
    
    # Encryption
    encryption_key: str
    
    # CORS
    allowed_origins: str = "http://localhost:3000"
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins from comma-separated string"""
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    # Payment Gateway (Legacy - kept for backward compatibility)
    payment_gateway_api_key: str = ""
    payment_gateway_secret: str = ""
    
    # Razorpay Configuration
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    
    # SMS/OTP
    sms_api_key: str = ""
    sms_api_secret: str = ""
    
    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    
    # Storage
    storage_type: str = "local"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_bucket_name: str = ""
    aws_region: str = "us-east-1"
    
    # Logging
    log_level: str = "INFO"
    
    # Vedic Astrology Feature
    enable_vedic_astrology: bool = False
    dasha_cache_duration_days: int = 30
    remedy_price_update_hours: int = 24
    geocoding_service: str = "nominatim"
    geocoding_user_agent: str = "ngo-donation-platform"


settings = Settings()
