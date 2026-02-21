"""Authentication service for user authentication and authorization"""
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.role import UserRole
from src.models.audit_log import AuditLog, ActionType
from src.utils.auth import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    decode_token
)
from src.utils.otp import otp_manager
from src.utils.session import session_manager
from src.config import settings
from src.utils.trace_logging import trace_execution, log_db_operation
from datetime import timedelta
import uuid
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    @trace_execution
    def authenticate_donor(db: Session, phone_number: str, password: str) -> Optional[Donor]:
        """Authenticate a donor by phone number and password
        
        Args:
            db: Database session
            phone_number: Donor phone number
            password: Plain text password
            
        Returns:
            Donor instance if authentication successful, None otherwise
        """
        # Find donor by phone number
        # Note: Fernet encryption is non-deterministic, so we can't search by encrypted value
        # We need to decrypt each donor's phone and compare
        all_donors = db.query(Donor).all()
        
        donor = None
        for d in all_donors:
            try:
                if d.phone_number == phone_number:
                    donor = d
                    break
            except Exception as e:
                logger.error(f"Error decrypting phone for donor {d.id}: {e}")
                continue
        
        if not donor:
            logger.warning(f"Donor not found for phone: {phone_number}")
            return None
        
        if not verify_password(password, donor.password_hash):
            logger.warning(f"Invalid password for donor: {donor.id}")
            return None
        
        if not donor.is_active:
            logger.warning(f"Inactive donor account: {donor.id}")
            return None
        
        return donor
    
    @staticmethod
    @trace_execution
    def authenticate_ngo(db: Session, phone_number: str, password: str) -> Optional[NGO]:
        """Authenticate an NGO by phone number and password
        
        Args:
            db: Database session
            phone_number: NGO phone number
            password: Plain text password
            
        Returns:
            NGO instance if authentication successful, None otherwise
        """
        import time
        start_time = time.time()
        
        ngo = db.query(NGO).filter(NGO.phone_number == phone_number).first()
        db_time = time.time() - start_time
        logger.debug(f"DB query took {db_time:.3f}s")
        
        if not ngo:
            logger.warning(f"NGO not found for phone: {phone_number}")
            return None
        
        # NGO model needs password_hash field - will be added
        if not hasattr(ngo, 'password_hash'):
            logger.error("NGO model missing password_hash field")
            return None
        
        verify_start = time.time()
        password_valid = verify_password(password, ngo.password_hash)
        verify_time = time.time() - verify_start
        logger.debug(f"Password verification took {verify_time:.3f}s")
        
        if not password_valid:
            logger.warning(f"Invalid password for NGO: {ngo.id}")
            return None
        
        if ngo.status == NGOStatus.SUSPENDED:
            logger.warning(f"Suspended NGO account: {ngo.id}")
            return None
        
        return ngo
    
    @staticmethod
    @trace_execution
    def create_tokens_and_session(
        db: Session,
        user_id: str,
        user_role: UserRole,
        ip_address: str = "unknown"
    ) -> Tuple[str, str, str]:
        """Create access token, refresh token, and session
        
        Args:
            db: Database session
            user_id: User ID
            user_role: User role
            ip_address: Client IP address
            
        Returns:
            Tuple of (access_token, refresh_token, session_id)
        """
        import time
        
        # Create tokens
        token_start = time.time()
        token_data = {"sub": user_id, "role": user_role.value}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        token_time = time.time() - token_start
        logger.debug(f"Token creation took {token_time:.3f}s")
        
        # Create session
        session_start = time.time()
        session_id = session_manager.create_session(
            user_id=user_id,
            user_role=user_role.value,
            refresh_token=refresh_token
        )
        session_time = time.time() - session_start
        logger.debug(f"Session creation took {session_time:.3f}s")
        
        # Log login
        audit_start = time.time()
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.DONOR_LOGIN,
            user_id=user_id,
            user_role=user_role.value,
            resource_type="session",
            resource_id=session_id,
            details={"login_method": "password"},
            ip_address=ip_address
        )
        db.add(audit_log)
        db.commit()
        audit_time = time.time() - audit_start
        logger.debug(f"Audit log took {audit_time:.3f}s")
        
        logger.info(f"User {user_id} logged in successfully")
        
        return access_token, refresh_token, session_id
    
    @staticmethod
    @trace_execution
    def refresh_access_token(db: Session, refresh_token: str) -> Optional[str]:
        """Refresh access token using refresh token
        
        Args:
            db: Database session
            refresh_token: Refresh token
            
        Returns:
            New access token or None if refresh token is invalid
        """
        payload = decode_token(refresh_token)
        
        if payload is None:
            logger.warning("Invalid refresh token")
            return None
        
        # Verify token type
        if payload.get("type") != "refresh":
            logger.warning("Token is not a refresh token")
            return None
        
        user_id = payload.get("sub")
        user_role = payload.get("role")
        
        if not user_id or not user_role:
            logger.warning("Refresh token missing required claims")
            return None
        
        # Create new access token
        token_data = {"sub": user_id, "role": user_role}
        access_token = create_access_token(token_data)
        
        logger.info(f"Access token refreshed for user {user_id}")
        
        return access_token
    
    @staticmethod
    @trace_execution
    def logout(db: Session, user_id: str, session_id: Optional[str] = None) -> None:
        """Logout user and invalidate session
        
        Args:
            db: Database session
            user_id: User ID
            session_id: Optional session ID to invalidate
        """
        if session_id:
            session_manager.delete_session(session_id)
        
        # Log logout
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.DONOR_LOGOUT,
            user_id=user_id,
            user_role="unknown",  # Role not available at logout
            resource_type="session",
            resource_id=session_id or "all",
            details={},
            ip_address="unknown"
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"User {user_id} logged out")
    
    @staticmethod
    def send_registration_otp(phone_number: str) -> str:
        """Send OTP for registration
        
        Args:
            phone_number: Phone number to send OTP to
            
        Returns:
            Generated OTP (for testing purposes, in production this would be sent via SMS)
        """
        otp = otp_manager.generate_and_store(phone_number, purpose="registration")
        
        # TODO: Integrate with SMS service to send OTP
        logger.info(f"Registration OTP generated for {phone_number}: {otp}")
        
        return otp
    
    @staticmethod
    def verify_registration_otp(phone_number: str, otp: str) -> bool:
        """Verify OTP for registration
        
        Args:
            phone_number: Phone number
            otp: OTP to verify
            
        Returns:
            True if OTP is valid, False otherwise
        """
        return otp_manager.verify(phone_number, otp, purpose="registration")
    
    @staticmethod
    def send_password_reset_otp(db: Session, phone_number: str) -> str:
        """Send OTP for password reset
        
        Args:
            db: Database session
            phone_number: Phone number to send OTP to
            
        Returns:
            Generated OTP
            
        Raises:
            HTTPException: If user not found
        """
        # Verify user exists - search by decrypting
        donor = None
        all_donors = db.query(Donor).all()
        for d in all_donors:
            try:
                if d.phone_number == phone_number:
                    donor = d
                    break
            except Exception:
                continue
        
        ngo = db.query(NGO).filter(NGO.phone_number == phone_number).first()
        
        if not donor and not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        otp = otp_manager.generate_and_store(phone_number, purpose="password_reset")
        
        # TODO: Integrate with SMS service to send OTP
        logger.info(f"Password reset OTP generated for {phone_number}: {otp}")
        
        return otp
    
    @staticmethod
    @trace_execution
    def reset_password(
        db: Session,
        phone_number: str,
        otp: str,
        new_password: str
    ) -> bool:
        """Reset password using OTP
        
        Args:
            db: Database session
            phone_number: Phone number
            otp: OTP for verification
            new_password: New password
            
        Returns:
            True if password reset successful, False otherwise
        """
        # Verify OTP
        if not otp_manager.verify(phone_number, otp, purpose="password_reset"):
            logger.warning(f"Invalid OTP for password reset: {phone_number}")
            return False
        
        # Find user and update password - search by decrypting
        donor = None
        all_donors = db.query(Donor).all()
        for d in all_donors:
            try:
                if d.phone_number == phone_number:
                    donor = d
                    break
            except Exception:
                continue
        
        ngo = db.query(NGO).filter(NGO.phone_number == phone_number).first()
        
        user = donor or ngo
        
        if not user:
            logger.warning(f"User not found for password reset: {phone_number}")
            return False
        
        # Update password
        user.password_hash = hash_password(new_password)
        
        # Invalidate all sessions (Requirement 11.5)
        session_manager.invalidate_all_user_sessions(user.id)
        
        # Log password reset
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.PASSWORD_RESET,
            user_id=user.id,
            user_role="unknown",
            resource_type="user",
            resource_id=user.id,
            details={"method": "otp"},
            ip_address="unknown"
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"Password reset successful for user {user.id}")
        
        return True


# Singleton instance
auth_service = AuthService()

