"""Session management using Redis with in-memory fallback"""
from typing import Optional, Dict, Any
from datetime import timedelta
from src.redis_client import redis_client
from src.utils.auth import generate_session_id
from src.config import settings
import json
import logging

logger = logging.getLogger(__name__)

# Session expiry time in seconds
SESSION_EXPIRY_SECONDS = settings.refresh_token_expire_days * 24 * 60 * 60

# Redis availability flag
_redis_available = None


def is_redis_available() -> bool:
    """Check if Redis is available (cached result)"""
    global _redis_available
    
    if _redis_available is None:
        try:
            redis_client.session.ping()
            _redis_available = True
            logger.info("Redis is available - using Redis for sessions")
        except Exception as e:
            _redis_available = False
            logger.warning(f"Redis not available - using in-memory sessions: {e}")
    
    return _redis_available


class SessionManager:
    """Manage user sessions using Redis with in-memory fallback"""
    
    @staticmethod
    def create_session(user_id: str, user_role: str, refresh_token: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create a new session for a user
        
        Args:
            user_id: User ID
            user_role: User role (donor, ngo, compliance_officer)
            refresh_token: Refresh token for the session
            metadata: Optional additional session metadata
            
        Returns:
            Session ID
        """
        # Use in-memory fallback if Redis not available
        if not is_redis_available():
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.create_session(user_id, user_role, refresh_token, metadata)
        
        session_id = generate_session_id()
        key = f"session:{session_id}"
        
        session_data = {
            "user_id": user_id,
            "user_role": user_role,
            "refresh_token": refresh_token,
            "metadata": metadata or {}
        }
        
        try:
            redis_client.setex(
                key,
                SESSION_EXPIRY_SECONDS,
                json.dumps(session_data)
            )
            
            # Also store a mapping from user_id to session_id for invalidation
            user_sessions_key = f"user_sessions:{user_id}"
            redis_client.sadd(user_sessions_key, session_id)
            redis_client.expire(user_sessions_key, SESSION_EXPIRY_SECONDS)
            
            logger.info(f"Session created for user {user_id}")
            return session_id
        except Exception as e:
            logger.error(f"Failed to create session in Redis: {e}")
            # Fall back to memory
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.create_session(user_id, user_role, refresh_token, metadata)
    
    @staticmethod
    def get_session(session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data by session ID
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        # Use in-memory fallback if Redis not available
        if not is_redis_available():
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.get_session(session_id)
        
        key = f"session:{session_id}"
        
        try:
            session_data = redis_client.get(key)
            
            if session_data is None:
                return None
            
            # Decode bytes to string if necessary
            if isinstance(session_data, bytes):
                session_data = session_data.decode('utf-8')
            
            return json.loads(session_data)
        except Exception as e:
            logger.error(f"Failed to get session from Redis: {e}")
            # Fall back to memory
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.get_session(session_id)
    
    @staticmethod
    def update_session(session_id: str, data: Dict[str, Any]) -> bool:
        """Update session data
        
        Args:
            session_id: Session ID
            data: Data to update
            
        Returns:
            True if successful, False otherwise
        """
        key = f"session:{session_id}"
        
        try:
            session_data = SessionManager.get_session(session_id)
            if session_data is None:
                return False
            
            session_data.update(data)
            redis_client.setex(
                key,
                SESSION_EXPIRY_SECONDS,
                json.dumps(session_data)
            )
            return True
        except Exception as e:
            logger.error(f"Failed to update session: {e}")
            return False
    
    @staticmethod
    def delete_session(session_id: str) -> None:
        """Delete a session
        
        Args:
            session_id: Session ID
        """
        # Use in-memory fallback if Redis not available
        if not is_redis_available():
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.delete_session(session_id)
        
        key = f"session:{session_id}"
        
        try:
            # Get session data to find user_id
            session_data = SessionManager.get_session(session_id)
            
            # Delete session
            redis_client.delete(key)
            
            # Remove from user sessions set
            if session_data:
                user_id = session_data.get("user_id")
                if user_id:
                    user_sessions_key = f"user_sessions:{user_id}"
                    redis_client.srem(user_sessions_key, session_id)
            
            logger.info(f"Session {session_id} deleted")
        except Exception as e:
            logger.error(f"Failed to delete session from Redis: {e}")
            # Fall back to memory
            from src.utils.session_memory import memory_session_manager
            memory_session_manager.delete_session(session_id)
    
    @staticmethod
    def invalidate_all_user_sessions(user_id: str) -> None:
        """Invalidate all sessions for a user (e.g., on password change)
        
        Args:
            user_id: User ID
        """
        # Use in-memory fallback if Redis not available
        if not is_redis_available():
            from src.utils.session_memory import memory_session_manager
            return memory_session_manager.invalidate_all_user_sessions(user_id)
        
        user_sessions_key = f"user_sessions:{user_id}"
        
        try:
            # Get all session IDs for the user
            session_ids = redis_client.smembers(user_sessions_key)
            
            # Delete each session
            for session_id in session_ids:
                if isinstance(session_id, bytes):
                    session_id = session_id.decode('utf-8')
                key = f"session:{session_id}"
                redis_client.delete(key)
            
            # Delete the user sessions set
            redis_client.delete(user_sessions_key)
            
            logger.info(f"All sessions invalidated for user {user_id}")
        except Exception as e:
            logger.error(f"Failed to invalidate user sessions in Redis: {e}")
            # Fall back to memory
            from src.utils.session_memory import memory_session_manager
            memory_session_manager.invalidate_all_user_sessions(user_id)
    
    @staticmethod
    def refresh_session(session_id: str) -> bool:
        """Refresh session expiry time
        
        Args:
            session_id: Session ID
            
        Returns:
            True if successful, False otherwise
        """
        key = f"session:{session_id}"
        
        try:
            # Check if session exists
            if redis_client.exists(key):
                redis_client.expire(key, SESSION_EXPIRY_SECONDS)
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to refresh session: {e}")
            return False


# Singleton instance
session_manager = SessionManager()

