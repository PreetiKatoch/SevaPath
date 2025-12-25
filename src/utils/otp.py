"""OTP management using Redis for storage"""
from typing import Optional
from src.redis_client import redis_client
from src.utils.auth import generate_otp
import logging

logger = logging.getLogger(__name__)

# OTP expiry time in seconds (10 minutes as per Requirement 11.2)
OTP_EXPIRY_SECONDS = 600


class OTPManager:
    """Manage OTP generation, storage, and verification using Redis"""
    
    @staticmethod
    def generate_and_store(phone_number: str, purpose: str = "registration") -> str:
        """Generate and store an OTP for a phone number
        
        Args:
            phone_number: Phone number to associate with OTP
            purpose: Purpose of OTP (registration, password_reset, etc.)
            
        Returns:
            Generated OTP
        """
        otp = generate_otp(length=4)
        key = f"otp:{purpose}:{phone_number}"
        
        try:
            # Store OTP in Redis with expiry
            redis_client.setex(key, OTP_EXPIRY_SECONDS, otp)
            logger.info(f"OTP generated for {phone_number} (purpose: {purpose})")
            return otp
        except Exception as e:
            logger.error(f"Failed to store OTP in Redis: {e}")
            raise
    
    @staticmethod
    def verify(phone_number: str, otp: str, purpose: str = "registration") -> bool:
        """Verify an OTP for a phone number
        
        Args:
            phone_number: Phone number to verify
            otp: OTP to verify
            purpose: Purpose of OTP
            
        Returns:
            True if OTP is valid, False otherwise
        """
        key = f"otp:{purpose}:{phone_number}"
        
        try:
            stored_otp = redis_client.get(key)
            
            if stored_otp is None:
                logger.warning(f"OTP not found or expired for {phone_number}")
                return False
            
            # Decode bytes to string if necessary
            if isinstance(stored_otp, bytes):
                stored_otp = stored_otp.decode('utf-8')
            
            is_valid = stored_otp == otp
            
            if is_valid:
                # Delete OTP after successful verification
                redis_client.delete(key)
                logger.info(f"OTP verified successfully for {phone_number}")
            else:
                logger.warning(f"Invalid OTP provided for {phone_number}")
            
            return is_valid
        except Exception as e:
            logger.error(f"Failed to verify OTP: {e}")
            return False
    
    @staticmethod
    def invalidate(phone_number: str, purpose: str = "registration") -> None:
        """Invalidate an OTP for a phone number
        
        Args:
            phone_number: Phone number
            purpose: Purpose of OTP
        """
        key = f"otp:{purpose}:{phone_number}"
        try:
            redis_client.delete(key)
            logger.info(f"OTP invalidated for {phone_number}")
        except Exception as e:
            logger.error(f"Failed to invalidate OTP: {e}")


# Singleton instance
otp_manager = OTPManager()

